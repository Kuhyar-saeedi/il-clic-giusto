"""Explainable red-flag rules for online medicine offers, ads and messages.

Every signal has an id, a weight and a plain-language explanation (see i18n.py).
Generic signals (discounts, urgency, private chats, payments...) only count when
the text is about medicines/health products ("medicine context"): a 50% sale on
used books is not a warning sign. The module never names, suggests or compares
medicines or prices.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

MED_CONTEXT = re.compile(
    r"medicin|farmac|pillol|compress|integrator|terapi|\bcur[ae]\b|trattament|ricett|prescrizion|"
    r"capsul|pastigli|dimagr|prestazion|anticad|pharmac|medic|\bpills?\b|tablets?|capsules?|"
    r"treatment|therap|\bdrugs?\b|prescription|supplement|slimming|refill|\brx\b",
    re.I,
)

# (rule id, weight, patterns, gated by medicine context)
RULES: list[tuple[str, int, list[str], bool]] = [
    (
        "no_prescription",
        4,
        [
            r"senza\s+(?:la\s+)?(?:ricette?|prescrizione)",
            r"non\s+serve\s+(?:la\s+)?ricetta",
            r"ricetta\s+non\s+(?:necessaria|richiesta)",
            r"niente\s+ricett\w*",
            r"no\s+prescription",
            r"without\s+(?:a\s+)?prescription",
            r"no\s+rx\b",
            r"no\s+prescription\s+checks?",
        ],
        False,
    ),
    (
        "no_doctor",
        3,
        [
            r"non\s+serve\s+(?:il\s+)?medico",
            r"senza\s+(?:visita|controllo)\s+medic\w*",
            r"senza\s+passare\s+dal\s+medico",
            r"niente\s+visit\w*",
            r"no\s+(?:need\s+(?:to\s+see\s+)?(?:a\s+)?doctor|doctor\s+needed)",
            r"without\s+(?:seeing\s+)?(?:a\s+)?doctor",
        ],
        False,
    ),
    (
        "secret_cure",
        2,
        [
            r"cura\s+segreta|secret\s+cure",
            r"medici\s+non\s+(?:ti\s+)?(?:dicono|vogliono|prescrivono)",
            r"doctors?\s+(?:don.t|do\s+not)\s+want|(?:doctors?|pharma\w*)\s+hides?|hide\s+from\s+you",
        ],
        False,
    ),
    (
        "miracle_claims",
        2,
        [
            r"miracol",
            r"100\s*%\s*(?:efficace|garantit\w*|sicur\w*|effective|guaranteed)",
            r"guarisc\w+\s+(?:in|subito|definitivamente)",
            r"garantit[oa]|risultati\s+garantiti",
            r"\bmiracle\b",
            r"\bguaranteed\b",
            r"cure[sd]?\s+(?:in\s+\d+|overnight)",
            r"perdi\s+\d+\s*kg|lose\s+\d+\s*kg",
        ],
        True,
    ),
    (
        "urgency",
        1,
        [
            r"solo\s+oggi",
            r"ultim[ei]\s+(?:\d+\s+)?(?:pezzi|scorte|confezioni|disponibilit\w*)",
            r"scorte\s+in\s+esaurimento",
            r"affrett\w*",
            r"offerta\s+(?:lampo|a\s+tempo|scade)",
            r"(?:entro|until|by)\s+(?:oggi|stasera|mezzanotte|midnight|tonight)",
            r"fino\s+a\s+mezzanotte",
            r"only\s+today",
            r"limited\s+(?:time|stock|offer)",
            r"last\s+(?:\d+\s+)?(?:pieces|boxes|chance)",
            r"act\s+now|hurry|flash\s+(?:sale|deal)",
        ],
        True,
    ),
    (
        "risky_payment",
        4,
        [
            r"bitcoin|\bbtc\b|crypto|criptovalut\w*|\busdt\b",
            r"gift\s*card|carta\s+regalo",
            r"money\s+transfer|trasferimento\s+di\s+denaro|ricarica\b",
            r"pagamento\s+anticipato|payment\s+in\s+advance|prepaid|upfront|bonifico\s+anticipato",
            r"paga\s+(?:il\s+)?\d+\s*%\s+(?:subito|ora|adesso)",
            r"(?:half|50\s*%)\s+(?:payment\s+)?(?:upfront|now|first)",
            r"solo\s+(?:contanti|cash)|cash\s+only|transfer\s+only",
            r"\bdeposit\b|caparra|\bacconto\b",
        ],
        True,
    ),
    (
        "private_channel",
        2,
        [
            r"\bdm\b|\bdirect\s+message\b",
            r"messaggio\s+privato|private\s+message|chat\s+privata|in\s+privato",
            r"scrivimi|contattami|contact\s+me|write\s+me|message\s+me|dm\s+me",
            r"gruppo\s+(?:privato|esclusivo|vip)|canale\s+esclusivo|private\s+group|vip\s+group",
            r"link\s+in\s+bio|ti\s+mando\s+il\s+link|i.ll\s+(?:message|send)\s+you\s+the\s+(?:order\s+)?link",
            r"whatsapp|telegram",
        ],
        True,
    ),
    (
        "hidden_origin",
        2,
        [
            r"spedizione\s+discreta|discreet(?:ly)?\s+(?:shipping|packag\w*|delivery|ships?)|ships?\s+discreetly",
            r"pacco\s+anonim\w*|anonymous\s+packag\w*|anonim\w*",
            r"dall['’]estero|from\s+abroad|overseas|ships?\s+worldwide|spediamo\s+ovunque|farmacia\s+estera",
            r"senza\s+dogana|no\s+customs|senza\s+controlli|no\s+questions\s+asked|nessuna\s+domanda|niente\s+domande",
            r"senza\s+che\s+nessuno|nessuno\s+(?:lo\s+)?sa|nobody\s+(?:will\s+)?know",
        ],
        True,
    ),
]

_DISCOUNT = re.compile(
    r"(?:sconto\s*(?:del|di)?\s*|-\s*|save\s+|(?:up\s+to\s+)?)(\d{2})\s*%(?:\s*(?:off|di\s+sconto))?"
)
_DISCOUNT_WORDS = re.compile(r"prezzo\s+stracciato|metà\s+prezzo|half\s+price|rock[- ]bottom")


@dataclass(frozen=True)
class Finding:
    rule: str
    weight: int
    snippet: str


def has_context(text: str) -> bool:
    return bool(MED_CONTEXT.search(text))


def analyze(text: str, force_context: bool | None = None) -> list[Finding]:
    """One Finding per triggered rule (first matching snippet)."""
    t = " ".join(text.lower().split())
    ctx = has_context(t) if force_context is None else force_context
    findings: list[Finding] = []
    for rule, weight, patterns, gated in RULES:
        if gated and not ctx:
            continue
        for p in patterns:
            m = re.search(p, t)
            if m:
                findings.append(Finding(rule, weight, m.group(0).strip()))
                break
    if ctx:
        hit = None
        for m in _DISCOUNT.finditer(t):
            if int(m.group(1)) >= 50:
                hit = m.group(0).strip()
                break
        if hit is None:
            m = _DISCOUNT_WORDS.search(t)
            hit = m.group(0).strip() if m else None
        if hit:
            findings.append(Finding("big_discount", 2, hit))
    return findings


def rule_score(findings: list[Finding]) -> float:
    """0..1 (weights saturate at 8 points)."""
    return min(1.0, sum(f.weight for f in findings) / 8)


def level(findings: list[Finding]) -> str:
    """Legacy helper: none / caution / high from rules only."""
    s = sum(f.weight for f in findings)
    if s == 0:
        return "none"
    return "caution" if s <= 2 else "high"
