"""Generic, offline web-address heuristics.

These are soft indicators about the *shape* of an address (they prove nothing about
a real site). The only reliable check is the official list of authorised sellers.
"""
from __future__ import annotations

import re
from urllib.parse import urlparse

from redflags import Finding

TLDS = (
    "it|com|net|org|eu|info|shop|store|online|top|xyz|click|site|club|biz|co|io|ru|cn|me|us|uk|de|fr|es|"
    "app|page|link|live|life|health|pharmacy|farm|care|vip|icu|cc|tv|ws|example|test|invalid"
)
URL_RE = re.compile(
    rf"(?<![\w@.-])((?:https?://)?(?:[a-z0-9](?:[a-z0-9-]*[a-z0-9])?\.)+(?:{TLDS})(?:/[^\s]*)?)(?![\w-])",
    re.I,
)
RISKY_TLDS = {"top", "xyz", "click", "icu", "vip", "cc", "ws", "link"}
KEYWORDS = re.compile(
    r"sconti|discount|cheap|offert|\bsale\b|senzaricetta|noprescription|noricetta|miracle|miracol|"
    r"pillol|pills|originali|generic|lowcost|low-cost|economic|fast|rapid|24h|24-7|direct",
    re.I,
)
IPV4 = re.compile(r"^\d{1,3}(?:\.\d{1,3}){3}$")


def extract_urls(text: str) -> list[str]:
    """Raw URL-like strings found in free text."""
    return [m.group(1).rstrip(".,;:!?)") for m in URL_RE.finditer(text)]


def host_of(raw: str) -> str:
    probe = raw if "://" in raw else "//" + raw
    host = urlparse(probe).netloc.split("@")[-1].split(":")[0].lower()
    return host.removeprefix("www.")


def analyze_url(raw: str) -> list[Finding]:
    host = host_of(raw)
    if not host:
        return []
    out: list[Finding] = []
    labels = host.split(".")
    sld = ".".join(labels[:-1]) if len(labels) > 1 else host
    tld = labels[-1]
    if IPV4.match(host):
        out.append(Finding("url_ip", 3, host))
    if "xn--" in host:
        out.append(Finding("url_punycode", 2, host))
    if sld.count("-") >= 3:
        out.append(Finding("url_hyphens", 1, host))
    if sum(c.isdigit() for c in sld) >= 3:
        out.append(Finding("url_digits", 1, host))
    if KEYWORDS.search(sld):
        out.append(Finding("url_keywords", 2, host))
    if tld in RISKY_TLDS:
        out.append(Finding("url_tld", 1, "." + tld))
    if raw.lower().startswith("http://"):
        out.append(Finding("url_nohttps", 1, "http://"))
    if len(host) > 35:
        out.append(Finding("url_long", 1, host))
    return out


def url_score(findings: list[Finding]) -> float:
    return min(1.0, sum(f.weight for f in findings) / 6)
