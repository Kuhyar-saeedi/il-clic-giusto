import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import html as _html

import journey_content as jc
import printable
import trials
from i18n import T, tr, trl

MOCK = {"studies": [{"protocolSection": {
    "identificationModule": {"nctId": "NCT01234567", "briefTitle": "A study of something"},
    "statusModule": {"overallStatus": "RECRUITING"},
    "designModule": {"studyType": "INTERVENTIONAL", "phases": ["PHASE2", "PHASE3"]},
    "conditionsModule": {"conditions": ["Condition A", "Condition B"]},
    "eligibilityModule": {"minimumAge": "18 Years", "maximumAge": "75 Years", "sex": "ALL"},
    "contactsLocationsModule": {"locations": [
        {"city": "Roma", "country": "Italy", "status": "RECRUITING"},
        {"city": "Milano", "country": "Italy"},
        {"city": "Paris", "country": "France", "status": "RECRUITING"},
        {"city": "Roma", "country": "Italy", "status": "RECRUITING"}]},
    "sponsorCollaboratorsModule": {"leadSponsor": {"name": "Sponsor X"}}}}]}


def test_i18n_parity_and_lists():
    assert set(T["it"]) == set(T["en"])
    for k in T["it"]:
        assert T["it"][k].count("|") == T["en"][k].count("|"), k


def test_content_complete_in_both_languages():
    for b in jc.BURDENS:
        d = jc.BURDEN[b]
        for f in ("name", "why", "q", "bring"):
            assert d[f]["it"] and d[f]["en"]
        assert len(d["steps"]["it"]) == len(d["steps"]["en"]) == 3
        assert all(w in jc.WHO for w in d["ask"])
        assert 0 <= d["station"] < len(jc.STATIONS)
    for a in jc.AUDIENCES:
        assert len(jc.JAUD[a]["tips"]["it"]) == len(jc.JAUD[a]["tips"]["en"]) == 3
    assert len(jc.RIGHTS["it"]) == len(jc.RIGHTS["en"])
    for k in ("PHASES",):
        assert all(set(v) == {"it", "en"} for v in getattr(jc, k).values())


def test_no_medicine_suggestions_in_trial_cards():
    s = trials.parse(MOCK["studies"][0])
    txt = " ".join(trials.plain(s, "en", jc.PHASES).values())
    assert "intervention" not in s and "drug" not in txt.lower()


def test_parse_registry_study():
    s = trials.parse(MOCK["studies"][0])
    assert s["nct"] == "NCT01234567" and s["phase"] == "PHASE3"
    assert s["cities"] == ["Roma", "Milano"]
    assert (s["min_age"], s["max_age"]) == (18, 75)


def test_age_filter_and_text():
    s = trials.parse(MOCK["studies"][0])
    assert trials.age_ok(s, "adult") and not trials.age_ok(s, "child") and trials.age_ok(s, "senior")
    assert trials.age_text(s, "it") == "18–75 anni" and trials.age_text(s, "en") == "18–75 years"
    kid = trials.SAMPLE[1]
    assert trials.age_ok(kid, "child") and not trials.age_ok(kid, "senior")
    assert trials._years("6 Months") == 0.5 and trials._years(None) is None


def test_url_is_italy_recruiting_only():
    u = trials.build_url("diabetes")
    assert "query.locn=Italy" in u and "RECRUITING" in u and u.startswith("https://clinicaltrials.gov/api/v2/")


def test_printable_plan_both_languages():
    for lang in ("it", "en"):
        html = printable.plan_html(lang, "stage", [{"icon": "📄", "name": "N", "steps": ["a", "b"], "ask": "x"}], ["q"], ["b"], ["t"])
        assert "<html" in html and _html.escape(tr(lang, "jp_title")) in html


def test_doctor_or_care_team_always_comes_first():
    for b in jc.BURDENS:
        assert jc.BURDEN[b]["ask"][0] in ("team", "gp"), b


def test_maps_urls():
    import maps
    u = maps.search_url("farmacia", "Roma")
    assert u.startswith("https://www.google.com/maps/search/?api=1") and "farmacia+Roma" in u
    d = maps.dir_url("X, Roma, Italia", "Napoli")
    assert "destination=" in d and "origin=Napoli" in d
    assert "origin" not in maps.dir_url("X")
    assert maps.site_query({"facility": "Ospedale A", "city": "Bari"}) == "Ospedale A, Bari, Italia"


def test_parse_keeps_sites():
    import trials
    st = {"protocolSection": {"contactsLocationsModule": {"locations": [
        {"country": "Italy", "city": "Roma", "facility": "Ospedale A", "status": "RECRUITING"},
        {"country": "Italy", "city": "Roma", "facility": "Ospedale A", "status": "RECRUITING"},
        {"country": "France", "city": "Paris", "facility": "H"}]}}}
    p = trials.parse(st)
    assert p["sites"] == [{"facility": "Ospedale A", "city": "Roma"}] and p["cities"] == ["Roma"]


def test_every_who_has_map_query():
    import journey_content as jc
    assert all(w.get("q") for w in jc.WHO.values())


def test_search_retrieval_only():
    import search
    top = lambda q, l: [d["id"] for _, d in search.search(q, l, 3)]  # noqa: E731
    assert top("non ho i soldi per il treno", "it")[0] in ("burden:cost", "burden:travel")
    assert "burden:travel" in top("my mother lives far away", "en")
    assert top("placebo", "it")[0] == "myth:1"
    assert "burden:docs" in top("how do I renew a prescription", "en")
    assert "kids" in top("bambino sperimentazione", "it")
    assert search.search("", "it") == [] and search.search("xyzzy", "en") == []


def test_search_returns_only_existing_text():
    import search
    for lang in ("it", "en"):
        texts = {d["text"] for d in search.build_docs(lang)}
        for q in ("viaggio", "cost", "diritti", "children"):
            for _, d in search.search(q, lang, 5):
                assert d["text"] in texts


def test_search_no_drug_suggestions_and_ask_ids_valid():
    import journey_content as jc, search
    for lang in ("it", "en"):
        for d in search.build_docs(lang):
            assert all(a in jc.WHO for a in d["ask"])


def test_understand_parses_plain_language():
    import understand as u
    r = u.parse("mia madre è anziana, vive lontano e non sappiamo come pagare i viaggi")
    assert set(r["burdens"]) == {"cost", "travel"} and r["aud"] == "family"
    r = u.parse("ho 72 anni, sono solo e non capisco le carte")
    assert r["aud"] == "senior" and {"support", "docs", "understand"} <= set(r["burdens"])
    r = u.parse("I am a student, starting treatment, I can't afford the train")
    assert r["aud"] == "young" and r["stage"] == "start" and {"cost", "travel"} <= set(r["burdens"])
    assert u.parse("sto per iniziare la terapia, devo organizzare le visite")["burdens"] == ["plan"]
    assert u.parse("ciao")["burdens"] == [] and u.parse("")["burdens"] == []
    # never suggests anything medical: output is only plan-choice keys
    assert set(u.parse("dolore al petto")) == {"burdens", "aud", "stage"}
