"""Retrieval-only search over the app's own vetted content (no generative AI).

The answer is always an existing, human-written card, shown unchanged with its section and who to ask.
BM25 ranking + a small IT/EN synonym table; nothing is ever generated, so nothing can be invented.
"""
from __future__ import annotations

import math
import re
import unicodedata
from collections import Counter
from functools import lru_cache

import journey_content as jc

STOP = set("""a ad al alla alle allo agli ai anche che chi ci col come con da dal dalla dei del della delle di e ed il in
io la le lo lui lei ma mi ne nel nella no non o per piu poi se si su sul sulla sono un una uno tra fra ho ha hanno
the a an and or of to in on at for from with is are be do does i my me we you it this that how what can by as not no
if so than then there their they your""".split())

# each group = words that mean (about) the same thing, in IT and EN; a query word pulls in its whole group
SYN = [
    "viaggio viaggi viaggiare spostamento spostamenti trasporto trasporti treno autobus lontano distanza alloggio hotel travel trip trips transport journey far distance accommodation lodging",
    "costo costi soldi spesa spese risparmio risparmiare aiuto aiuti rimborso economico ticket esenzione esenzioni cost costs money expense expenses saving savings afford cheap reimbursement exemption exempt",
    "documento documenti carte burocrazia modulo moduli ricetta rinnovo rinnovi certificato paperwork document documents form forms prescription renewal renewals certificate bureaucracy",
    "capire spiegare spiegazione informazione informazioni parole semplici understand explain explanation information words simple plain",
    "paura ansia solo sola sostegno supporto psicologo emozioni fear anxious alone support emotional counselling",
    "organizzare pianificare piano calendario appuntamento appuntamenti agenda plan planning organise schedule appointment appointments",
    "studio studi sperimentazione sperimentazioni trial trials study studies clinical test",
    "cavia cavie guinea pig",
    "fase fasi phase phases",
    "bambino bambini figlio figli ragazzo ragazzi minore pediatrico child children kid kids son daughter teen pediatric minor",
    "anziano anziani nonno nonna senior old elderly",
    "diritti diritto consenso ritirarsi uscire rights right consent withdraw leave",
    "farmacia farmacista pharmacy pharmacist",
    "casa domicilio vicino televisita distanza home remote telehealth nearby",
    "medico dottore doctor physician gp",
    "famiglia caregiver accompagnare accompagnatore family carer companion",
    "associazione associazioni pazienti association associations patients",
]
_GROUP: dict[str, int] = {}


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s.lower())
    return "".join(c for c in s if not unicodedata.combining(c))


def stem(w: str) -> str:
    return w[:5] if len(w) > 5 else w


def tokens(text: str) -> list[str]:
    return [stem(w) for w in re.findall(r"[a-z0-9]+", norm(text)) if w not in STOP and len(w) > 1]


for gi, g in enumerate(SYN):
    for w in g.split():
        _GROUP.setdefault(stem(norm(w)), gi)
_GROUP_STEMS: dict[int, set[str]] = {}
for st_, gi in _GROUP.items():
    _GROUP_STEMS.setdefault(gi, set()).add(st_)


def expand(q_tokens: list[str]) -> list[str]:
    out = list(q_tokens)
    for t in q_tokens:
        gi = _GROUP.get(t)
        if gi is not None:
            out += [x for x in _GROUP_STEMS[gi] if x != t]
    return out


def build_docs(lang: str) -> list[dict]:
    """Every searchable card: id, section key, icon, title, text, who-to-ask ids."""
    docs: list[dict] = []
    for b in jc.BURDENS:
        d = jc.BURDEN[b]
        docs.append({"id": f"burden:{b}", "sec": "tab_j_plan", "icon": d["icon"], "title": d["name"][lang],
                     "text": d["why"][lang] + " " + " ".join(d["steps"][lang]) + " " + d["q"][lang], "ask": d["ask"]})
    for i, a in enumerate(jc.AIDS):
        docs.append({"id": f"aid:{i}", "sec": "tab_j_aid", "icon": a["icon"], "title": a["t"][lang], "text": a["d"][lang], "ask": a["ask"]})
    for i, m in enumerate(jc.MYTHS):
        docs.append({"id": f"myth:{i}", "sec": "tab_j_trials", "icon": "💬", "title": m["m"][lang], "text": m["f"][lang], "ask": ["team"]})
    for i, p in enumerate(jc.PATH):
        docs.append({"id": f"phase:{i}", "sec": "tab_j_trials", "icon": p["icon"], "title": p["t"][lang], "text": p["d"][lang], "ask": ["team"]})
    for i, r in enumerate(jc.RIGHTS[lang]):
        docs.append({"id": f"right:{i}", "sec": "tab_j_trials", "icon": "🛡️", "title": r[:60], "text": r, "ask": ["team"]})
    docs.append({"id": "kids", "sec": "tab_j_trials", "icon": "👧", "title": {"it": "Spiegare uno studio a bambini e ragazzi", "en": "Explaining a study to children and teens"}[lang], "text": jc.KIDS[lang], "ask": ["team", "gp"]})
    for s in jc.STAGES:
        d = jc.STAGE[s]
        docs.append({"id": f"stage:{s}", "sec": "tab_j_plan", "icon": d["icon"], "title": d["name"][lang], "text": d["extra"][lang], "ask": ["team"]})
    for a in jc.AUDIENCES:
        for i, t in enumerate(jc.JAUD[a]["tips"][lang]):
            docs.append({"id": f"tip:{a}:{i}", "sec": "tab_j_plan", "icon": jc.AUD[a]["icon"], "title": jc.AUD[a]["name"][lang], "text": t, "ask": ["team"]})
    return docs


class Index:
    def __init__(self, lang: str):
        self.docs = build_docs(lang)
        self.tf = [Counter(tokens(d["title"] + " " + d["title"] + " " + d["text"])) for d in self.docs]  # title counts double
        self.len = [sum(c.values()) for c in self.tf]
        self.avg = sum(self.len) / max(1, len(self.len))
        df: Counter = Counter()
        for c in self.tf:
            df.update(c.keys())
        n = len(self.docs)
        self.idf = {t: math.log(1 + (n - f + .5) / (f + .5)) for t, f in df.items()}

    def search(self, query: str, k: int = 5, k1: float = 1.5, b: float = .75) -> list[tuple[float, dict]]:
        q = tokens(query)
        if not q:
            return []
        orig, extra = set(q), [t for t in expand(q) if t not in q]
        scored = []
        for doc, tf, ln in zip(self.docs, self.tf, self.len):
            score = 0.0
            for t in orig | set(extra):
                f = tf.get(t, 0)
                if not f:
                    continue
                w = 1.0 if t in orig else .6  # synonyms count a bit less than the user's own words
                score += w * self.idf.get(t, 0) * f * (k1 + 1) / (f + k1 * (1 - b + b * ln / self.avg))
            if score > 0:
                scored.append((score, doc))
        scored.sort(key=lambda x: -x[0])
        if scored:  # drop weak tail matches (below 35% of the best one)
            scored = [x for x in scored if x[0] >= .35 * scored[0][0]]
        return scored[:k]


@lru_cache(maxsize=4)
def index(lang: str) -> Index:
    return Index(lang)


def search(query: str, lang: str, k: int = 5) -> list[tuple[float, dict]]:
    return index(lang).search(query, k)
