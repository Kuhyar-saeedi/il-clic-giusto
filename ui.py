"""Visual helpers: CSS, SVG gauge, cards, read-aloud button. No data leaves the browser."""
from __future__ import annotations

import html
import json
import math

import streamlit as st
import streamlit.components.v1 as components

LEVEL_COLOR = {"low": "#15803D", "caution": "#B45309", "high": "#B91C1C"}
LEVEL_BG = {"low": "#ECFDF3", "caution": "#FFF7E6", "high": "#FEF0F0"}
LEVEL_ICON = {"low": "✅", "caution": "⚠️", "high": "⛔"}


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def css(size_pct: int, contrast: bool) -> str:
    base = f"""
    html {{ font-size: {size_pct}%; }}
    .block-container {{ padding-top: 1.2rem; max-width: 1100px; }}
    .hero {{ background: linear-gradient(135deg,#0F766E 0%,#0E7490 55%,#1D4ED8 100%); color:#fff;
             border-radius: 24px; padding: 1.6rem 1.8rem; margin-bottom: .8rem; }}
    .hero .brand {{ font-weight: 700; letter-spacing:.02em; opacity:.95; font-size:1rem; }}
    .hero h1 {{ color:#fff; font-size: 2.2rem; line-height:1.15; margin:.25rem 0 .5rem 0; padding:0; }}
    .hero p {{ color:#F0FDFA; font-size:1.05rem; margin:0 0 .8rem 0; max-width: 46rem; }}
    .chip {{ display:inline-block; background:rgba(255,255,255,.18); border:1px solid rgba(255,255,255,.4);
             border-radius:999px; padding:.2rem .75rem; margin:0 .4rem .3rem 0; font-size:.9rem; }}
    .card {{ background:#fff; border:1px solid #D7E3E1; border-radius:18px; padding:1rem 1.2rem; margin:.5rem 0;
             box-shadow: 0 1px 3px rgba(15,118,110,.08); color:#0F172A; }}
    .card h4 {{ margin:.1rem 0 .4rem 0; font-size:1.05rem; color:#0F172A; }}
    .verdict {{ border-radius:20px; padding:1rem 1.3rem; border:3px solid; margin:.3rem 0 .6rem 0; }}
    .verdict .vt {{ font-size:1.5rem; font-weight:800; margin:0; }}
    .verdict .vb {{ font-size:1.05rem; margin:.25rem 0 0 0; color:#0F172A; }}
    .sig {{ display:flex; gap:.7rem; align-items:flex-start; padding:.55rem .1rem; border-bottom:1px dashed #D7E3E1; }}
    .sig:last-child {{ border-bottom:none; }}
    .sig .ic {{ font-size:1.4rem; line-height:1.2; }}
    .sig .tt {{ font-weight:700; color:#0F172A; }}
    .sig .sn {{ font-family: ui-monospace, Menlo, Consolas, monospace; background:#F1F5F9; color:#0F172A;
               padding:0 .35rem; border-radius:6px; font-size:.85rem; }}
    .pill {{ display:inline-block; border-radius:999px; padding:.15rem .7rem; margin:.15rem .25rem .15rem 0;
             background:#E6F4F1; color:#0B4F49; border:1px solid #B7DAD4; font-size:.9rem; }}
    .scene {{ background:#F8FAFC; border:2px solid #CBD5E1; border-radius:18px; padding:1rem 1.2rem; font-size:1.1rem; color:#0F172A; }}
    .footer {{ color:#475569; font-size:.85rem; margin-top:1.5rem; border-top:1px solid #D7E3E1; padding-top:.8rem; }}
    .stButton>button {{ border-radius:14px; font-weight:600; min-height:2.8rem; }}
    .stTabs [data-baseweb="tab"] {{ font-size:1.05rem; font-weight:600; }}
    @media (max-width: 640px) {{ .hero h1 {{ font-size:1.7rem; }} .hero {{ padding:1.1rem; }} }}
    """
    if contrast:
        base += """
        .stApp, .stApp p, .stApp li, .stApp label, .stApp span { color:#000 !important; }
        .stApp { background:#FFFFFF !important; }
        .card, .scene, .verdict { border-width:3px !important; border-color:#000 !important; background:#fff !important; }
        .hero { background:#000 !important; border:3px solid #000; }
        .hero, .hero p, .hero h1, .hero .brand, .hero .chip { color:#fff !important; }
        .chip { background:#000 !important; border-color:#fff !important; }
        .pill { background:#fff !important; color:#000 !important; border:2px solid #000 !important; }
        .stButton>button { border:3px solid #000 !important; background:#FFE600 !important; color:#000 !important; }
        a { color:#0000EE !important; text-decoration:underline !important; }
        """
    return f"<style>{base}</style>"


def hero(title: str, brand: str, headline: str, text: str, chips: list[str]) -> str:
    chips_html = "".join(f'<span class="chip">{esc(c)}</span>' for c in chips)
    return (f'<div class="hero"><div class="brand">🛡️ {esc(brand)} · {esc(title)}</div>'
            f'<h1>{esc(headline)}</h1><p>{esc(text)}</p>{chips_html}</div>')


def _pt(cx, cy, r, pct):
    a = math.pi * (1 - pct / 100)
    return cx + r * math.cos(a), cy - r * math.sin(a)


def _arc(cx, cy, r, p0, p1):
    x0, y0 = _pt(cx, cy, r, p0)
    x1, y1 = _pt(cx, cy, r, p1)
    return f"M {x0:.1f} {y0:.1f} A {r} {r} 0 0 1 {x1:.1f} {y1:.1f}"


def gauge_svg(risk: int, level: str, label: str, level_name: str, contrast: bool = False) -> str:
    cx, cy, r = 160, 150, 118
    seg = [(0, 25, "#15803D"), (25, 55, "#B45309"), (55, 100, "#B91C1C")]
    arcs = "".join(f'<path d="{_arc(cx, cy, r, a, b)}" stroke="{c}" stroke-width="22" fill="none"/>' for a, b, c in seg)
    nx, ny = _pt(cx, cy, r - 30, risk)
    col = LEVEL_COLOR[level]
    ink = "#000" if contrast else "#0F172A"
    return (f'<svg viewBox="0 0 320 214" role="img" aria-label="{esc(label)}: {risk} / 100 – {esc(level_name)}" '
            f'xmlns="http://www.w3.org/2000/svg" style="width:100%;max-width:340px;display:block;margin:auto">'
            f'{arcs}'
            f'<line x1="{cx}" y1="{cy}" x2="{nx:.1f}" y2="{ny:.1f}" stroke="{ink}" stroke-width="5" stroke-linecap="round"/>'
            f'<circle cx="{cx}" cy="{cy}" r="9" fill="{ink}"/>'
            f'<text x="{cx}" y="{cy+34}" text-anchor="middle" font-size="34" font-weight="800" fill="{col}">{risk}'
            f'<tspan font-size="16" fill="{ink}"> /100</tspan></text>'
            f'<text x="{cx}" y="{cy+54}" text-anchor="middle" font-size="15" font-weight="700" fill="{ink}">{esc(level_name)}</text>'
            f'<text x="42" y="170" text-anchor="middle" font-size="11" fill="{ink}">0</text>'
            f'<text x="278" y="170" text-anchor="middle" font-size="11" fill="{ink}">100</text>'
            f'</svg>')


def verdict_card(level: str, title: str, body: str) -> str:
    c = LEVEL_COLOR[level]
    return (f'<div class="verdict" style="border-color:{c};background:{LEVEL_BG[level]}" role="status">'
            f'<p class="vt" style="color:{c}">{LEVEL_ICON[level]} {esc(title)}</p><p class="vb">{esc(body)}</p></div>')


def signal_row(icon: str, title: str, expl: str, snippet: str | None) -> str:
    sn = f' <span class="sn">{esc(snippet)}</span>' if snippet else ""
    return (f'<div class="sig"><div class="ic">{icon}</div><div><div class="tt">{esc(title)}{sn}</div>'
            f'<div>{esc(expl)}</div></div></div>')


def read_aloud(text: str, lang: str, label_start: str, label_stop: str, key: str = "ra") -> None:
    """Browser speech synthesis (works offline on most devices). Nothing is sent anywhere."""
    voice = "it-IT" if lang == "it" else "en-GB"
    payload = json.dumps(text)
    components.html(
        f"""
<div style="font-family:system-ui,sans-serif">
<button id="go-{key}" style="font-size:16px;padding:10px 16px;border-radius:12px;border:2px solid #0F766E;background:#fff;color:#0F766E;font-weight:700;cursor:pointer">{esc(label_start)}</button>
<button id="stop-{key}" style="font-size:16px;padding:10px 16px;border-radius:12px;border:2px solid #64748B;background:#fff;color:#334155;font-weight:700;cursor:pointer;margin-left:8px">{esc(label_stop)}</button>
</div>
<script>
const txt = {payload};
document.getElementById("go-{key}").onclick = () => {{
  if (!("speechSynthesis" in window)) {{ alert("Speech synthesis not supported"); return; }}
  window.speechSynthesis.cancel();
  const u = new SpeechSynthesisUtterance(txt); u.lang = "{voice}"; u.rate = 0.92;
  window.speechSynthesis.speak(u);
}};
document.getElementById("stop-{key}").onclick = () => window.speechSynthesis.cancel();
</script>""",
        height=62,
    )


def bullet_card(title: str, items: list[str]) -> str:
    li = "".join(f"<li>{esc(i)}</li>" for i in items)
    return f'<div class="card"><h4>{esc(title)}</h4><ul style="margin:.2rem 0 0 1.1rem;padding:0">{li}</ul></div>'
