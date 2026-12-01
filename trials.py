"""Open clinical-study registry (ClinicalTrials.gov API v2) -> plain-language cards.

* Only public registry facts are shown. Treatment/intervention names are deliberately NOT shown:
  the tool never suggests a medicine; it links to the official registry page instead.
* No LLM at runtime: the 'plain words' come from fixed templates over structured fields.
* If the registry cannot be reached the app falls back to clearly labelled SIMULATED examples.
"""
from __future__ import annotations

import json
import re
import urllib.parse
import urllib.request

API = "https://clinicaltrials.gov/api/v2/studies"
STUDY_URL = "https://clinicaltrials.gov/study/{nct}"


def build_url(term: str, page_size: int = 25) -> str:
    q = {
        "query.cond": term,
        "query.locn": "Italy",
        "filter.overallStatus": "RECRUITING",
        "pageSize": str(page_size),
        "format": "json",
    }
    return API + "?" + urllib.parse.urlencode(q)


def fetch(term: str, page_size: int = 25, timeout: int = 10) -> list[dict]:
    req = urllib.request.Request(build_url(term, page_size), headers={"User-Agent": "il-clic-giusto/2.0 (educational)"})
    with urllib.request.urlopen(req, timeout=timeout) as r:  # noqa: S310 - fixed https host
        data = json.loads(r.read().decode("utf-8"))
    return [parse(s) for s in data.get("studies", [])]


def _years(txt: str | None) -> float | None:
    """'18 Years' -> 18, '6 Months' -> 0.5, None -> None."""
    if not txt:
        return None
    m = re.match(r"\s*(\d+(?:\.\d+)?)\s*(year|month|week|day)", txt.lower())
    if not m:
        return None
    n, unit = float(m.group(1)), m.group(2)
    return n / {"year": 1, "month": 12, "week": 52, "day": 365}[unit]


def parse(study: dict) -> dict:
    p = study.get("protocolSection", {})
    ident, status = p.get("identificationModule", {}), p.get("statusModule", {})
    design, cond = p.get("designModule", {}), p.get("conditionsModule", {})
    elig, loc = p.get("eligibilityModule", {}), p.get("contactsLocationsModule", {})
    sponsor = p.get("sponsorCollaboratorsModule", {}).get("leadSponsor", {})
    cities, sites = [], []
    for l in loc.get("locations", []) or []:
        if l.get("country") == "Italy" and l.get("status", "RECRUITING") in ("RECRUITING", "NOT_YET_RECRUITING", "ENROLLING_BY_INVITATION"):
            c = (l.get("city") or "").strip()
            if c and c not in cities:
                cities.append(c)
            fac = (l.get("facility") or "").strip()
            if c and (fac, c) not in [(x["facility"], x["city"]) for x in sites]:
                sites.append({"facility": fac, "city": c})
    phases = design.get("phases") or ["NA"]
    return {
        "nct": ident.get("nctId", ""),
        "title": ident.get("briefTitle") or ident.get("officialTitle") or "",
        "status": status.get("overallStatus", ""),
        "phase": phases[-1] if phases else "NA",
        "type": design.get("studyType", ""),
        "conditions": (cond.get("conditions") or [])[:3],
        "min_age": _years(elig.get("minimumAge")),
        "max_age": _years(elig.get("maximumAge")),
        "sex": elig.get("sex", "ALL"),
        "cities": cities,
        "sites": sites,
        "sponsor": sponsor.get("name", ""),
        "simulated": False,
    }


def age_ok(s: dict, band: str) -> bool:
    lo, hi = s.get("min_age"), s.get("max_age")
    lo = 0 if lo is None else lo
    hi = 200 if hi is None else hi
    if band == "child":
        return lo < 18
    if band == "adult":
        return lo <= 64 and hi >= 18
    if band == "senior":
        return hi >= 65
    return True


def age_text(s: dict, lang: str) -> str:
    lo, hi = s.get("min_age"), s.get("max_age")
    f = lambda x: str(int(x)) if x >= 1 else ("<1" if x > 0 else "0")  # noqa: E731
    if lo is None and hi is None:
        return "tutte le età" if lang == "it" else "all ages"
    if hi is None:
        return f"da {f(lo)} anni" if lang == "it" else f"{f(lo)}+ years"
    if lo is None:
        return f"fino a {f(hi)} anni" if lang == "it" else f"up to {f(hi)} years"
    return f"{f(lo)}–{f(hi)} anni" if lang == "it" else f"{f(lo)}–{f(hi)} years"


SEX = {"ALL": {"it": "donne e uomini", "en": "women and men"},
       "FEMALE": {"it": "solo donne", "en": "women only"},
       "MALE": {"it": "solo uomini", "en": "men only"}}
TYPE = {"INTERVENTIONAL": {"it": "Si prova un trattamento o un intervento e si osserva l'effetto.",
                           "en": "A treatment or intervention is tried and its effect is observed."},
        "OBSERVATIONAL": {"it": "Si osservano le persone senza cambiare le loro cure.",
                          "en": "People are observed without changing their care."},
        "EXPANDED_ACCESS": {"it": "Accesso a un trattamento ancora non approvato in casi particolari.",
                            "en": "Access to a not-yet-approved treatment in special cases."}}


def plain(s: dict, lang: str, phases: dict) -> dict:
    """Fixed-template plain-language summary of a parsed study."""
    cities = s["cities"]
    shown = ", ".join(cities[:6]) + (f" (+{len(cities) - 6})" if len(cities) > 6 else "")
    return {
        "what": TYPE.get(s["type"], {"it": "Tipo di studio non indicato.", "en": "Study type not stated."})[lang],
        "phase": phases.get(s["phase"], phases["NA"])[lang],
        "who": f"{age_text(s, lang)}, {SEX.get(s['sex'], SEX['ALL'])[lang]}",
        "where": shown or ("sedi non indicate" if lang == "it" else "sites not listed"),
        "sponsor": s["sponsor"],
    }


SAMPLE = [
    {"nct": "SIMULATED-001", "title": "Simulated example study A (not real)", "status": "RECRUITING", "phase": "PHASE3",
     "type": "INTERVENTIONAL", "conditions": ["Example condition"], "min_age": 18, "max_age": 75, "sex": "ALL",
     "cities": ["Roma", "Milano", "Napoli"], "sponsor": "Example Sponsor", "simulated": True},
    {"nct": "SIMULATED-002", "title": "Simulated example study B (not real)", "status": "RECRUITING", "phase": "PHASE2",
     "type": "INTERVENTIONAL", "conditions": ["Example condition"], "min_age": 6, "max_age": 17, "sex": "ALL",
     "cities": ["Torino", "Genova"], "sponsor": "Example Sponsor", "simulated": True},
    {"nct": "SIMULATED-003", "title": "Simulated example study C (not real)", "status": "RECRUITING", "phase": "NA",
     "type": "OBSERVATIONAL", "conditions": ["Example condition"], "min_age": 65, "max_age": None, "sex": "ALL",
     "cities": ["Bologna", "Firenze", "Bari", "Palermo"], "sponsor": "Example Sponsor", "simulated": True},
]
