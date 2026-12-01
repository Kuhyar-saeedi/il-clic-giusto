"""Farmaci Online Sicuri – Streamlit app (Beautiful Hack 2026, Challenge 02)."""
import streamlit as st

import i18n
from quiz_data import ITEMS
from redflags import analyze, level
from registry import load_registry, lookup

st.set_page_config(page_title="Farmaci online sicuri", page_icon="✅", layout="centered")

# Large, readable text for accessibility (low digital literacy).
st.markdown(
    """
    <style>
    html, body, [class*="css"] { font-size: 19px; }
    .stButton button { font-size: 1.05rem; padding: 0.6rem 1.2rem; }
    </style>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    lang_choice = st.radio("Lingua / Language", ["Italiano", "English"], horizontal=True, key="lang_choice")
lang = "it" if lang_choice == "Italiano" else "en"
T = i18n.TEXT[lang]

with st.sidebar:
    st.markdown(T["sidebar_disclaimer"])
    st.divider()
    st.subheader(T["sidebar_official"])
    st.markdown(f"- [{T['link_ministry']}]({i18n.MINISTRY_URL})\n- [{T['link_aifa']}]({i18n.AIFA_URL})")
    st.info(T["demo_note"])

st.title(T["title"])
st.caption(T["subtitle"])

registry = load_registry()
tab_seller, tab_offer, tab_quiz = st.tabs([T["tab_seller"], T["tab_offer"], T["tab_quiz"]])

# ---------------------------------------------------------------- Tab 1
with tab_seller:
    st.write(T["seller_help"])
    query = st.text_input(T["seller_input"], key="seller_query")
    if query.strip():
        row = lookup(query, registry)
        if row:
            st.success(T["seller_found"].format(name=row["name"], region=row["region"]))
            st.caption(T["seller_found_more"])
        else:
            st.error(T["seller_not_found"])
    with st.expander(T["seller_examples"]):
        st.markdown(f"**{T['seller_listed_ex']}**")
        for r in registry[:3]:
            st.code(r["domain"], language=None)
        st.markdown(f"**{T['seller_unlisted_ex']}**")
        st.code("farmacia-super-sconti.example", language=None)
    st.subheader(T["seller_checklist_title"])
    for item in T["seller_checklist"]:
        st.markdown(f"- {item}")

# ---------------------------------------------------------------- Tab 2
with tab_offer:
    st.write(T["offer_help"])
    if st.button(T["offer_example_btn"]):
        st.session_state["offer_text"] = T["offer_example_text"]
    text = st.text_area(T["offer_input"], key="offer_text", height=160)
    if st.button(T["offer_button"], type="primary"):
        if not text.strip():
            st.warning(T["offer_empty"])
        else:
            findings = analyze(text)
            lvl = level(findings)
            msg = T[f"offer_{lvl}"]
            {"none": st.info, "caution": st.warning, "high": st.error}[lvl](f"**{T['levels'][lvl]}.** {msg}")
            if findings:
                st.subheader(T["offer_found"])
                for f in findings:
                    label, why = T["flags"][f.rule]
                    st.markdown(f"**{label}** — “{f.snippet}”  \n{why}")

# ---------------------------------------------------------------- Tab 3
with tab_quiz:
    st.write(T["quiz_help"])
    with st.form("quiz_form"):
        answers = {}
        for i, item in enumerate(ITEMS, start=1):
            st.markdown(f"**{i}.** {item[lang]}")
            answers[item["id"]] = st.radio(
                f"q{i}",
                [T["quiz_trust"], T["quiz_dont"]],
                index=None,
                key=f"quiz_{item['id']}",
                label_visibility="collapsed",
            )
            st.divider()
        submitted = st.form_submit_button(T["quiz_submit"], type="primary")
    if submitted:
        if any(a is None for a in answers.values()):
            st.warning(T["quiz_answer_all"])
        else:
            score = 0
            for i, item in enumerate(ITEMS, start=1):
                said_trust = answers[item["id"]] == T["quiz_trust"]
                ok = said_trust == item["trustworthy"]
                score += ok
                (st.success if ok else st.error)(
                    f"**{i}. {T['quiz_right'] if ok else T['quiz_wrong']}.** {item['why_' + lang]}"
                )
            st.subheader(T["quiz_score"].format(score=score, total=len(ITEMS)))
