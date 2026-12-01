"""Google Maps links (no API key, no tracking): plain URLs that open the map or a route.

We never see the user's position. If the user types a city (optional, kept only in the session) it is
added to the search so the map opens in the right area; otherwise Google Maps uses the phone's own location.
"""
from __future__ import annotations

from urllib.parse import urlencode

BASE = "https://www.google.com/maps"


def search_url(query: str, city: str = "") -> str:
    q = " ".join(p for p in (query.strip(), city.strip()) if p)
    return f"{BASE}/search/?" + urlencode({"api": 1, "query": q})


def dir_url(destination: str, origin: str = "") -> str:
    """Route to a destination; without an origin Google Maps starts from 'your location'."""
    params = {"api": 1, "destination": destination.strip(), "travelmode": "transit"}
    if origin.strip():
        params["origin"] = origin.strip()
    return f"{BASE}/dir/?" + urlencode(params)


def site_query(site: dict) -> str:
    """Search text for a study site: facility + city (+ Italy to avoid homonyms)."""
    parts = [site.get("facility", "").strip(), site.get("city", "").strip(), "Italia"]
    return ", ".join(p for p in parts if p)
