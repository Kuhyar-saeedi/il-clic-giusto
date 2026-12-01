import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pytest
from streamlit.testing.v1 import AppTest

import journey_content as jc

APP = str(Path(__file__).resolve().parents[1] / "app.py")


def fresh():
    return AppTest.from_file(APP, default_timeout=90).run()


def W(at, name):
    """Widget key for the current language (widgets are language-proof: name__lang__version)."""
    v = at.session_state["_v_" + name] if ("_v_" + name) in at.session_state else 0
    return f"{name}__{at.session_state['lang_choice']}__{v}"


def go(at, n):
    at.session_state["step"] = n
    at.run()
    return at


def click(at, label_part):
    [b for b in at.button if label_part in b.label][0].click().run()


def blob(at):
    return " ".join(m.value for m in at.markdown)


def test_renders_plan_with_map():
    at = fresh()
    assert not at.exception
    assert len(at.tabs) == 4
    assert 'class="stepper"' in blob(at) and "<svg" not in blob(at)  # first page is light: no map yet
    go(at, 4)
    assert not at.exception and "<svg" in blob(at) and "piano" in blob(at).lower()


def test_wizard_steps_next_back_and_gate():
    at = fresh()
    assert at.session_state["step"] == 0
    for expected in (1, 2, 3):
        click(at, "Avanti")
        assert at.session_state["step"] == expected
    at.button_group(key=W(at, "j_burdens")).set_value([]).run()
    assert [b for b in at.button if "Avanti" in b.label][0].disabled  # cannot continue with nothing picked
    at.button_group(key=W(at, "j_burdens")).set_value(["docs"]).run()
    click(at, "Avanti")
    assert at.session_state["step"] == 4 and not at.exception and "<svg" in blob(at)
    click(at, "Indietro")
    assert at.session_state["step"] == 3
    go(at, 4)
    click(at, "Ricomincia")
    assert at.session_state["step"] == 0


def test_bottom_nav_switches_between_chosen_topics():
    at = fresh()
    at.session_state["j_burdens"] = ["docs", "travel", "support"]
    go(at, 4)
    keys = [b.key for b in at.button if (b.key or "").startswith("nav_")]
    assert keys == ["nav_overview_it", "nav_docs_it", "nav_travel_it", "nav_support_it"]  # only the chosen topics, in order
    click(at, "🚆")
    assert at.session_state["nav"] == "travel" and not at.exception
    assert "Distanza e viaggi" in blob(at) and "google.com/maps/search" in blob(at)
    click(at, "🗺️")
    assert at.session_state["nav"] == "overview" and "<svg" in blob(at)


def test_all_burdens_all_audiences_both_languages():
    for lang in ("it", "en"):
        for aud in jc.AUDIENCES:
            at = fresh()
            at.radio(key="lang_choice").set_value(lang).run()
            at.button_group(key=W(at, "aud")).set_value(aud).run()
            go(at, 3)
            at.button_group(key=W(at, "j_burdens")).set_value(list(jc.BURDENS)).run()
            go(at, 4)
            assert not at.exception, (lang, aud)
            for b_ in jc.BURDENS:  # every topic page renders, with map links
                at.session_state["nav"] = b_
                at.run()
                assert not at.exception, (lang, aud, b_)
                assert "google.com/maps/search" in blob(at)


def test_no_burden_asks_to_pick():
    at = fresh()
    go(at, 3)
    at.button_group(key=W(at, "j_burdens")).set_value([]).run()
    assert not at.exception and at.info


def test_senior_profile_enlarges_text_and_enables_read_aloud():
    at = fresh()
    at.button_group(key=W(at, "aud")).set_value("senior").run()
    assert at.radio(key=W(at, "size_choice")).value == 2
    assert at.toggle(key=W(at, "read_on")).value is True


def test_high_contrast_css():
    at = fresh()
    at.toggle(key=W(at, "contrast")).set_value(True).run()
    assert "#FFE600" in blob(at)


def test_language_switch_keeps_state():
    """Regression: switching language changed widget identities and crashed the app on Streamlit Cloud."""
    at = fresh()
    at.button_group(key=W(at, "aud")).set_value("senior").run()
    go(at, 3)
    at.button_group(key=W(at, "j_burdens")).set_value(["docs", "support"]).run()
    for lang in ("en", "it", "en"):
        at.radio(key="lang_choice").set_value(lang).run()
        assert not at.exception, lang
        assert at.session_state["aud"] == "senior" and at.session_state["step"] == 3
        assert at.radio(key=W(at, "size_choice")).value == 2
        assert at.button_group(key=W(at, "j_burdens")).value == ["docs", "support"]
    go(at, 0)
    assert at.button_group(key=W(at, "aud")).value == "senior"
    at.session_state["view"] = "about"
    at.run()
    assert not at.exception and "Care reaches you" in blob(at)


def test_trials_fall_back_to_simulated_without_network(monkeypatch):
    import trials

    def boom(*a, **k):
        raise OSError("no network")
    monkeypatch.setattr(trials, "fetch", boom)
    at = fresh()
    click(at, "Cerca studi aperti")
    assert not at.exception
    assert "SIMULATI" in " ".join(c.value for c in at.caption)


def test_trials_live_path_with_mock(monkeypatch):
    import streamlit as st
    import trials
    st.cache_data.clear()
    monkeypatch.setattr(trials, "fetch", lambda term, *a, **k: [dict(trials.SAMPLE[0], simulated=False, nct="NCT00000001", title="Mock study")])
    at = fresh()
    click(at, "Cerca studi aperti")
    assert not at.exception and "Mock study" in blob(at)


def test_trial_sites_have_map_and_route_links(monkeypatch):
    import streamlit as st
    import trials
    st.cache_data.clear()
    mock = dict(trials.SAMPLE[0], simulated=False, nct="NCT00000002", title="Mock 2",
                sites=[{"facility": "Ospedale A", "city": "Roma"}, {"facility": "", "city": "Bari"}])
    monkeypatch.setattr(trials, "fetch", lambda term, *a, **k: [mock])
    at = fresh()
    go(at, 1)
    at.text_input(W(at, "city")).set_value("Napoli").run()
    click(at, "Cerca studi aperti")
    assert not at.exception
    urls = [getattr(b, "url", "") or "" for b in at.get("link_button")] if hasattr(at, "get") else []
    assert any("maps/search" in u and "Ospedale+A" in u for u in urls)
    assert any("maps/dir" in u and "origin=Napoli" in u for u in urls)


def test_who_pills_are_map_links_and_city_is_used():
    at = fresh()
    go(at, 1)
    at.text_input(W(at, "city")).set_value("Bari").run()
    go(at, 4)
    at.session_state["nav"] = "docs"
    at.run()
    assert not at.exception
    assert "Bari" in blob(at) and "google.com/maps/search" in blob(at)
    # language switch keeps the city and still renders
    at.radio("lang_choice").set_value("en").run()
    assert not at.exception and at.session_state["city"] == "Bari"


def test_search_tab_shows_cards_in_both_languages():
    at = fresh()
    at.text_input(W(at, "q")).set_value("non ho i soldi per il treno").run()
    assert not at.exception and "Viaggiare" in blob(at) or "viagg" in blob(at).lower()
    at.radio("lang_choice").set_value("en").run()
    assert not at.exception and at.session_state["q"] == "non ho i soldi per il treno"
    at.text_input(W(at, "q")).set_value("zzzz").run()
    assert not at.exception and any("No card found" in i.value for i in at.info)


def test_search_example_button_fills_query():
    at = fresh()
    click(at, "placebo")
    assert not at.exception and at.session_state["q"].lower().startswith("cos")


def test_stats_share_and_large_print():
    at = go(fresh(), 4)
    b = blob(at)
    assert 'class="stats"' in b and "help" in b
    assert any("grandi" in x.proto.label.lower() for x in at.get("download_button"))
    urls = [getattr(x, "url", "") or "" for x in at.get("link_button")]
    assert any(u.startswith("https://wa.me/?text=") for u in urls)
    assert any(u.startswith("mailto:") for u in urls)


def test_large_print_plan_is_bigger():
    import printable
    small = printable.plan_html("it", "x", [], [], [], [])
    big = printable.plan_html("it", "x", [], [], [], [], big=True)
    assert "21px" in big and "21px" not in small


def test_intent_box_builds_the_plan():
    at = fresh()
    at.text_input(W(at, "intent")).set_value("Ho 72 anni, sono solo e non capisco le carte").run()
    click(at, "Crea il mio piano")
    assert not at.exception
    assert at.session_state["step"] == 4 and at.session_state["aud"] == "senior"
    assert set(at.session_state["j_burdens"]) >= {"docs", "support", "understand"}
    assert at.radio(key=W(at, "size_choice")).value == 2  # senior profile still enlarges the text
    assert len(at.chat_message) == 2 and "<svg" in blob(at)
    click(at, "Indietro")
    assert at.session_state["step"] == 3 and len(at.chat_message) == 0


def test_intent_box_unrecognised_stays_on_step_one_and_en_works():
    at = fresh()
    at.text_input(W(at, "intent")).set_value("xyzzy").run()
    click(at, "Crea il mio piano")
    assert at.session_state["step"] == 0 and any("Non ho riconosciuto" in i.value for i in at.info)
    at.radio("lang_choice").set_value("en").run()
    at.text_input(W(at, "intent")).set_value("My father has been in treatment for years, the paperwork is exhausting").run()
    click(at, "Create my plan")
    assert not at.exception and at.session_state["step"] == 4 and at.session_state["j_stage"] == "ongoing"


def test_about_page_from_menu_has_notes_and_links_and_no_footer():
    at = fresh()
    assert 'class="footer"' not in blob(at)  # footer removed from the main pages
    click(at, "Chi siamo")
    assert at.session_state["view"] == "about" and not at.exception
    urls = [getattr(x, "url", "") or "" for x in at.get("link_button")]
    assert any("salute.gov.it" in u for u in urls) and any("github.com/Kuhyar-saeedi" in u for u in urls)
    assert "Team 14" in blob(at) and "Licenza MIT" in blob(at)
    click(at, "Indietro")
    assert at.session_state["view"] == "main" and len(at.tabs) == 4
    at.radio("lang_choice").set_value("en").run()
    click(at, "About and information")
    assert not at.exception and "MIT licence" in blob(at)
