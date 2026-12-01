"""One-page printable sheet (HTML, opens in any browser, print or 'save as PDF')."""
from __future__ import annotations

import html

import content
from i18n import AIFA_URL, MINISTRY_URL, POLIZIA_URL, tr, trl


def sheet_html(lang: str) -> str:
    e = html.escape
    checks = "".join(
        f"<li><b>{c['icon']} {e(c[lang][0])}</b> – {e(c[lang][1])}</li>" for c in content.SITE_CHECKS
    )
    qs = "".join(f"<li>{e(q)}</li>" for q in trl(lang, "print_questions"))
    nev = "".join(f"<li>{e(q)}</li>" for q in trl(lang, "print_never"))
    paid = "".join(f"<li>{e(q)}</li>" for q in trl(lang, "paid_steps"))
    return f"""<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8"><title>{e(tr(lang, 'print_title'))}</title>
<style>
 @page {{ size: A4; margin: 14mm; }}
 body {{ font-family: Arial, Helvetica, sans-serif; color:#0F172A; font-size: 15px; line-height:1.4; }}
 h1 {{ color:#0F766E; margin:0 0 2px 0; font-size:26px; }}
 .sub {{ color:#475569; margin:0 0 12px 0; }}
 h2 {{ font-size:17px; margin:14px 0 4px 0; border-bottom:2px solid #0F766E; padding-bottom:2px; }}
 ul, ol {{ margin:4px 0 0 20px; padding:0; }} li {{ margin:3px 0; }}
 .never {{ border:3px solid #B91C1C; border-radius:10px; padding:6px 12px; background:#FEF0F0; }}
 .never h2 {{ color:#B91C1C; border-color:#B91C1C; margin-top:4px; }}
 .foot {{ margin-top:14px; font-size:13px; color:#475569; border-top:1px solid #CBD5E1; padding-top:6px; }}
 a {{ color:#1D4ED8; }}
</style></head><body>
<h1>🛡️ {e(tr(lang, 'print_title'))}</h1>
<p class="sub">{e(tr(lang, 'print_sub'))}</p>
<h2>{e(tr(lang, 'site_h'))}</h2><ul>{checks}</ul>
<h2>{e(tr(lang, 'print_questions_h'))}</h2><ol>{qs}</ol>
<div class="never"><h2>{e(tr(lang, 'print_never_h'))}</h2><ul>{nev}</ul></div>
<h2>{e(tr(lang, 'paid_h'))}</h2><ol>{paid}</ol>
<p class="foot">{e(tr(lang, 'print_foot'))}<br>
<a href="{MINISTRY_URL}">{e(tr(lang, 'site_official'))}</a> · <a href="{AIFA_URL}">{e(tr(lang, 'site_aifa'))}</a> · <a href="{POLIZIA_URL}">commissariatodips.it</a><br>
{e(tr(lang, 'foot_disc'))}</p>
</body></html>"""


def plan_html(lang: str, stage_name: str, burdens: list[dict], questions: list[str], bring: list[str], tips: list[str]) -> str:
    """One-page personal plan. Contains only what the person picked; nothing is stored."""
    e = html.escape
    cards = ""
    for b in burdens:
        steps = "".join(f"<li>{e(s)}</li>" for s in b["steps"])
        cards += f"<div class='b'><h3>{b['icon']} {e(b['name'])}</h3><ul>{steps}</ul><p class='ask'>→ {e(b['ask'])}</p></div>"
    qs = "".join(f"<li>{e(q)}</li>" for q in questions)
    br = "".join(f"<li>☐ {e(x)}</li>" for x in bring)
    tp = "".join(f"<li>{e(x)}</li>" for x in tips)
    weigh = ", ".join(f"{b['icon']} {b['name']}" for b in burdens)
    return f"""<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8"><title>{e(tr(lang, 'jp_title'))}</title>
<style>
 @page {{ size: A4; margin: 14mm; }}
 body {{ font-family: Arial, Helvetica, sans-serif; color:#0F172A; font-size:14px; line-height:1.4; }}
 h1 {{ color:#0F766E; margin:0; font-size:25px; }} .sub {{ color:#475569; margin:0 0 8px 0; }}
 h2 {{ font-size:16px; margin:12px 0 3px 0; border-bottom:2px solid #0F766E; padding-bottom:2px; }}
 h3 {{ margin:0 0 2px 0; font-size:14px; }} ul {{ margin:2px 0 2px 18px; padding:0; }} li {{ margin:2px 0; }}
 .b {{ border:1px solid #CBD5E1; border-radius:8px; padding:6px 10px; margin:6px 0; break-inside:avoid; }}
 .ask {{ color:#0F766E; font-weight:700; margin:2px 0 0 0; }}
 .notes {{ border:1px dashed #94A3B8; height:70px; border-radius:8px; margin-top:4px; }}
 .foot {{ margin-top:10px; font-size:12px; color:#475569; border-top:1px solid #CBD5E1; padding-top:5px; }}
</style></head><body>
<h1>🧭 {e(tr(lang, 'jp_title'))}</h1><p class="sub">{e(tr(lang, 'jp_sub'))}</p>
<p><b>{e(tr(lang, 'jp_stage'))}:</b> {e(stage_name)}<br><b>{e(tr(lang, 'jp_weigh'))}:</b> {e(weigh)}</p>
{cards}
<h2>{e(tr(lang, 'jp_q'))}</h2><ul>{qs}</ul>
<h2>{e(tr(lang, 'jp_bring'))}</h2><ul style="list-style:none;margin-left:0">{br}</ul>
<h2>{e(tr(lang, 'j_tips_h'))}</h2><ul>{tp}</ul>
<h2>{e(tr(lang, 'jp_notes'))}</h2><div class="notes"></div>
<p class="foot">{e(tr(lang, 'jp_foot'))}</p>
</body></html>"""
