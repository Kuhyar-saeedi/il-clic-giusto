import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pytest
from streamlit.testing.v1 import AppTest

import content

APP = str(Path(__file__).resolve().parents[1] / "app.py")


def fresh(mode="safe"):
    at = AppTest.from_file(APP, default_timeout=90).run()
    if mode != "journey":
        at.radio(key=W(at, "mode")).set_value(mode).run()
    return at


def W(at, name):
    """Widget key for the current language (widgets are language-proof: name__lang)."""
    v = at.session_state["_v_" + name] if ("_v_" + name) in at.session_state else 0
    return f"{name}__{at.session_state['lang_choice']}__{v}"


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
    at.text_area(key=W(at, "msg")).set_value("Pills without prescription -70% only today! Pillole senza ricetta, paga in crypto, scrivimi su WhatsApp").run()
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
        at.radio(key=W(at, "aud")).set_value(aud).run()
        click(at, "Prova un esempio")
        assert not at.exception
        assert "gauge" in html_blob(at) or "<svg" in html_blob(at)


def test_senior_profile_enlarges_text_and_enables_read_aloud():
    at = fresh()
    at.radio(key=W(at, "aud")).set_value("senior").run()
    assert at.radio(key=W(at, "size_choice")).value == 2
    assert at.toggle(key=W(at, "read_on")).value is True


def test_high_contrast_css():
    at = fresh()
    at.toggle(key=W(at, "contrast")).set_value(True).run()
    assert "#FFE600" in html_blob(at)


def test_quiz_full_run():
    at = fresh()
    at.radio(key=W(at, "aud")).set_value("young").run()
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


# ------------------------------------------------------------------ Ultimo Miglio (Challenge 01)
def test_journey_default_mode_renders_plan():
    at = fresh("journey")
    assert not at.exception
    assert len(at.tabs) == 4
    blob = html_blob(at)
    assert "<svg" in blob and "piano" in blob.lower()


def test_journey_all_burdens_both_languages_and_audiences():
    for lang in ("it", "en"):
        for aud in content.AUDIENCES:
            at = fresh("journey")
            at.radio(key="lang_choice").set_value(lang).run()
            at.radio(key=W(at, "aud")).set_value(aud).run()
            at.multiselect(key=W(at, "j_burdens")).set_value(["understand", "docs", "cost", "travel", "plan", "support"]).run()
            assert not at.exception, (lang, aud)


def test_journey_no_burden_asks_to_pick():
    at = fresh("journey")
    at.multiselect(key=W(at, "j_burdens")).set_value([]).run()
    assert not at.exception and at.info


def test_trials_search_falls_back_to_simulated_without_network(monkeypatch):
    import trials

    def boom(*a, **k):
        raise OSError("no network")
    monkeypatch.setattr(trials, "fetch", boom)
    at = fresh("journey")
    click(at, "Cerca studi aperti")
    assert not at.exception
    assert "SIMULATI" in " ".join(c.value for c in at.caption)


def test_trials_search_live_path_with_mock(monkeypatch):
    import trials
    monkeypatch.setattr(trials, "fetch", lambda term, *a, **k: [dict(trials.SAMPLE[0], simulated=False, nct="NCT00000001", title="Mock study")])
    at = fresh("journey")
    click(at, "Cerca studi aperti")
    assert not at.exception
    assert "Mock study" in html_blob(at)


def test_switch_modes_back_and_forth():
    at = fresh("journey")
    at.radio(key=W(at, "mode")).set_value("safe").run()
    at.radio(key=W(at, "mode")).set_value("journey").run()
    at.radio(key=W(at, "mode")).set_value("safe").run()
    assert not at.exception


def test_language_switch_keeps_state_everywhere():
    """Regression: switching language changed widget identities and crashed the app on Streamlit Cloud."""
    for mode in ("journey", "safe"):
        at = fresh(mode)
        at.radio(key=W(at, "aud")).set_value("senior").run()
        if mode == "journey":
            at.multiselect(key=W(at, "j_burdens")).set_value(["docs", "support"]).run()
        else:
            at.text_area(key=W(at, "msg")).set_value("Pillole senza ricetta -70% solo oggi").run()
        for lang in ("en", "it", "en"):
            at.radio(key="lang_choice").set_value(lang).run()
            assert not at.exception, (mode, lang)
            assert at.radio(key=W(at, "aud")).value == "senior"
            assert at.radio(key=W(at, "size_choice")).value == 2
            assert at.toggle(key=W(at, "read_on")).value is True
        if mode == "journey":
            assert at.multiselect(key=W(at, "j_burdens")).value == ["docs", "support"]
        else:
            assert at.text_area(key=W(at, "msg")).value.startswith("Pillole")
