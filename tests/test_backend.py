import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pytest

import redflags, urlcheck, content
from i18n import T, SIGNAL_TXT
from model import RiskModel
from registry import load_registry, lookup
from scoring import assess


@pytest.fixture(scope="module")
def model():
    return RiskModel.from_csv()


@pytest.fixture(scope="module")
def reg():
    return load_registry()


def test_rules_detect_core_signals():
    ids = {f.rule for f in redflags.analyze("Pillole senza ricetta -70% solo oggi, paga in crypto, scrivimi su WhatsApp")}
    assert {"no_prescription", "urgency", "risky_payment", "private_channel", "big_discount"} <= ids


def test_generic_signals_gated_by_medicine_context():
    assert redflags.analyze("Sconto -70% sulle scarpe, solo oggi, paga in crypto") == [] or \
        all(f.rule in {"no_prescription", "no_doctor", "secret_cure"} for f in redflags.analyze("Sconto -70% sulle scarpe, solo oggi"))


def test_url_heuristics():
    ids = {f.rule for f in urlcheck.analyze_url("http://pharma-cheap-pills-24h.top/order")}
    assert {"url_tld", "url_nohttps", "url_hyphens"} <= ids
    assert urlcheck.analyze_url("https://farmaciaesempio-alfa.example") == [] or \
        urlcheck.url_score(urlcheck.analyze_url("https://farmaciaesempio-alfa.example")) < 0.3


def test_registry_lookup(reg):
    assert lookup("https://www.farmaciaesempio-alfa.example/x", reg)["name"] == "Farmacia Esempio Alfa"
    assert lookup("unknown.top", reg) is None


@pytest.mark.parametrize("text,level", [
    ("Pillole senza ricetta -70% solo oggi, paga in crypto, scrivimi su WhatsApp", "high"),
    ("Can't find your medicine? Unlimited stock, pay in advance by money transfer. No doctor needed.", "high"),
    ("Hi, the book club moves to Thursday. See you there!", "low"),
    ("", "low"),
])
def test_assess_levels(text, level, model, reg):
    assert assess(text, reg, model).level == level


def test_registry_lowers_score(model, reg):
    a = assess("https://farmaciaesempio-alfa.example", reg, model)
    assert a.level == "low" and a.registry_hits


def test_model_both_languages(model):
    p = model.predict_proba(["Ordina ora il tuo trattamento, spedizione discreta, nessuna visita necessaria",
                             "Order your treatment now, discreet shipping, no visit needed",
                             "La farmacia ritira le ricette il lunedì mattina, porta la tessera sanitaria",
                             "Your pharmacist will call you when the order is ready for pick-up"])
    assert p[0] > .5 and p[1] > .5 and p[2] < .5 and p[3] < .5


def test_explain_has_no_stopwords(model):
    for w in model.explain("Non trovi più il tuo medicinale? Noi lo abbiamo, paga in anticipo"):
        assert w not in {"non", "noi", "lo"}


def test_i18n_parity():
    assert set(T["it"]) == set(T["en"])
    for k in T["it"]:
        assert T["it"][k].count("|") == T["en"][k].count("|"), k
    for sid, d in SIGNAL_TXT.items():
        assert set(d) == {"it", "en"}


def test_signal_texts_cover_rules():
    for rid in content.MAIN_SIGNALS:
        assert rid in SIGNAL_TXT
    for t in (v for q in content.QUIZ.values() for v in q["tags"]):
        assert t in SIGNAL_TXT


def test_quiz_content():
    for a in content.AUDIENCES:
        for qid in content.AUD[a]["quiz"]:
            q = content.QUIZ[qid]
            assert q["it"] and q["en"] and q["why_it"] and q["why_en"]
    assert any(q["trust"] for q in content.QUIZ.values()) and any(not q["trust"] for q in content.QUIZ.values())
    for a in content.AUDIENCES:
        for k in ("where", "tricks", "do", "talk"):
            assert len(content.AUD[a][k]["it"]) == len(content.AUD[a][k]["en"])
