"""Seller lookup against a registry file.

The bundled data/registry_sample.csv is SIMULATED (reserved .example domains).
In a real deployment, replace it with an export of the official lists published
by the Ministry of Health / AIFA; the lookup logic does not change.
"""
from __future__ import annotations

import csv
from pathlib import Path
from urllib.parse import urlparse

DATA = Path(__file__).parent / "data" / "registry_sample.csv"


def normalize(value: str) -> str:
    """'https://www.Example.org/path' -> 'example.org' ; plain names -> lower-case."""
    v = value.strip().lower()
    if not v:
        return ""
    probe = v if "://" in v else "//" + v
    host = urlparse(probe).netloc.split("@")[-1].split(":")[0]
    if "." not in host:  # not a domain: treat as a shop name
        return v
    return host.removeprefix("www.")


def load_registry(path: Path = DATA) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def lookup(query: str, registry: list[dict]) -> dict | None:
    q = normalize(query)
    if not q:
        return None
    for row in registry:
        if q == normalize(row["domain"]) or q == row["name"].strip().lower():
            return row
    return None
