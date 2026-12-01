"""Ultimo Miglio / Last Mile – Team 14, Beautiful Hack 2026 (Challenge 01).

Run:  streamlit run app.py
Educational prototype. No personal data is asked or stored. Official sources only.
"""
from __future__ import annotations

from urllib.parse import quote

import streamlit as st

import journey_content as jc
import maps
import printable
import search
import trials
import understand
import ui
from i18n import AIFA_URL, MINISTRY_URL, tr, trl

SIZES = [100, 115, 130]

st.set_page_config(page_title="Ultimo Miglio · Last Mile", page_icon="🧭", layout="wide")

# ---------------------------------------------------------------- state & callbacks
ss = st.session_state
ss.setdefault("lang_choice", "it")
ss.setdefault("size_choice", 0)
ss.setdefault("contrast", False)
ss.setdefault("read_on", False)
ss.setdefault("aud", "adult")
ss.setdefault("j_stage", "start")
ss.setdefault("j_burdens", ["docs", "travel", "cost"])
ss.setdefault("kids", False)
ss.setdefault("t_area", "cancer")
ss.setdefault("t_free", "")
ss.setdefault("t_age", "any")
ss.setdefault("city", "")
ss.setdefault("q", "")
ss.setdefault("step", 0)
ss.setdefault("nav", "overview")
ss.setdefault("view", "main")
ss.setdefault("intent", "")
ss.setdefault("ix_miss", False)


LAST = 4  # steps: 0 who · 1 city · 2 stage · 3 what weighs · 4 plan


def go_step(n: int) -> None:
    ss["step"] = n
    if n < LAST:
        ss.pop("ix", None)
    if n == LAST:
        ss["nav"] = "overview"


def set_view(v: str) -> None:
    ss["view"] = v


def set_nav(item: str) -> None:
    ss["nav"] = item


def cur_aud() -> str:
    """Selected audience key; falls back to 'adult' if the widget state is ever missing/stale."""
    v = ss.get("aud")
    return v if v in jc.AUD else "adult"


def on_aud() -> None:
    a = jc.AUD[cur_aud()]
    canon_set("size_choice", SIZES.index(a["scale"]))
    canon_set("read_on", a["read"])


# ---------------------------------------------------------------- language-proof widgets
# Streamlit derives a widget's identity from its label/options/placeholder. Those change with the language,
# which on some versions wipes the widget's session state. So: the true value lives in ss[name] (canonical),
# and each language gets its own widget (key f"{name}__{lang}") initialised from the canonical value.
def _wk(name: str, lg: str | None = None) -> str:
    # version bumps when the app itself changes the value: a new key forces the browser to take the new value
    return f"{name}__{lg or ss.get('lang_choice', 'it')}__{ss.get('_v_' + name, 0)}"


def canon_set(name: str, value) -> None:
    ss[name] = value
    ss["_v_" + name] = ss.get("_v_" + name, 0) + 1


def val(name: str):
    return ss.get(_wk(name), ss[name])


def _sync(name: str, extra=None):
    wk = _wk(name)  # bound at creation: a late event from a previous-language widget must not crash

    def cb() -> None:
        if wk in ss:
            ss[name] = ss[wk]
            if extra:
                extra()
    return cb


def _idx(name: str, options: list) -> int:
    return options.index(ss[name]) if ss[name] in options else 0


def w_radio(name, label, options, fmt=str, extra=None, **kw):
    return st.radio(label, options, index=_idx(name, options), key=_wk(name), on_change=_sync(name, extra),
                    format_func=fmt, **kw)


def w_select(name, label, options, fmt=str, **kw):
    return st.selectbox(label, options, index=_idx(name, options), key=_wk(name), on_change=_sync(name),
                        format_func=fmt, **kw)


def w_multi(name, label, options, fmt=str, **kw):
    return st.multiselect(label, options, default=[o for o in ss[name] if o in options], key=_wk(name),
                          on_change=_sync(name), format_func=fmt, **kw)


def w_pills(name, label, options, fmt=str, **kw):
    """All options visible as tappable buttons; several can be chosen together."""
    return st.pills(label, options, selection_mode="multi", default=[o for o in ss[name] if o in options], key=_wk(name),
                    on_change=_sync(name), format_func=fmt, **kw)


def w_choice(name, label, options, fmt=str, extra=None, **kw):
    """Single choice shown as bordered boxes (one always selected)."""
    return st.pills(label, options, selection_mode="single", default=ss[name] if ss[name] in options else options[0], required=True,
                    key=_wk(name), on_change=_sync(name, extra), format_func=fmt, **kw)


def w_toggle(name, label):
    return st.toggle(label, value=bool(ss[name]), key=_wk(name), on_change=_sync(name))


def w_text(name, label, **kw):
    return st.text_input(label, value=ss[name], key=_wk(name), on_change=_sync(name), **kw)


def w_area(name, label, **kw):
    return st.text_area(label, value=ss[name], key=_wk(name), on_change=_sync(name), **kw)


def apply_intent() -> None:
    q = str(val("intent")).strip()
    r = understand.parse(q) if q else {"burdens": []}
    if not r["burdens"]:
        ss["ix_miss"] = True
        return
    ss["ix_miss"] = False
    if r["aud"]:
        canon_set("aud", r["aud"])
        on_aud()
    if r["stage"]:
        canon_set("j_stage", r["stage"])
    canon_set("j_burdens", r["burdens"])
    ss["ix"] = {"q": q, "stage": bool(r["stage"])}
    ss["step"] = LAST
    ss["nav"] = "overview"


lang: str = ss["lang_choice"]
L = lambda key, **kw: tr(lang, key, **kw)  # noqa: E731
st.markdown(ui.css(SIZES[ss["size_choice"]], ss["contrast"]), unsafe_allow_html=True)

# ---------------------------------------------------------------- hamburger menu + hero
with st.container(key="menu"):
    with st.popover("☰", key="menu_pop"):
        st.radio("Lingua / Language", ["it", "en"], key="lang_choice",
                 format_func=lambda x: {"it": "🇮🇹 Italiano", "en": "🇬🇧 English"}[x])
        opts = trl(lang, "tb_size_opts")
        w_radio("size_choice", L("tb_size"), [0, 1, 2], fmt=lambda i: opts[i])
        w_toggle("contrast", L("tb_contrast"))
        w_toggle("read_on", L("tb_read"))
        st.button("ℹ️ " + L("about_btn"), key=f"about_btn_{lang}", on_click=set_view, args=("about",), width="stretch")

st.markdown(ui.compact(L("app_title"), L("app_sub")), unsafe_allow_html=True)


def who_pills(ids: list[str]) -> str:
    """'Who to ask' pills; each one opens Google Maps on the nearest such place (city added if given)."""
    city = str(val("city")).strip()
    out = []
    for w in ids:
        d = jc.WHO[w]
        url = ui.esc(maps.search_url(d["q"], city))
        out.append(f'<a class="pill" href="{url}" target="_blank" rel="noopener" title="{ui.esc(L("map_open"))}">'
                   f'{d["icon"]} {ui.esc(d[lang])} 📍</a>')
    return "".join(out)


def burden_card(bid: str) -> str:
    b = jc.BURDEN[bid]
    steps = "".join(f"<li>{ui.esc(s)}</li>" for s in b["steps"][lang])
    who = who_pills(b["ask"])
    return (f'<div class="card"><h4>{b["icon"]} {ui.esc(b["name"][lang])}</h4>'
            f'<div style="opacity:.85"><i>{ui.esc(b["why"][lang])}</i></div>'
            f'<div style="margin-top:.5rem"><b>{ui.esc(L("j_steps"))}</b></div><ol style="margin:.2rem 0 .4rem 1.2rem;padding:0">{steps}</ol>'
            f'<div><b>{ui.esc(L("j_ask"))}:</b> {who}</div></div>')


@st.cache_data(ttl=3600, show_spinner=False)
def fetch_studies(term: str) -> list[dict]:
    return trials.fetch(term)  # raises on failure -> failures are never cached


def run_search() -> None:
    area = jc.AREAS[val("t_area")]
    term = str(val("t_free")).strip() or area[2]
    try:
        items, live = fetch_studies(term), True
    except Exception:  # network blocked, API change, timeout...
        items, live = trials.SAMPLE, False
    ss["t_res"] = {"items": items, "live": live}


def nav_row(step: int, sel: list[str]) -> None:
    if step >= LAST:  # last page: back / restart at the top (the bottom has the topic icon bar)
        n1, n2, _n3 = st.columns([1, 1, 3])
        n1.button("← " + L("wz_back"), key=f"wz_back_{lang}_{step}", on_click=go_step, args=(step - 1,), width="stretch")
        n2.button("↺ " + L("wz_restart"), key=f"wz_restart_{lang}", on_click=go_step, args=(0,), width="stretch")
        return
    try:
        bar = st.container(key="stepnav", horizontal=True)
    except TypeError:
        bar = st.container(key="stepnav")
    with bar:  # fixed at the bottom of the screen, easy to reach with the thumb
        if step > 0:
            st.button("← " + L("wz_back"), key=f"wz_back_{lang}_{step}", on_click=go_step, args=(step - 1,))
        st.button(L("wz_next") + " →", key=f"wz_next_{lang}_{step}", type="primary", on_click=go_step, args=(step + 1,),
                  disabled=(step == 3 and not sel))


def doctor_hub() -> None:
    st.markdown(f'<div class="card" style="border:3px solid #0F766E">🩺 <b>{ui.esc(L("j_doctor_hub"))}</b></div>', unsafe_allow_html=True)


def plan_overview(sel: list[str]) -> None:
    ja = jc.JAUD[cur_aud()]
    stg = jc.STAGE[ss["j_stage"]]
    if ss.get("ix"):
        with st.chat_message("user"):
            st.write(ss["ix"]["q"])
        with st.chat_message("assistant"):
            st.write(L("ix_done", prof=jc.AUD[cur_aud()]["name"][lang], stage=(", " + stg["name"][lang].lower()) if ss["ix"].get("stage") else "",
                       burdens=", ".join(jc.BURDEN[b]["name"][lang].lower() for b in sel)))
    marks: dict[int, list[str]] = {}
    for b_ in sel:
        marks.setdefault(jc.BURDEN[b_]["station"], []).append(jc.BURDEN[b_]["icon"])
    st.markdown(ui.journey_map(jc.STATIONS, marks, lang, ss["contrast"]), unsafe_allow_html=True)
    st.caption(L("j_map_help") + " " + L("nav_hint"))
    n_who = len({w for b in sel for w in jc.BURDEN[b]["ask"]})
    n_steps = sum(len(jc.BURDEN[b]["steps"][lang]) for b in sel)
    st.markdown(ui.stats([(str(len(sel)), L("stat_burdens")), (str(n_who), L("stat_who")),
                          (str(len(sel)), L("stat_q")), (str(n_steps), L("stat_steps"))]), unsafe_allow_html=True)
    doctor_hub()
    c1, c2 = st.columns(2, gap="medium")
    c1.markdown(ui.bullet_card(f"{stg['icon']} {L('j_stage_note_h')}", [stg["extra"][lang]]), unsafe_allow_html=True)
    c2.markdown(ui.bullet_card("💛 " + L("j_tips_h"), ja["tips"][lang]), unsafe_allow_html=True)

    qs = [jc.BURDEN[b]["q"][lang] for b in sel]
    bring = [jc.BURDEN[b]["bring"][lang] for b in sel]
    plan_b = [{"icon": jc.BURDEN[b]["icon"], "name": jc.BURDEN[b]["name"][lang], "steps": jc.BURDEN[b]["steps"][lang],
               "ask": L("j_ask") + ": " + ", ".join(jc.WHO[w][lang] for w in jc.BURDEN[b]["ask"])} for b in sel]
    d1, d2 = st.columns(2)
    d1.download_button(L("j_print_btn"), printable.plan_html(lang, stg["name"][lang], plan_b, qs, bring, ja["tips"][lang]),
                       file_name=f"piano-{lang}.html", mime="text/html", key="dl_plan", width="stretch")
    d2.download_button(L("big_btn"), printable.plan_html(lang, stg["name"][lang], plan_b, qs, bring, ja["tips"][lang], big=True),
                       file_name=f"piano-grande-{lang}.html", mime="text/html", key="dl_plan_big", width="stretch")
    st.caption(L("j_print_help"))
    share = "\n".join([f"🧭 {L('share_intro')} – {stg['name'][lang]}"] +
                      [f"{jc.BURDEN[b]['icon']} {jc.BURDEN[b]['name'][lang]}: {jc.BURDEN[b]['q'][lang]}" for b in sel] +
                      ["🩺 " + L("j_doctor_hub")])
    st.markdown(f'<div class="help"><b>🤝 {ui.esc(L("help_h"))}</b><br>{ui.esc(L("help_p"))}</div>', unsafe_allow_html=True)
    h1, h2, _ = st.columns([1, 1, 2])
    h1.link_button("💬 " + L("share_wa"), "https://wa.me/?text=" + quote(share), width="stretch", key="sh_wa")
    h2.link_button("✉️ " + L("share_mail"), f"mailto:?subject={quote(L('share_intro'))}&body={quote(share)}", width="stretch", key="sh_mail")
    if ss["read_on"]:
        spoken = " ".join([stg["name"][lang] + "."] + [jc.BURDEN[b]["name"][lang] + ". " + jc.BURDEN[b]["steps"][lang][0] for b in sel])
        ui.read_aloud(spoken, lang, L("read_btn"), L("read_stop"), key="plan")


def plan_burden(b: str) -> None:
    d = jc.BURDEN[b]
    doctor_hub()
    st.caption("📍 " + L("map_hint"))
    c1, c2 = st.columns([3, 2], gap="medium")
    c1.markdown(burden_card(b), unsafe_allow_html=True)
    c2.markdown(ui.bullet_card("❓ " + L("j_q_h"), [d["q"][lang]]), unsafe_allow_html=True)
    c2.markdown(ui.bullet_card("🎒 " + L("j_bring_h"), [d["bring"][lang]]), unsafe_allow_html=True)
    if ss["read_on"]:
        ui.read_aloud(d["name"][lang] + ". " + " ".join(d["steps"][lang]), lang, L("read_btn"), L("read_stop"), key=f"burden_{b}")


def bottom_nav(items: list[str], active: str) -> None:
    """Icon bar fixed at the bottom of the screen (thumb-friendly); the active item also shows its name."""
    try:
        bar = st.container(key="bottomnav", horizontal=True)
    except TypeError:  # older Streamlit without horizontal containers
        bar = st.container(key="bottomnav")
    with bar:
        for it in items:
            icon = "🗺️" if it == "overview" else jc.BURDEN[it]["icon"]
            name = L("nav_overview") if it == "overview" else jc.BURDEN[it]["name"][lang]
            on = it == active
            st.button(f"{icon} {name}" if on else icon, key=f"nav_{it}_{lang}", type="primary" if on else "secondary",
                      on_click=set_nav, args=(it,), help=name)


def render_plan() -> None:
    step = min(max(int(ss.get("step", 0)), 0), LAST)
    st.markdown(ui.stepper([L(f"wz_s{i}") for i in range(1, 6)], step, ["🙋", "📍", "🚦", "⚖️", "🗺️"]), unsafe_allow_html=True)
    sel = [b for b in jc.BURDENS if b in ss["j_burdens"]]

    if step == 0:
        st.markdown(f"#### {L('aud_h')}")
        st.caption(L("aud_sub"))
        with st.container(key="grp_aud"):
            w_choice("aud", L("aud_h"), jc.AUDIENCES, extra=on_aud, label_visibility="collapsed",
                     fmt=lambda a: f"{jc.AUD[a]['icon']} {jc.AUD[a]['name'][lang]}")
        st.caption(f"💬 {jc.JAUD[cur_aud()]['tag'][lang]}")
        with st.expander("✨ " + L("ix_h")):
            st.write(L("ix_p"))
            w_text("intent", L("ix_label"), placeholder=L("ix_ph"))
            iex = trl(lang, "ix_ex")
            for i, (col, ex) in enumerate(zip(st.columns(len(iex)), iex)):
                col.button(ex, key=f"ixex_{lang}_{i}", on_click=canon_set, args=("intent", ex), width="stretch")
            st.button("✨ " + L("ix_btn"), key=f"ix_go_{lang}", type="primary", on_click=apply_intent)
            if ss.get("ix_miss"):
                st.info(L("ix_miss"))
    elif step == 1:
        st.markdown(f"#### 📍 {L('city_label')}")
        w_text("city", L("city_label"), placeholder=L("city_ph"), label_visibility="collapsed")
        st.caption(L("city_help"))
    elif step == 2:
        st.markdown(f"#### {L('j_stage_h')}")
        with st.container(key="grp_stage"):
            w_choice("j_stage", L("j_stage_h"), jc.STAGES, label_visibility="collapsed",
                     fmt=lambda s: f"{jc.STAGE[s]['icon']} {jc.STAGE[s]['name'][lang]}")
    elif step == 3:
        st.markdown(f"#### {L('j_burden_h')}")
        with st.container(key="grp_burden"):
            w_pills("j_burdens", L("j_burden_h"), jc.BURDENS, label_visibility="collapsed",
                    fmt=lambda b: f"{jc.BURDEN[b]['icon']} {jc.BURDEN[b]['name'][lang]}")
        st.caption(L("j_privacy"))
        sel = [b for b in jc.BURDENS if b in ss["j_burdens"]]
        if not sel:
            st.info(L("j_burden_none"))
    else:
        nav_row(step, sel)
        if not sel:
            st.info(L("j_burden_none"))
        else:
            st.markdown(f"#### {L('j_plan_h')}")
            nav = ss.get("nav", "overview")
            nav = nav if nav in sel else "overview"
            if nav == "overview":
                plan_overview(sel)
            else:
                plan_burden(nav)
            bottom_nav(["overview"] + sel, nav)
        return
    nav_row(step, sel)


def render_journey() -> None:
    def tab_label(key: str) -> str:  # icon on the first line, short name under it
        icon, name = L(key).split(" ", 1)
        return f"{icon}\n{name}"

    t_plan, t_ask, t_tr, t_aid = st.tabs([tab_label(k) for k in ("tab_j_plan", "tab_search", "tab_j_trials", "tab_j_aid")])

    # ------------------------------------------------------------ my path
    with t_plan:
        render_plan()

    # ------------------------------------------------------------ ask (retrieval-only search)
    with t_ask:
        st.subheader(L("s_h"))
        st.write(L("s_p"))
        w_text("q", L("s_label"), placeholder=L("s_ph"))
        exs = trl(lang, "s_ex")
        ecols = st.columns(len(exs))
        for i, (col, ex) in enumerate(zip(ecols, exs)):
            col.button(ex, key=f"ex_{lang}_{i}", on_click=canon_set, args=("q", ex), width="stretch")
        st.caption("🔒 " + L("s_note"))
        query = str(val("q")).strip()
        if query:
            hits = search.search(query, lang, k=5)
            if not hits:
                st.info(L("s_none"))
            for _, d in hits:
                st.markdown(f'<div class="card"><h4>{d["icon"]} {ui.esc(d["title"])}</h4><div>{ui.esc(d["text"])}</div>'
                            f'<div style="margin-top:.4rem;opacity:.8">📂 {ui.esc(L("s_from"))}: {ui.esc(L(d["sec"]))}</div>'
                            f'<div style="margin-top:.3rem"><b>{ui.esc(L("j_ask"))}:</b> {who_pills(d["ask"])}</div></div>',
                            unsafe_allow_html=True)

    # ------------------------------------------------------------ clinical studies
    with t_tr:
        st.subheader(L("t_h"))
        st.write(L("t_p"))
        st.markdown(f"##### {L('t_path_h')}")
        cols = st.columns(len(jc.PATH))
        for col, p in zip(cols, jc.PATH):
            col.markdown(f'<div class="card" style="min-height:11.5rem"><div style="font-size:1.6rem">{p["icon"]}</div>'
                         f'<h4>{ui.esc(p["t"][lang])}</h4><div>{ui.esc(p["d"][lang])}</div></div>', unsafe_allow_html=True)
        r1, r2 = st.columns(2, gap="medium")
        r1.markdown(ui.bullet_card("🛡️ " + L("t_rights_h"), jc.RIGHTS[lang]), unsafe_allow_html=True)
        with r2:
            st.markdown(f"**{L('t_myths_h')}**")
            for m in jc.MYTHS:
                with st.expander(f"❌ {m['m'][lang]}"):
                    st.markdown(f"✅ **{L('t_fact')}.** {m['f'][lang]}")
            if w_toggle("kids", L("t_kids")):
                st.markdown(f'<div class="card"><h4>👧👦 {ui.esc(L("t_kids_h"))}</h4>{ui.esc(jc.KIDS[lang])}</div>', unsafe_allow_html=True)

        st.markdown(f"#### {L('t_find_h')}")
        st.write(L("t_find_p"))
        f1, f2, f3 = st.columns([1.2, 1.2, 1.2])
        with f1:
            w_select("t_area", L("t_area"), list(jc.AREAS), fmt=lambda a: f"{jc.AREAS[a][0]} {jc.AREAS[a][1][lang]}")
        with f2:
            w_text("t_free", L("t_free"), placeholder=L("t_free_ph"))
        with f3:
            w_select("t_age", L("t_age"), jc.AGE_BANDS, fmt=lambda a: jc.AGE_BAND[a][lang])
        st.caption("🔒 " + L("t_privacy_search"))
        st.button(L("t_btn"), type="primary", on_click=run_search, key="t_go")
        res = ss.get("t_res")
        if res:
            st.caption(L("t_live") if res["live"] else L("t_sample"))
            items = [s for s in res["items"] if trials.age_ok(s, ss["t_age"])]
            items.sort(key=lambda s: -len(s["cities"]))
            if not items:
                st.info(L("t_none"))
            else:
                shown = items[:8]
                st.caption(L("t_results", m=len(shown), n=len(items)))
                for s in shown:
                    p = trials.plain(s, lang, jc.PHASES)
                    conds = ", ".join(s["conditions"])
                    rows = (f'<div><b>{ui.esc(L("t_c_cond"))}:</b> {ui.esc(conds)}</div>'
                            f'<div><b>{ui.esc(L("t_c_what"))}:</b> {ui.esc(p["what"])}</div>'
                            f'<div><b>{ui.esc(L("t_c_phase"))}:</b> {ui.esc(p["phase"])}</div>'
                            f'<div><b>{ui.esc(L("t_c_who"))}:</b> {ui.esc(p["who"])}</div>'
                            f'<div><b>{ui.esc(L("t_c_where"))}:</b> {ui.esc(p["where"])}</div>'
                            f'<div><b>{ui.esc(L("t_c_sponsor"))}:</b> {ui.esc(p["sponsor"])}</div>')
                    st.markdown(f'<div class="card"><h4>{ui.esc(s["title"])} <span class="sn" style="font-size:.8rem">{ui.esc(s["nct"])}</span></h4>{rows}'
                                f'<div style="margin-top:.4rem">👉 {ui.esc(L("t_c_next_text"))}</div></div>', unsafe_allow_html=True)
                    if not s["simulated"]:
                        st.link_button("🔗 " + L("t_c_link"), trials.STUDY_URL.format(nct=s["nct"]), key=f"lk_{s['nct']}")
                        sites = s.get("sites", [])[:4]
                        if sites:
                            st.caption("📍 " + L("t_sites_h"))
                            origin = str(val("city")).strip()
                            for k, site in enumerate(sites):
                                q = maps.site_query(site)
                                name = site["facility"] or site["city"]
                                a, b, c = st.columns([3, 1, 1])
                                a.markdown(f"**{name}** · {site['city']}" if site["facility"] else f"**{site['city']}**")
                                b.link_button("🗺️ " + L("map_btn"), maps.search_url(q), key=f"m_{s['nct']}_{k}")
                                c.link_button("🚆 " + L("route_btn"), maps.dir_url(q, origin), key=f"r_{s['nct']}_{k}")
                    else:
                        st.caption("📍 " + L("t_sim_nomap"))

    # ------------------------------------------------------------ help and savings
    with t_aid:
        st.subheader(L("a_h"))
        st.write(L("a_p"))
        cols = st.columns(2, gap="medium")
        for i, a in enumerate(jc.AIDS):
            who = who_pills(a["ask"])
            cols[i % 2].markdown(f'<div class="card"><h4>{a["icon"]} {ui.esc(a["t"][lang])}</h4><div>{ui.esc(a["d"][lang])}</div>'
                                 f'<div style="margin-top:.4rem"><b>{ui.esc(L("j_ask"))}:</b> {who}</div></div>', unsafe_allow_html=True)
        st.warning(L("a_verify"))
        st.markdown(f"##### {L('t_sources_h')}")
        cols = st.columns(len(jc.SOURCES))
        for col, src in zip(cols, jc.SOURCES):
            col.link_button(src["name"], src["url"], help=src["d"][lang])


def render_about() -> None:
    st.button("← " + L("wz_back"), key=f"about_back_{lang}", on_click=set_view, args=("main",))
    st.markdown(ui.hero(L("app_sub"), L("app_title"), L("hero_j_h"), L("hero_j_p"),
                        [L("chip_private"), L("chip_official"), L("chip_doctor"), L("chip_bi")]), unsafe_allow_html=True)
    st.subheader(L("about_h"))
    h_a, h_b = st.columns(2, gap="medium")
    h_a.markdown(ui.bullet_card("⚙️ " + L("how_j_h"), trl(lang, "how_j")), unsafe_allow_html=True)
    h_b.markdown(ui.bullet_card("🚀 " + L("scale_j_h"), trl(lang, "scale_j")), unsafe_allow_html=True)
    st.markdown(ui.bullet_card("ℹ️ " + L("about_notes_h"), [L("j_disc"), L("foot_disc")]), unsafe_allow_html=True)
    st.markdown(f"**{L('foot_links')}**")
    l1, l2, l3, l4 = st.columns(4)
    l1.link_button("salute.gov.it", MINISTRY_URL, width="stretch")
    l2.link_button("aifa.gov.it", AIFA_URL, width="stretch")
    l3.link_button("clinicaltrials.gov", "https://clinicaltrials.gov", width="stretch")
    l4.link_button("💻 " + L("about_code"), "https://github.com/Kuhyar-saeedi/il-clic-giusto", width="stretch")


if ss.get("view") == "about":
    render_about()
else:
    render_journey()
