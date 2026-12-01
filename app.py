"""Il clic giusto / The Right Click – Team 14, Beautiful Hack 2026 (Challenge 02).

Run:  streamlit run app.py
Educational prototype. No data stored. All shops/sites in the sample list are simulated.
"""
from __future__ import annotations

import json
from pathlib import Path

import streamlit as st

import content
import journey_content as jc
import printable
import trials
import ui
from i18n import AIFA_URL, MINISTRY_URL, POLIZIA_URL, SIGNAL_TXT, tr, trl
from model import RiskModel
from registry import load_registry, lookup
from scoring import assess

ROOT = Path(__file__).parent
SIZES = [100, 115, 130]

st.set_page_config(page_title="Il clic giusto · The Right Click", page_icon="🛡️", layout="wide")


@st.cache_resource(show_spinner=False)
def get_model() -> RiskModel:
    return RiskModel.from_csv()


@st.cache_resource(show_spinner=False)
def get_registry() -> list[dict]:
    return load_registry()


@st.cache_data(show_spinner=False)
def get_metrics() -> dict:
    p = ROOT / "data" / "metrics.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


# ---------------------------------------------------------------- state & callbacks
ss = st.session_state
ss.setdefault("lang_choice", "it")
ss.setdefault("size_choice", 0)
ss.setdefault("contrast", False)
ss.setdefault("read_on", False)
ss.setdefault("aud", "adult")
ss.setdefault("sits", [])
ss.setdefault("msg", "")
ss.setdefault("res", None)
ss.setdefault("run", False)
ss.setdefault("mode", "journey")
ss.setdefault("kids", False)
ss.setdefault("lookup_q", "")
ss.setdefault("j_stage", "start")
ss.setdefault("j_burdens", ["docs", "travel", "cost"])
ss.setdefault("t_area", "cancer")
ss.setdefault("t_free", "")
ss.setdefault("t_age", "any")


def cur_aud() -> str:
    """Selected audience key; falls back to 'adult' if the widget state is ever missing/stale."""
    v = ss.get("aud")
    return v if v in content.AUD else "adult"


def on_aud() -> None:
    a = content.AUD[cur_aud()]
    canon_set("size_choice", SIZES.index(a["scale"]))
    canon_set("read_on", a["read"])
    ss["res"] = None
    reset_quiz()


def reset_quiz() -> None:
    ss["q_idx"], ss["q_score"], ss["q_ans"], ss["q_streak"] = 0, 0, None, 0


def use_example() -> None:
    canon_set("msg", content.AUD[cur_aud()]["example"][ss["lang_choice"]])
    ss["run"] = True


def clear_text() -> None:
    canon_set("msg", "")
    ss["res"] = None


def answer(says_trust: bool) -> None:
    ids = content.AUD[cur_aud()]["quiz"]
    q = content.QUIZ[ids[ss["q_idx"]]]
    ok = says_trust == q["trust"]
    ss["q_ans"] = ok
    ss["q_score"] += int(ok)
    ss["q_streak"] = ss["q_streak"] + 1 if ok else 0


def next_q() -> None:
    ss["q_idx"] += 1
    ss["q_ans"] = None


if "q_idx" not in ss:
    reset_quiz()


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


def w_toggle(name, label):
    return st.toggle(label, value=bool(ss[name]), key=_wk(name), on_change=_sync(name))


def w_text(name, label, **kw):
    return st.text_input(label, value=ss[name], key=_wk(name), on_change=_sync(name), **kw)


def w_area(name, label, **kw):
    return st.text_area(label, value=ss[name], key=_wk(name), on_change=_sync(name), **kw)


lang: str = ss["lang_choice"]
L = lambda key, **kw: tr(lang, key, **kw)  # noqa: E731
st.markdown(ui.css(SIZES[ss["size_choice"]], ss["contrast"]), unsafe_allow_html=True)

# ---------------------------------------------------------------- hero + toolbar
if ss["mode"] == "journey":
    st.markdown(ui.hero("Ultimo Miglio" if lang == "it" else "Last Mile", L("app_title"), L("hero_j_h"), L("hero_j_p"),
                        [L("chip_private"), L("chip_official"), L("chip_doctor"), L("chip_bi")]), unsafe_allow_html=True)
else:
    st.markdown(ui.hero(L("app_sub"), L("app_title"), L("hero_h"), L("hero_p"),
                        [L("chip_private"), L("chip_free"), L("chip_bi")]), unsafe_allow_html=True)
w_radio("mode", "mode", ["journey", "safe"], fmt=lambda m: L("mode_journey") if m == "journey" else L("mode_safe"),
        horizontal=True, label_visibility="collapsed")

c1, c2, c3, c4 = st.columns([1.3, 1.5, 1, 1])
with c1:
    st.radio("Lingua / Language", ["it", "en"], key="lang_choice", horizontal=True,
             format_func=lambda x: {"it": "🇮🇹 Italiano", "en": "🇬🇧 English"}[x])
with c2:
    opts = trl(lang, "tb_size_opts")
    w_radio("size_choice", L("tb_size"), [0, 1, 2], fmt=lambda i: opts[i], horizontal=True)
with c3:
    w_toggle("contrast", L("tb_contrast"))
with c4:
    w_toggle("read_on", L("tb_read"))

# ---------------------------------------------------------------- audience + situations
with st.container():
    st.markdown(f"#### {L('aud_h')}")
    st.caption(L("aud_sub"))
    w_radio("aud", L("aud_h"), content.AUDIENCES, extra=on_aud, horizontal=True, label_visibility="collapsed",
            fmt=lambda a: f"{content.AUD[a]['icon']} {content.AUD[a]['name'][lang]}")
    aud = content.AUD[cur_aud()]
    if ss["mode"] == "journey":
        st.caption(f"💬 {jc.JAUD[cur_aud()]['tag'][lang]}")
    else:
        st.caption(f"💬 {aud['tag'][lang]}")
        with st.expander(f"🎯 {L('sit_h')}"):
            st.caption(L("sit_sub"))
            w_multi("sits", L("sit_h"), content.SITUATIONS, label_visibility="collapsed",
                    fmt=lambda s: f"{content.SIT[s]['icon']} {content.SIT[s]['name'][lang]}")

def render_safe() -> None:
    tab_check, tab_site, tab_learn, tab_play, tab_how = st.tabs(
        [L("tab_check"), L("tab_site"), L("tab_learn"), L("tab_play"), L("tab_how")])


    def paid_block(key: str) -> None:
        with st.expander(L("paid_h")):
            st.write(L("paid_p"))
            for i, step in enumerate(trl(lang, "paid_steps"), 1):
                st.markdown(f"**{i}.** {step}")
            a, b = st.columns(2)
            a.link_button(L("paid_link1"), POLIZIA_URL)
            b.link_button(L("paid_link2"), AIFA_URL)
            st.download_button(L("print_btn"), printable.sheet_html(lang), file_name=f"scheda-{lang}.html",
                               mime="text/html", key=f"dl_{key}")
            st.caption(L("print_help"))


    # ================================================================ TAB 1 – CHECK
    with tab_check:
        st.subheader(L("check_h"))
        st.write(L("check_p"))
        w_area("msg", L("check_h"), height=140, placeholder=L("check_ph"), label_visibility="collapsed")
        b1, b2, b3, _ = st.columns([1.3, 1.3, 0.8, 2])
        go = b1.button(L("btn_analyze"), type="primary", width="stretch")
        b2.button(L("btn_example"), on_click=use_example, width="stretch")
        b3.button(L("btn_clear"), on_click=clear_text, width="stretch")
        st.caption(f"🔒 {L('privacy_note')}")

        if go or ss["run"]:
            ss["run"] = False
            if not ss["msg"].strip():
                st.warning(L("empty_warn"))
                ss["res"] = None
            else:
                with st.spinner("…"):
                    ss["res"] = (ss["msg"], assess(ss["msg"], get_registry(), get_model()))

        if ss["res"] and ss["res"][0] == ss["msg"]:
            a = ss["res"][1]
            lv = a.level
            left, right = st.columns([1, 1.25], gap="large")
            with left:
                st.markdown(ui.gauge_svg(a.risk, lv, L("score_label"), L(f"lvl_{lv}"), ss["contrast"]),
                            unsafe_allow_html=True)
                st.markdown(ui.verdict_card(lv, L(f"lvl_{lv}"), L(f"verdict_{lv}")), unsafe_allow_html=True)
            with right:
                st.markdown(f"##### {L('reasons_h')}")
                if a.findings:
                    rows = ""
                    for f in a.findings:
                        title, expl = SIGNAL_TXT[f.rule][lang]
                        rows += ui.signal_row(content.SIGNAL_ICONS.get(f.rule, "•"), title, expl, f.snippet)
                    st.markdown(f'<div class="card">{rows}</div>', unsafe_allow_html=True)
                else:
                    st.markdown(f'<div class="card">🙂 {ui.esc(L("no_reasons"))}</div>', unsafe_allow_html=True)
                st.caption(("💊 " + L("med_ctx_on")) if a.medical_context else ("ℹ️ " + L("med_ctx_off")))
                if a.top_words:
                    st.markdown(f"**{L('words_h')}**")
                    st.markdown("".join(f'<span class="pill">{ui.esc(w)}</span>' for w in a.top_words),
                                unsafe_allow_html=True)
                    st.caption(L("words_help"))

            if a.hosts or a.registry_hits:
                st.markdown(f"##### {L('reg_h')}")
                for r in a.registry_hits:
                    st.success(L("reg_found", name=r["name"], region=r["region"]))
                hit_domains = {r["domain"] for r in a.registry_hits}
                for h in a.hosts:
                    if h.removeprefix("www.") not in hit_domains:
                        st.info(L("reg_none_host", host=h))

            st.markdown(f"##### {L('now_h')}")
            st.markdown(f'<div class="card">{ui.esc(L("now_" + lv))}<br><br>👉 <b>{ui.esc(aud["nudge"][lang])}</b></div>',
                        unsafe_allow_html=True)
            if ss["sits"] and lv != "low":
                for s in ss["sits"]:
                    sd = content.SIT[s]
                    st.markdown(ui.bullet_card(f"{sd['icon']} {sd['name'][lang]}", [sd["risk"][lang], sd["do"][lang]]),
                                unsafe_allow_html=True)

            spoken = " ".join([L(f"lvl_{lv}") + ".", L(f"verdict_{lv}")] +
                              [SIGNAL_TXT[f.rule][lang][0] + "." for f in a.findings[:4]] + [L("now_" + lv)])
            if ss["read_on"]:
                ui.read_aloud(spoken, lang, L("read_btn"), L("read_stop"), key="res")
            paid_block("check")

    # ================================================================ TAB 2 – AUTHORISED SITE
    with tab_site:
        st.subheader(L("site_h"))
        st.write(L("site_p"))
        cols = st.columns(len(content.SITE_CHECKS))
        for i, (col, chk) in enumerate(zip(cols, content.SITE_CHECKS), 1):
            ttl, body = chk[lang]
            col.markdown(f'<div class="card" style="min-height:11rem"><div style="font-size:1.8rem">{chk["icon"]}</div>'
                         f'<h4>{i}. {ui.esc(ttl)}</h4><div>{ui.esc(body)}</div></div>', unsafe_allow_html=True)
        l1, l2 = st.columns(2)
        l1.link_button("🏛️ " + L("site_official"), MINISTRY_URL)
        l2.link_button("🛡️ " + L("site_aifa"), AIFA_URL)

        st.markdown(f"#### {L('site_lookup_h')}")
        st.caption(L("site_demo_note"))
        q = w_text("lookup_q", L("site_lookup_h"), placeholder=L("site_lookup_ph"), label_visibility="collapsed")
        if st.button(L("site_lookup_btn"), key="lookup_btn"):
            hit = lookup(q, get_registry())
            if hit:
                st.success(L("site_lookup_ok", name=hit["name"], region=hit["region"]))
            else:
                st.warning(L("site_lookup_no"))
        with st.expander("📋 " + L("site_lookup_h")):
            st.dataframe([{"name": r["name"], "domain": r["domain"], "region": r["region"], "type": r["kind"]}
                          for r in get_registry()], hide_index=True, width="stretch")

    # ================================================================ TAB 3 – LEARN
    with tab_learn:
        st.subheader(L("learn_h"))
        st.caption(L("learn_for", aud=f"{aud['icon']} {aud['name'][lang]}"))
        g1, g2 = st.columns(2)
        g1.markdown(ui.bullet_card("📍 " + L("learn_where"), aud["where"][lang]), unsafe_allow_html=True)
        g2.markdown(ui.bullet_card("🎭 " + L("learn_tricks"), aud["tricks"][lang]), unsafe_allow_html=True)
        g3, g4 = st.columns(2)
        g3.markdown(ui.bullet_card("✅ " + L("learn_do"), aud["do"][lang]), unsafe_allow_html=True)
        g4.markdown(ui.bullet_card("💬 " + L("learn_talk"), aud["talk"][lang]), unsafe_allow_html=True)

        st.markdown(f"#### {L('learn_sit')}")
        if not ss["sits"]:
            st.info(L("learn_none_sit"))
        for s in ss["sits"]:
            sd = content.SIT[s]
            st.markdown(ui.bullet_card(f"{sd['icon']} {sd['name'][lang]}", [sd["risk"][lang], sd["do"][lang]]),
                        unsafe_allow_html=True)

        with st.expander("🚩 " + L("learn_signals_h")):
            for sid in content.MAIN_SIGNALS:
                title, expl = SIGNAL_TXT[sid][lang]
                st.markdown(ui.signal_row(content.SIGNAL_ICONS[sid], title, expl, None), unsafe_allow_html=True)
        paid_block("learn")

    # ================================================================ TAB 4 – PLAY
    with tab_play:
        st.subheader(L("play_h"))
        st.write(L("play_p"))
        ids = aud["quiz"]
        n = len(ids)
        if ss["q_idx"] >= n:
            st.markdown(f"### 🏁 {L('play_done')}")
            st.markdown(f"## {L('play_score', s=ss['q_score'], n=n)}")
            st.progress(ss["q_score"] / n)
            st.caption(L("play_share"))
            st.button(L("play_again"), on_click=reset_quiz)
        else:
            q = content.QUIZ[ids[ss["q_idx"]]]
            st.progress(ss["q_idx"] / n, text=L("play_q", i=ss["q_idx"] + 1, n=n))
            st.markdown(f'<div class="scene">{ui.esc(q[lang])}</div>', unsafe_allow_html=True)
            if ss["q_ans"] is None:
                a1, a2 = st.columns(2)
                a1.button(L("play_scam"), on_click=answer, args=(False,), width="stretch", key="ans_scam")
                a2.button(L("play_trust"), on_click=answer, args=(True,), width="stretch", key="ans_trust")
            else:
                ok = ss["q_ans"]
                msg = f"**{L('play_ok') if ok else L('play_ko')}** {q['why_' + lang]}"
                (st.success if ok else st.error)(msg)
                if q["tags"]:
                    st.markdown("".join(
                        f'<span class="pill">{content.SIGNAL_ICONS.get(t, "•")} {ui.esc(SIGNAL_TXT[t][lang][0])}</span>'
                        for t in q["tags"]), unsafe_allow_html=True)
                if ss["q_streak"] >= 2:
                    st.caption("🔥 " + L("play_streak", n=ss["q_streak"]))
                st.button(L("play_next"), on_click=next_q, type="primary")

    # ================================================================ TAB 5 – HOW IT WORKS
    with tab_how:
        st.subheader(L("how_h"))
        st.write(L("how_p"))
        cols = st.columns(3)
        for col, k in zip(cols, ["how_1", "how_2", "how_3"]):
            head, body = L(k).split("|", 1)
            col.markdown(f'<div class="card" style="min-height:13rem"><h4>{ui.esc(head.strip("*"))}</h4>'
                         f'<div>{ui.esc(body)}</div></div>', unsafe_allow_html=True)
        st.info(L("how_formula"))

        m = get_metrics()
        if m:
            st.markdown(f"#### {L('metrics_h')}")
            cv, hw = m["grouped_cv"], m["handwritten"]
            st.markdown(f"**{L('metrics_cv')}**")
            k1, k2, k3, k4 = st.columns(4)
            k1.metric(L("metric_acc"), f"{cv['accuracy']:.1%}")
            k2.metric(L("metric_prec"), f"{cv['precision']:.1%}")
            k3.metric(L("metric_rec"), f"{cv['recall']:.1%}")
            k4.metric(L("metric_f1"), f"{cv['f1']:.1%}")
            st.markdown(f"**{L('metrics_hand', n=hw['n'])}**")
            cols = st.columns(3)
            for col, key, lab in zip(cols, ["rules", "model", "combined"], ["metric_rules", "metric_model", "metric_comb"]):
                col.metric(L(lab), f"F1 {hw[key]['f1']:.2f}")
                col.caption(f"{L('metric_acc')} {hw[key]['accuracy']:.0%}")
            cm = m["confusion_combined"]
            st.caption(f"TN {cm['tn']} · FP {cm['fp']} · FN {cm['fn']} · TP {cm['tp']}")
            st.warning(L("fp_note") + " " + L("metrics_note"))

        s1, s2 = st.columns(2)
        s1.markdown(ui.bullet_card("🧭 " + L("limits_h"), trl(lang, "limits")), unsafe_allow_html=True)
        s2.markdown(ui.bullet_card("🚀 " + L("scale_h"), trl(lang, "scale")), unsafe_allow_html=True)


def pills(items: list[str]) -> str:
    return "".join(f'<span class="pill">{ui.esc(i)}</span>' for i in items)


def burden_card(bid: str) -> str:
    b = jc.BURDEN[bid]
    steps = "".join(f"<li>{ui.esc(s)}</li>" for s in b["steps"][lang])
    who = pills([f"{jc.WHO[w]['icon']} {jc.WHO[w][lang]}" for w in b["ask"]])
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


def render_journey() -> None:
    ja = jc.JAUD[cur_aud()]
    t_plan, t_tr, t_aid, t_how = st.tabs([L("tab_j_plan"), L("tab_j_trials"), L("tab_j_aid"), L("tab_how")])

    # ------------------------------------------------------------ my path
    with t_plan:
        st.markdown(f"#### {L('j_stage_h')}")
        w_radio("j_stage", L("j_stage_h"), jc.STAGES, horizontal=True, label_visibility="collapsed",
                fmt=lambda s: f"{jc.STAGE[s]['icon']} {jc.STAGE[s]['name'][lang]}")
        st.markdown(f"#### {L('j_burden_h')}")
        w_multi("j_burdens", L("j_burden_h"), jc.BURDENS, label_visibility="collapsed",
                fmt=lambda b: f"{jc.BURDEN[b]['icon']} {jc.BURDEN[b]['name'][lang]}")
        st.caption(L("j_privacy"))
        sel = [b for b in jc.BURDENS if b in ss["j_burdens"]]
        marks: dict[int, list[str]] = {}
        for b in sel:
            marks.setdefault(jc.BURDEN[b]["station"], []).append(jc.BURDEN[b]["icon"])
        st.markdown(f"##### {L('j_map_h')}")
        st.markdown(ui.journey_map(jc.STATIONS, marks, lang, ss["contrast"]), unsafe_allow_html=True)
        st.caption(L("j_map_help"))

        if not sel:
            st.info(L("j_burden_none"))
        else:
            stg = jc.STAGE[ss["j_stage"]]
            st.markdown(f"#### {L('j_plan_h')}")
            st.markdown(ui.bullet_card(f"{stg['icon']} {L('j_stage_note_h')}", [stg["extra"][lang]]), unsafe_allow_html=True)
            cols = st.columns(2, gap="medium")
            for i, b in enumerate(sel):
                cols[i % 2].markdown(burden_card(b), unsafe_allow_html=True)
            qs = [jc.BURDEN[b]["q"][lang] for b in sel]
            bring = [jc.BURDEN[b]["bring"][lang] for b in sel]
            q1, q2, q3 = st.columns(3, gap="medium")
            q1.markdown(ui.bullet_card("❓ " + L("j_q_h"), qs), unsafe_allow_html=True)
            q2.markdown(ui.bullet_card("🎒 " + L("j_bring_h"), bring), unsafe_allow_html=True)
            q3.markdown(ui.bullet_card("💛 " + L("j_tips_h"), ja["tips"][lang]), unsafe_allow_html=True)

            plan_b = [{"icon": jc.BURDEN[b]["icon"], "name": jc.BURDEN[b]["name"][lang], "steps": jc.BURDEN[b]["steps"][lang],
                       "ask": L("j_ask") + ": " + ", ".join(jc.WHO[w][lang] for w in jc.BURDEN[b]["ask"])} for b in sel]
            st.download_button(L("j_print_btn"),
                               printable.plan_html(lang, stg["name"][lang], plan_b, qs, bring, ja["tips"][lang]),
                               file_name=f"piano-{lang}.html", mime="text/html", key="dl_plan")
            st.caption(L("j_print_help"))
            if ss["read_on"]:
                spoken = " ".join([stg["name"][lang] + "."] + [jc.BURDEN[b]["name"][lang] + ". " + jc.BURDEN[b]["steps"][lang][0] for b in sel])
                ui.read_aloud(spoken, lang, L("read_btn"), L("read_stop"), key="plan")
        st.caption("ℹ️ " + L("j_disc"))

    # ------------------------------------------------------------ clinical studies
    with t_tr:
        st.subheader(L("t_h"))
        st.write(L("t_p"))
        st.markdown(f"##### {L('t_path_h')}")
        cols = st.columns(len(jc.PATH))
        for col, p in zip(cols, jc.PATH):
            col.markdown(f'<div class="card" style="min-height:9.5rem"><div style="font-size:1.6rem">{p["icon"]}</div>'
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

    # ------------------------------------------------------------ help and savings
    with t_aid:
        st.subheader(L("a_h"))
        st.write(L("a_p"))
        cols = st.columns(2, gap="medium")
        for i, a in enumerate(jc.AIDS):
            who = pills([f"{jc.WHO[w]['icon']} {jc.WHO[w][lang]}" for w in a["ask"]])
            cols[i % 2].markdown(f'<div class="card"><h4>{a["icon"]} {ui.esc(a["t"][lang])}</h4><div>{ui.esc(a["d"][lang])}</div>'
                                 f'<div style="margin-top:.4rem"><b>{ui.esc(L("j_ask"))}:</b> {who}</div></div>', unsafe_allow_html=True)
        st.warning(L("a_verify"))
        st.markdown(f"##### {L('t_sources_h')}")
        cols = st.columns(len(jc.SOURCES))
        for col, src in zip(cols, jc.SOURCES):
            col.link_button(src["name"], src["url"], help=src["d"][lang])

    # ------------------------------------------------------------ how it works
    with t_how:
        st.subheader(L("how_j_h"))
        st.markdown(ui.bullet_card("⚙️ " + L("how_j_h"), trl(lang, "how_j")), unsafe_allow_html=True)
        st.caption("ℹ️ " + L("j_disc"))


if ss["mode"] == "journey":
    render_journey()
else:
    render_safe()


st.markdown(
    f'<div class="footer">{ui.esc(L("foot_disc"))}<br>{ui.esc(L("foot_links"))}: '
    f'<a href="{MINISTRY_URL}" target="_blank">salute.gov.it</a> · '
    f'<a href="{AIFA_URL}" target="_blank">aifa.gov.it</a> · '
    f'<a href="{POLIZIA_URL}" target="_blank">commissariatodips.it</a></div>', unsafe_allow_html=True)
