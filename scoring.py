"""Combine the three independent checks into one explainable risk score (0-100).

1. rules   - transparent signals (redflags.py), generic ones only in a medicine context
2. address - generic shape heuristics for web addresses (urlcheck.py)
3. model   - text classifier trained on synthetic data (model.py)

A listing in the (sample) registry is shown as a positive note and lowers the score,
but is never presented as a guarantee: the user is always sent to the official list.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import redflags
import urlcheck
from registry import lookup

LOW, HIGH = 25, 55


@dataclass
class Assessment:
    findings: list = field(default_factory=list)      # rule + url findings
    ml_prob: float = 0.0
    top_words: list = field(default_factory=list)
    hosts: list = field(default_factory=list)
    registry_hits: list = field(default_factory=list)  # registry rows
    medical_context: bool = False
    rule_part: float = 0.0
    url_part: float = 0.0
    risk: int = 0
    level: str = "low"                                 # low | caution | high


def assess(text: str, registry: list[dict], model=None) -> Assessment:
    a = Assessment()
    text = text or ""
    raw_urls = urlcheck.extract_urls(text)
    a.hosts = list(dict.fromkeys(urlcheck.host_of(u) for u in raw_urls))
    a.medical_context = redflags.has_context(text) or any(redflags.has_context(h) for h in a.hosts)

    rule_findings = redflags.analyze(text, force_context=a.medical_context)
    url_findings = []
    for u in raw_urls:
        url_findings += urlcheck.analyze_url(u)
    # a host that sits in the registry is not scored by address heuristics
    for u in raw_urls:
        row = lookup(u, registry)
        if row and row not in a.registry_hits:
            a.registry_hits.append(row)
    if a.registry_hits:
        url_findings = [f for f in url_findings if f.snippet not in {urlcheck.host_of(u) for u in raw_urls
                                                                   if lookup(u, registry)}]
    a.findings = rule_findings + url_findings
    a.rule_part = redflags.rule_score(rule_findings)
    a.url_part = urlcheck.url_score(url_findings)

    if model is not None and text.strip():
        a.ml_prob = float(model.predict_proba([text])[0])
        a.top_words = model.explain(text) if a.ml_prob >= 0.3 else []

    safe = (1 - a.rule_part) * (1 - 0.7 * a.url_part) * (1 - 0.8 * a.ml_prob)
    risk = 1 - safe
    if a.registry_hits and not rule_findings:
        risk *= 0.4
    a.risk = int(round(100 * min(1.0, risk)))
    a.level = "low" if a.risk < LOW else ("caution" if a.risk < HIGH else "high")
    return a
