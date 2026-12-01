"""Small, explainable text model: TF-IDF (words + character n-grams) + logistic regression.

Trained at start-up (about a second) on data/synthetic_train.csv, so the repo never ships
an opaque binary. `explain` returns the words that pushed the score towards "risky".
"""
from __future__ import annotations

import csv
from pathlib import Path

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import FeatureUnion, Pipeline

TRAIN_CSV = Path(__file__).parent / "data" / "synthetic_train.csv"


def build_pipeline() -> Pipeline:
    union = FeatureUnion(
        [
            ("word", TfidfVectorizer(ngram_range=(1, 2), min_df=2, sublinear_tf=True, lowercase=True)),
            ("char", TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), min_df=3, sublinear_tf=True,
                                     max_features=30000, lowercase=True)),
        ]
    )
    return Pipeline([("tfidf", union), ("lr", LogisticRegression(C=4.0, max_iter=3000, class_weight="balanced"))])


def load_rows(path: Path = TRAIN_CSV) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


STOP = set("""non noi lo la il le gli un una di da in con per su che e o ma ai al del della dei the a an of to in on for and or is are you we it at by this that your our not""".split())


class RiskModel:
    def __init__(self) -> None:
        self.pipe: Pipeline | None = None

    def fit(self, texts: list[str], labels: list[int]) -> "RiskModel":
        self.pipe = build_pipeline().fit(texts, labels)
        return self

    @classmethod
    def from_csv(cls, path: Path = TRAIN_CSV) -> "RiskModel":
        rows = load_rows(path)
        return cls().fit([r["text"] for r in rows], [int(r["label"]) for r in rows])

    def predict_proba(self, texts: list[str]) -> np.ndarray:
        return self.pipe.predict_proba(texts)[:, 1]

    def explain(self, text: str, k: int = 6) -> list[str]:
        """Words/bigrams that pushed the score up the most (human readable)."""
        union = self.pipe.named_steps["tfidf"]
        lr = self.pipe.named_steps["lr"]
        word_vec = dict(union.transformer_list)["word"]
        n_word = len(word_vec.vocabulary_)
        x = word_vec.transform([text])
        contrib = x.multiply(lr.coef_[0][:n_word]).toarray().ravel()
        names = word_vec.get_feature_names_out()
        order = np.argsort(contrib)[::-1]
        out = []
        for i in order[: k * 2]:
            if contrib[i] <= 0.02:
                break
            w = str(names[i])
            if all(t in STOP for t in w.split()):
                continue
            if not any(w in o or o in w for o in out):
                out.append(w)
            if len(out) == k:
                break
        return out
