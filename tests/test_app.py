import sys
from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parent.parent / "app.py")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


def fresh():
    return AppTest.from_file(APP, default_timeout=30).run()


def test_renders_without_exception():
    at = fresh()
    assert not at.exception
    assert len(at.tabs) == 3


def test_seller_check():
    at = fresh()
    at.text_input(key="seller_query").set_value("farmaciaesempio-alfa.example").run()
    assert not at.exception and len(at.success) == 1
    at.text_input(key="seller_query").set_value("sito-falso.example").run()
    assert len(at.error) == 1


def test_offer_analysis_and_english():
    at = fresh()
    at.radio(key="lang_choice").set_value("English").run()
    at.text_area(key="offer_text").set_value("Only today! pills without prescription, pay in crypto").run()
    next(b for b in at.button if b.label == "Analyse").click().run()
    assert not at.exception and len(at.error) == 1


def test_quiz_scores():
    at = fresh()
    answers = {"q1": False, "q2": True, "q3": False, "q4": True, "q5": False, "q6": False}
    for qid, trust in answers.items():
        at.radio(key=f"quiz_{qid}").set_value(
            "Mi fiderei (sembra autorizzato)" if trust else "Non mi fiderei (segnali d'allarme)"
        )
    next(b for b in at.button if b.label == "Controlla le risposte").click().run()
    assert not at.exception
    assert any("6 su 6" in s.value for s in at.subheader)
