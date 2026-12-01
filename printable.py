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
