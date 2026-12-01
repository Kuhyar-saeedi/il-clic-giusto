"""Red-flag detector for online medicine offers, ads and messages.

Rule-based and fully transparent: every signal has an id, a weight and a
plain-language explanation (see i18n.py). It never says an offer is "safe" and
never names, suggests or compares medicines or prices.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

# (rule id, weight, regex patterns matched on lower-cased text; Italian + English)
RULES: list[tuple[str, int, list[str]]] = [
    (
        "no_prescription",
        3,
        [
            r"senza\s+(?:la\s+)?(?:ricetta|prescrizione)",
            r"non\s+serve\s+(?:la\s+)?ricetta",
            r"ricetta\s+non\s+(?:necessaria|richiesta)",
            r"no\s+prescription",
            r"without\s+(?:a\s+)?prescription",
            r"prescription\s+(?:not\s+)?(?:needed|required)\W*no",
        ],
    ),
    (
        "miracle_claims",
        2,
        [
            r"miracol",
            r"100\s*%\s*(?:efficace|garantit\w*|sicur\w*|effective|guaranteed)",
            r"guarisc\w+\s+(?:in|subito|definitivamente)",
            r"garantit[oa]",
            r"\bmiracle\b",
            r"\bguaranteed\b",
            r"cure[sd]?\s+(?:in\s+\d+|overnight)",
        ],
    ),
    (
        "urgency",
        1,
        [
            r"solo\s+oggi",
            r"ultim[ei]\s+(?:pezzi|scorte|disponibilit\w*)",
            r"affrett\w*",
            r"offerta\s+(?:lampo|a\s+tempo|scade)",
            r"only\s+today",
            r"limited\s+(?:time|stock)",
            r"last\s+(?:pieces|chance)",
            r"act\s+now|hurry",
        ],
    ),
    (
        "risky_payment",
        3,
        [
            r"bitcoin|\bbtc\b|crypto|criptovalut\w*|\busdt\b",
            r"gift\s*card|carta\s+regalo",
            r"money\s+transfer|trasferimento\s+di\s+denaro",
            r"pagamento\s+anticipato|payment\s+in\s+advance|prepaid",
            r"solo\s+(?:contanti|cash)|cash\s+only",
        ],
    ),
    (
        "private_channel",
        2,
        [
            r"\bdm\b|\bdirect\s+message\b",
            r"messaggio\s+privato|private\s+message|chat\s+privata",
            r"scrivimi|contattami|contact\s+me|write\s+me",
            r"whatsapp|telegram",
        ],
    ),
    (
        "hidden_origin",
        2,
        [
            r"spedizione\s+discreta|discreet\s+shipping|discreet\s+packag\w*",
            r"dall['’]estero|from\s+abroad|ships?\s+worldwide",
            r"senza\s+dogana|no\s+customs",
            r"anonim\w*",
        ],
    ),
]

_DISCOUNT = re.compile(
    r"(?:sconto\s*(?:del|di)?\s*|-\s*|save\s+|(?:up\s+to\s+)?)(\d{2})\s*%(?:\s*(?:off|di\s+sconto))?"
)


@dataclass(frozen=True)
class Finding:
    rule: str
    weight: int
    snippet: str


def analyze(text: str) -> list[Finding]:
    """Return one Finding per triggered rule (first matching snippet)."""
    t = " ".join(text.lower().split())
    findings: list[Finding] = []
    for rule, weight, patterns in RULES:
        for p in patterns:
            m = re.search(p, t)
            if m:
                findings.append(Finding(rule, weight, m.group(0).strip()))
                break
    # Unusually large discount (generic signal, no price comparison)
    for m in _DISCOUNT.finditer(t):
        if int(m.group(1)) >= 50:
            findings.append(Finding("big_discount", 2, m.group(0).strip()))
            break
    return findings


def level(findings: list[Finding]) -> str:
    """none / caution / high."""
    score = sum(f.weight for f in findings)
    if score == 0:
        return "none"
    return "caution" if score <= 2 else "high"
