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
    .block-container {{ padding: 5.6rem 1rem 10rem 1rem; max-width: 450px !important; margin-left:auto; margin-right:auto; }}
    [data-testid="stToolbar"], [data-testid="stHeader"], [data-testid="stDecoration"], [data-testid="stStatusWidget"],
    [data-testid="manage-app-button"], [class*="viewerBadge"], [class*="StyledViewerBadge"], #MainMenu, footer {{ display:none !important; }}
    .stTabs [role="tablist"] {{ position:fixed; top:0; left:50%; transform:translateX(-50%); width:min(100%,450px); box-sizing:border-box; z-index:1000; background:#fff; padding:.35rem .6rem 0 4.4rem;
                              box-shadow:0 2px 12px rgba(15,118,110,.18); }}
    .hero {{ background: linear-gradient(135deg,#0F766E 0%,#0E7490 55%,#1D4ED8 100%); color:#fff;
             border-radius: 24px; padding: 1.6rem 1.8rem; margin-bottom: .8rem; }}
    .hero .brand {{ font-weight: 700; letter-spacing:.02em; opacity:.95; font-size:1rem; }}
    .hero h1 {{ color:#fff; font-size: 2.2rem; line-height:1.15; margin:.25rem 0 .5rem 0; padding:0; }}
    .hero p {{ color:#F0FDFA; font-size:1.05rem; margin:0 0 .8rem 0; max-width: 46rem; }}
    .compact {{ color:#0F766E; font-size:1.05rem; padding:.2rem 0 .4rem 0; }}
    .st-key-menu {{ position:fixed; top:.9rem; left:max(.7rem, calc(50% - 225px + .7rem)); z-index:1000002; width:auto; }}
    .st-key-menu button {{ border-radius:999px; font-size:1.4rem; min-height:2.6rem; padding:0 .9rem; background:#fff; border:1px solid #D1D5DB; }}
    .st-key-stepnav {{ position:fixed; bottom:3.8rem; left:50%; transform:translateX(-50%); z-index:1000; width:min(94vw,430px);
                      background:#fff; border:1px solid #D1D5DB; border-radius:22px; padding:.5rem; gap:.5rem; flex-wrap:nowrap;
                      box-shadow:0 8px 28px rgba(15,118,110,.28); }}
    .st-key-stepnav > div {{ flex:1; }}
    .st-key-stepnav button {{ width:100%; min-height:3.4rem; font-size:1.1rem; border-radius:16px; }}
    .st-key-bottomnav {{ position:fixed; bottom:3.8rem; left:50%; transform:translateX(-50%); z-index:1000; width:auto; max-width:96vw;
                        background:#fff !important; isolation:isolate; border:1px solid #D1D5DB; border-radius:999px; padding:.4rem .5rem;
                        box-shadow:0 8px 28px rgba(15,118,110,.28); flex-wrap:nowrap; gap:.3rem; }}
    .st-key-bottomnav button {{ border-radius:999px; min-height:3.2rem; font-size:1.5rem; padding:0 .9rem; border:none; background:transparent; }}
    .st-key-bottomnav button[kind="primary"] {{ background:#0F766E; color:#fff; font-size:1rem; font-weight:700; }}
    [class*="st-key-grp_"], [class*="st-key-grp_"] [data-testid="stElementContainer"], [class*="st-key-grp_"] [data-testid="stButtonGroup"], [class*="st-key-grp_"] [data-testid="stButtonGroup"] > div {{ width:100% !important; max-width:100% !important; gap:.6rem; }}
    .st-key-grp_aud button {{ min-height:4.6rem; font-size:1.2rem; width:calc(50% - .3rem) !important; max-width:none !important; justify-content:center; }}
    .st-key-grp_stage button {{ min-height:4.6rem; font-size:1.2rem; }}
    .st-key-grp_burden button {{ min-height:3.9rem; font-size:1.15rem; }}
    .st-key-grp_stage button, .st-key-grp_burden button {{ width:100% !important; max-width:none !important; justify-content:center; }}
    [data-testid="stButtonGroup"] button {{ font-size:1.1rem; padding:.9rem 1.3rem; border-radius:14px; border:2px solid #D1D5DB !important; background:#fff; }}
    [data-testid="stButtonGroup"] button[aria-pressed="true"], [data-testid="stButtonGroup"] button[aria-checked="true"] {{ background:#0F766E !important; color:#fff !important; border-color:#0F766E !important; font-weight:700; }}
    [data-testid="stButtonGroup"] button[aria-pressed="true"] *, [data-testid="stButtonGroup"] button[aria-checked="true"] * {{ color:#fff !important; }}
    .stepper {{ display:flex; align-items:center; gap:.4rem; margin:.2rem 0 1rem 0; }}
    .stepper .bar {{ flex:1; height:4px; background:#CBD5E1; border-radius:3px; }}
    .stp {{ display:flex; align-items:center; gap:.45rem; }}
    .stp .dot {{ width:2.8rem; height:2.8rem; font-size:1.4rem; border-radius:50%; display:inline-flex; align-items:center; justify-content:center;
                font-weight:700; background:#E2E8F0; color:#334155; }}
    .stp .lab {{ font-weight:600; color:#475569; }}
    .stp.now .dot {{ background:#0F766E; box-shadow:0 0 0 4px #B7DAD4; }}
    .stp.now .lab {{ color:#0F172A; }}
    .stp.done .dot {{ background:#B7DAD4; }}
    [data-testid="stHorizontalBlock"]:not([class*="st-key-"]) {{ flex-wrap:wrap !important; }}
    [data-testid="stHorizontalBlock"]:not([class*="st-key-"]) > [data-testid="stColumn"] {{ min-width:calc(100% - 1rem) !important; flex:1 1 calc(100% - 1rem) !important; }}
    @media all {{ .stp .lab {{ display:none; }} .stp.now .lab {{ display:inline; }} }}
    .stats {{ display:grid; grid-template-columns:repeat(4,1fr); gap:.8rem; margin:.4rem 0 .8rem 0; }}
    .stat {{ background:linear-gradient(135deg,#F3F4F6,#fff); border:1px solid #D1D5DB; border-radius:18px; padding:.7rem 1rem; text-align:center; }}
    .stat b {{ display:block; font-size:2.1rem; line-height:1.1; color:#0F766E; }}
    .stat span {{ font-size:.92rem; color:#334155; }}
    .help {{ background:#FFFBEB; border:2px solid #F59E0B; border-radius:18px; padding:.8rem 1.2rem; margin:.6rem 0; color:#0F172A; }}
    @media all {{ .stats {{ grid-template-columns:repeat(2,1fr); }} }}
    .chip {{ display:inline-block; background:rgba(255,255,255,.18); border:1px solid rgba(255,255,255,.4);
             border-radius:999px; padding:.2rem .75rem; margin:0 .4rem .3rem 0; font-size:.9rem; }}
    .card {{ background:#fff; border:1px solid #E5E7EB; border-radius:18px; padding:1rem 1.2rem; margin:.5rem 0;
             box-shadow: 0 1px 3px rgba(15,118,110,.08); color:#0F172A; }}
    .card h4 {{ margin:.1rem 0 .4rem 0; font-size:1.05rem; color:#0F172A; }}
    .verdict {{ border-radius:20px; padding:1rem 1.3rem; border:3px solid; margin:.3rem 0 .6rem 0; }}
    .verdict .vt {{ font-size:1.5rem; font-weight:800; margin:0; }}
    .verdict .vb {{ font-size:1.05rem; margin:.25rem 0 0 0; color:#0F172A; }}
    .sig {{ display:flex; gap:.7rem; align-items:flex-start; padding:.55rem .1rem; border-bottom:1px dashed #E5E7EB; }}
    .sig:last-child {{ border-bottom:none; }}
    .sig .ic {{ font-size:1.4rem; line-height:1.2; }}
    .sig .tt {{ font-weight:700; color:#0F172A; }}
    .sig .sn {{ font-family: ui-monospace, Menlo, Consolas, monospace; background:#F1F5F9; color:#0F172A;
               padding:0 .35rem; border-radius:6px; font-size:.85rem; }}
    .pill {{ display:inline-block; border-radius:999px; padding:.15rem .7rem; margin:.15rem .25rem .15rem 0;
             background:#E5E7EB; color:#0B4F49; border:1px solid #D1D5DB; font-size:.9rem; }}
    a.pill {{ text-decoration:none; color:#0B4F49 !important; }}
    a.pill:hover {{ background:#D1D5DB; border-color:#0F766E; }}
    .scene {{ background:#F8FAFC; border:2px solid #CBD5E1; border-radius:18px; padding:1rem 1.2rem; font-size:1.1rem; color:#0F172A; }}
    .footer {{ color:#475569; font-size:.85rem; margin-top:1.5rem; border-top:1px solid #D7E3E1; padding-top:.8rem; }}
    .stButton>button {{ border-radius:14px; font-weight:600; min-height:2.8rem; }}
    .stTabs [role="tablist"] {{ gap:0; }}
    .stTabs [data-testid="stTab"] {{ flex:1; height:auto; padding:.45rem .1rem .55rem .1rem; }}
    .stTabs [data-testid="stTab"] p {{ white-space:pre-line; text-align:center; font-size:.9rem; font-weight:600; line-height:1.25; }}
    .stTabs [data-testid="stTab"] p::first-line {{ font-size:1.7rem; line-height:1.4; }}
    @media all {{ .stTabs [role="tablist"] {{ padding-left:3.6rem; }} .stTabs [data-testid="stTab"] p {{ font-size:.78rem; }} .hero h1 {{ font-size:1.7rem; }} .hero {{ padding:1.1rem; }} }}
    """
    if contrast:
        base += """
        .stApp, .stApp p, .stApp li, .stApp label, .stApp span { color:#000 !important; }
        .stApp { background:#FFFFFF !important; }
        .st-key-bottomnav { border:3px solid #000 !important; background:#fff !important; }
        .st-key-bottomnav button[kind="primary"] { background:#000 !important; color:#fff !important; }
        [data-testid="stButtonGroup"] button[aria-pressed="true"], [data-testid="stButtonGroup"] button[aria-pressed="true"] *, [data-testid="stButtonGroup"] button[aria-checked="true"], [data-testid="stButtonGroup"] button[aria-checked="true"] * { background:#000 !important; color:#fff !important; }
        .st-key-menu button { border:3px solid #000 !important; color:#000 !important; }
        .compact { color:#000 !important; }
        .card, .scene, .verdict { border-width:3px !important; border-color:#000 !important; background:#fff !important; }
        .hero { background:#000 !important; border:3px solid #000; }
        .hero, .hero p, .hero h1, .hero .brand, .hero .chip { color:#fff !important; }
        .chip { background:#000 !important; border-color:#fff !important; }
        .pill, a.pill { background:#fff !important; color:#000 !important; border:2px solid #000 !important; }
        .stp .dot { background:#fff !important; color:#000 !important; border:3px solid #000; }
        .stp.now .dot, .stp.done .dot { background:#000 !important; color:#fff !important; }
        .stat, .help { background:#fff !important; border:3px solid #000 !important; }
        .stat b, .stat span { color:#000 !important; }
        .stButton>button { border:3px solid #000 !important; background:#FFE600 !important; color:#000 !important; }
        a { color:#0000EE !important; text-decoration:underline !important; }
        """
    return f"<style>{base}</style>"


def compact(brand: str, title: str) -> str:
    return f'<div class="compact">🧭 <b>{esc(brand)}</b> · {esc(title)}</div>'


def stepper(labels: list[str], cur: int, icons: list[str] | None = None) -> str:
    out = []
    for i, lab in enumerate(labels):
        cls = "done" if i < cur else ("now" if i == cur else "")
        sym = icons[i] if icons else i + 1
        out.append(f'<div class="stp {cls}"><span class="dot">{sym}</span><span class="lab">{esc(lab)}</span></div>')
    return '<div class="stepper">' + '<div class="bar"></div>'.join(out) + '</div>'


def stats(items: list[tuple[str, str]]) -> str:
    return '<div class="stats">' + "".join(f'<div class="stat"><b>{esc(n)}</b><span>{esc(l)}</span></div>' for n, l in items) + "</div>"


def hero(title: str, brand: str, headline: str, text: str, chips: list[str]) -> str:
    chips_html = "".join(f'<span class="chip">{esc(c)}</span>' for c in chips)
    return (f'<div class="hero"><div class="brand">🧭 {esc(brand)} · {esc(title)}</div>'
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


def journey_map(stations: list[dict], marks: dict[int, list[str]], lang: str, contrast: bool = False) -> str:
    """Minimal horizontal route: 5 stations; emoji badges mark where the chosen burdens usually weigh."""
    ink = "#000" if contrast else "#0F172A"
    teal = "#0F766E"
    n = len(stations)
    xs = [90 + i * (720 / (n - 1)) for i in range(n)]
    parts = [f'<svg viewBox="0 0 900 230" role="img" aria-label="{esc(stations[0]["name"][lang])} → {esc(stations[-1]["name"][lang])}" '
             f'xmlns="http://www.w3.org/2000/svg" style="width:100%;max-width:1200px;display:block;margin:auto">',
             f'<line x1="{xs[0]}" y1="110" x2="{xs[-1]}" y2="110" stroke="{teal}" stroke-width="6" stroke-linecap="round" stroke-dasharray="2 12"/>']
    for i, (x, st_) in enumerate(zip(xs, stations)):
        hit = bool(marks.get(i))
        fill = "#FEF3C7" if hit else "#FFFFFF"
        stroke = "#B45309" if hit else teal
        parts.append(f'<circle cx="{x:.0f}" cy="110" r="34" fill="{fill}" stroke="{stroke}" stroke-width="{5 if hit else 3}"/>')
        parts.append(f'<text x="{x:.0f}" y="121" text-anchor="middle" font-size="30">{st_["icon"]}</text>')
        parts.append(f'<text x="{x:.0f}" y="172" text-anchor="middle" font-size="16" font-weight="700" fill="{ink}">{esc(st_["name"][lang])}</text>')
        parts.append(f'<text x="{x:.0f}" y="193" text-anchor="middle" font-size="13" fill="{ink}">{esc(st_["sub"][lang])}</text>')
        for j, em in enumerate(marks.get(i, [])[:3]):
            bx = x + (j - (len(marks[i][:3]) - 1) / 2) * 42
            parts.append(f'<circle cx="{bx:.0f}" cy="40" r="19" fill="#B45309"/>')
            parts.append(f'<text x="{bx:.0f}" y="48" text-anchor="middle" font-size="20">{em}</text>')
            parts.append(f'<line x1="{bx:.0f}" y1="59" x2="{x:.0f}" y2="76" stroke="#B45309" stroke-width="2"/>')
    parts.append("</svg>")
    return "".join(parts)
