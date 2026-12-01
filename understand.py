"""Plain-language intake: turns a sentence into the plan choices (audience, stage, what weighs).

Rule-based keyword matching (IT/EN), no generative AI and no data stored: the same deterministic choices
the person could make by hand in the 4 steps. If nothing is recognised it says so instead of guessing.
"""
from __future__ import annotations

import re

from search import norm, stem

# stems (see search.stem) that signal each burden
BURDEN_WORDS = {
    "travel": "viaggio viaggi viaggiare lontano lontana distanza spostamento spostamenti treno autobus aereo hotel alloggio km chilometri trasporto "
              "travel trip trips far distance train bus plane lodging transport commute drive driving",
    "cost": "soldi costo costi costa spesa spese pagare pago ticket esenzione esenzioni economico economici caro cara risparmiare rimborso rimborsi "
            "money cost costs expensive afford pay paying expenses cheaper saving reimbursement",
    "docs": "documento documenti carte carta burocrazia modulo moduli ricetta ricette rinnovo rinnovi certificato certificati pratiche scadenze "
            "paperwork document documents forms form prescription prescriptions renewal renewals certificate bureaucracy deadlines",
    "understand": "capire capisco capiamo spiegare spiegazione informazioni informazione parole difficili complicato complicati confuso confusa "
                  "understand understanding explain information confusing complicated words",
    "plan": "organizzare organizzo pianificare visite visita appuntamenti appuntamento orari calendario lavoro turni permessi "
            "organise organize schedule appointments appointment calendar work shifts leave",
    "support": "solo sola soli paura paure ansia ansioso ansiosa sostegno supporto aiuto psicologico triste stanco stanca stanchi caregiver "
               "alone lonely fear afraid scared anxious anxiety support emotional tired exhausted carer",
}
_B = {b: {stem(norm(w)) for w in ws.split()} for b, ws in BURDEN_WORDS.items()}

FAMILY = ("mio padre|mia madre|mio figlio|mia figlia|mio marito|mia moglie|mio nonno|mia nonna|mio fratello|mia sorella|genitore|genitori|figlio|figlia|"
          "bambino|bambina|bambini|my father|my mother|my dad|my mum|my mom|my son|my daughter|my husband|my wife|my parent|my parents|my child|my kid|my kids|"
          "my grandfather|my grandmother|my brother|my sister|caregiver|carer").split("|")
SENIOR = ("sono anziano|sono anziana|sono vecchio|sono vecchia|over 65|pensionato|pensionata|in pensione|i am old|i'm old|i am elderly|retired|pensioner").split("|")
YOUNG = ("studente|studentessa|universita|scuola|liceo|ragazzo|ragazza|adolescente|student|university|college|high school|teen|teenager").split("|")
STAGE_WORDS = {
    "explore": ("sto cercando|opzioni|mi informo|sto valutando|esplor|sto pensando|vorrei capire se|looking into|options|exploring|considering|thinking about|researching").split("|"),
    "ongoing": ("da anni|da mesi|da tempo|gia in cura|gia in terapia|in cura da|ormai|for years|for months|for a while|already in treatment|long time|ongoing").split("|"),
    "start": ("sto per iniziare|stiamo per iniziare|sto per cominciare|prima visita|appena|nuova diagnosi|iniziero|about to start|just diagnosed|just started|starting|first appointment|new diagnosis").split("|"),
}


def parse(text: str) -> dict:
    """Returns {'burdens': [...], 'aud': str|None, 'stage': str|None}; empty burdens = nothing recognised."""
    t = norm(text)
    words = [stem(w) for w in re.findall(r"[a-z0-9]+", t)]
    ws = set(words)
    burdens = [b for b in ("understand", "docs", "cost", "travel", "plan", "support") if ws & _B[b]]

    aud = None
    if any(k in t for k in FAMILY):
        aud = "family"
    elif any(k in t for k in SENIOR):
        aud = "senior"
    elif any(k in t for k in YOUNG):
        aud = "young"
    m = re.search(r"\b(\d{1,3})\s*(?:anni|years|yo)\b|\bho\s+(\d{1,3})\b|\bi am (\d{1,3})\b|\bi'm (\d{1,3})\b", t)
    if m and aud is None:
        age = int(next(g for g in m.groups() if g))
        aud = "senior" if age >= 65 else ("young" if age < 26 else None)

    stage = None
    for s_ in ("start", "ongoing", "explore"):
        if any(k in t for k in STAGE_WORDS[s_]):
            stage = s_
            break
    return {"burdens": burdens, "aud": aud, "stage": stage}
