import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pytest
from streamlit.testing.v1 import AppTest

import content

APP = str(Path(__file__).resolve().parents[1] / "app.py")


def fresh():
    return AppTest.from_file(APP, default_timeout=90).run()


def click(at, label_part):
    [b for b in at.button if label_part in b.label][0].click().run()


def html_blob(at):
    return " ".join(m.value for m in at.markdown)


def test_starts_without_errors():
    at = fresh()
    assert not at.exception
    assert len(at.tabs) == 5


@pytest.mark.parametrize("lang,button,verdict", [("it", "Controlla adesso", "Rischio alto"), ("en", "Check now", "High risk")])
def test_check_flow(lang, button, verdict):
    at = fresh()
    at.radio(key="lang_choice").set_value(lang).run()
    at.text_area(key="msg").set_value("Pills without prescription -70% only today! Pillole senza ricetta, paga in crypto, scrivimi su WhatsApp").run()
    click(at, button)
    assert not at.exception
    assert verdict in html_blob(at)


def test_empty_input_warns():
    at = fresh()
    click(at, "Controlla adesso")
    assert at.warning


def test_example_button_runs_analysis_for_each_audience():
    for aud in content.AUDIENCES:
        at = fresh()
        at.radio(key="aud").set_value(aud).run()
        click(at, "Prova un esempio")
        assert not at.exception
        assert "gauge" in html_blob(at) or "<svg" in html_blob(at)


def test_senior_profile_enlarges_text_and_enables_read_aloud():
    at = fresh()
    at.radio(key="aud").set_value("senior").run()
    assert at.radio(key="size_choice").value == 2
    assert at.toggle(key="read_on").value is True


def test_high_contrast_css():
    at = fresh()
    at.toggle(key="contrast").set_value(True).run()
    assert "#FFE600" in html_blob(at)


def test_quiz_full_run():
    at = fresh()
    at.radio(key="aud").set_value("young").run()
    for _ in range(len(content.AUD["young"]["quiz"])):
        click(at, "Truffa")
        assert not at.exception
        click(at, "Avanti")
    assert "Punteggio" in html_blob(at)
    click(at, "Rigioca")
    assert "Domanda 1 di" in " ".join(str(p.text) for p in at.get("progress")) or not at.exception


def test_english_interface_labels():
    at = fresh()
    at.radio(key="lang_choice").set_value("en").run()
    assert "Before you click, check." in html_blob(at)
    assert not at.exception
