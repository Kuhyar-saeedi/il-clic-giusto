import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from redflags import analyze, level  # noqa: E402
from registry import load_registry, lookup, normalize  # noqa: E402
from quiz_data import ITEMS  # noqa: E402
import i18n  # noqa: E402


def rules(text):
    return {f.rule for f in analyze(text)}


def test_scam_offer_is_high_risk_it():
    t = "OFFERTA LAMPO solo oggi! Pillole miracolose senza ricetta, -70%. Scrivimi in DM, pagamento in crypto, spedizione discreta."
    f = analyze(t)
    assert {"no_prescription", "miracle_claims", "urgency", "risky_payment", "private_channel", "hidden_origin", "big_discount"} <= {x.rule for x in f}
    assert level(f) == "high"


def test_scam_offer_is_high_risk_en():
    t = "FLASH SALE only today! Miracle pills without prescription, -70%. DM me, pay in crypto, discreet shipping."
    assert level(analyze(t)) == "high"


def test_neutral_text_has_no_signs():
    t = "Farmacia con farmacista responsabile, orari di apertura e indirizzo. Per dubbi parla con il farmacista."
    assert analyze(t) == []
    assert level([]) == "none"


def test_small_discount_not_flagged():
    assert "big_discount" not in rules("sconto del 10% sui prodotti di igiene")


def test_single_urgency_is_caution():
    assert level(analyze("ultime scorte disponibili")) == "caution"


def test_registry_lookup():
    reg = load_registry()
    assert lookup("https://www.FarmaciaEsempio-Alfa.example/shop", reg)["name"] == "Farmacia Esempio Alfa"
    assert lookup("farmacia esempio alfa", reg) is not None
    assert lookup("farmacia-super-sconti.example", reg) is None
    assert lookup("   ", reg) is None
    assert normalize("http://user@www.a.example:8080/x") == "a.example"


def test_quiz_and_i18n_consistency():
    assert len(ITEMS) >= 5
    for lang in ("it", "en"):
        T = i18n.TEXT[lang]
        for rule in ("no_prescription", "miracle_claims", "urgency", "risky_payment", "private_channel", "hidden_origin", "big_discount"):
            assert rule in T["flags"]
    assert i18n.TEXT["it"].keys() == i18n.TEXT["en"].keys()
    for it in ITEMS:
        for k in ("it", "en", "why_it", "why_en"):
            assert it[k]
