"""Regenerate the synthetic dataset and the evaluation report (data/metrics.json).

    python train.py

Two honest evaluations:
  * grouped cross-validation on the synthetic data (groups = template families), and
  * a small HAND-WRITTEN test set (data/eval_set.csv) that the generator never saw,
    comparing rules only, model only and the combined score.
Neither measures real-world accuracy: the data is synthetic by design (see README).
"""
from __future__ import annotations

import csv
import json
import time
from pathlib import Path

import numpy as np
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import GroupKFold

import redflags
import synth
from model import RiskModel, build_pipeline, load_rows
from registry import load_registry
from scoring import assess

DATA = Path(__file__).parent / "data"


def metrics(y, pred, score=None) -> dict:
    out = {
        "accuracy": round(float(accuracy_score(y, pred)), 3),
        "precision": round(float(precision_score(y, pred, zero_division=0)), 3),
        "recall": round(float(recall_score(y, pred, zero_division=0)), 3),
        "f1": round(float(f1_score(y, pred, zero_division=0)), 3),
    }
    if score is not None and len(set(y)) > 1:
        out["auc"] = round(float(roc_auc_score(y, score)), 3)
    return out


def main() -> None:
    t0 = time.time()
    rows = synth.write_csv()
    texts = [r["text"] for r in rows]
    y = np.array([int(r["label"]) for r in rows])
    groups = np.array([r["group"] for r in rows])

    # 1) grouped CV on synthetic data
    oof = np.zeros(len(y))
    for tr, te in GroupKFold(n_splits=5).split(texts, y, groups):
        p = build_pipeline().fit([texts[i] for i in tr], y[tr])
        oof[te] = p.predict_proba([texts[i] for i in te])[:, 1]
    cv = metrics(y, (oof >= 0.5).astype(int), oof)

    # 2) hand-written test set
    with open(DATA / "eval_set.csv", newline="", encoding="utf-8") as f:
        ev = list(csv.DictReader(f))
    ev_y = np.array([int(r["label"]) for r in ev])
    model = RiskModel.from_csv()
    registry = load_registry()
    rule_s, ml_s, comb_s = [], [], []
    for r in ev:
        a = assess(r["text"], registry, model)
        rule_s.append(a.rule_part)
        ml_s.append(a.ml_prob)
        comb_s.append(a.risk / 100)
    rule_s, ml_s, comb_s = map(np.array, (rule_s, ml_s, comb_s))
    hand = {
        "n": int(len(ev)),
        "rules": metrics(ev_y, (rule_s >= 0.25).astype(int), rule_s),
        "model": metrics(ev_y, (ml_s >= 0.5).astype(int), ml_s),
        "combined": metrics(ev_y, (comb_s >= 0.40).astype(int), comb_s),
    }
    pred = (comb_s >= 0.40).astype(int)
    tn = int(((pred == 0) & (ev_y == 0)).sum()); fp = int(((pred == 1) & (ev_y == 0)).sum())
    fn = int(((pred == 0) & (ev_y == 1)).sum()); tp = int(((pred == 1) & (ev_y == 1)).sum())

    # signal frequency among synthetic scam texts
    freq: dict[str, int] = {}
    for t, lab in zip(texts, y):
        if lab == 1:
            for f in redflags.analyze(t):
                freq[f.rule] = freq.get(f.rule, 0) + 1

    report = {
        "generated": time.strftime("%Y-%m-%d"),
        "train": {"n": int(len(y)), "scam": int(y.sum()), "legit": int((1 - y).sum()),
                  "it": int(sum(r["lang"] == "it" for r in rows)), "en": int(sum(r["lang"] == "en" for r in rows))},
        "grouped_cv": cv,
        "handwritten": hand,
        "confusion_combined": {"tn": tn, "fp": fp, "fn": fn, "tp": tp},
        "signal_freq_scam": dict(sorted(freq.items(), key=lambda kv: -kv[1])),
        "thresholds": {"rules": 0.25, "model": 0.5, "combined": 0.40},
    }
    (DATA / "metrics.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))
    print(f"done in {time.time() - t0:.1f}s")

    # list hand-written mistakes for transparency
    for r, s, yy in zip(ev, comb_s, ev_y):
        if (s >= 0.40) != bool(yy):
            print("MISS", yy, round(float(s), 2), r["text"][:90])


if __name__ == "__main__":
    main()
