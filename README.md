# 🧭 Ultimo Miglio · Last Mile

**Beautiful Hack 2026 – Challenge 01: "Ultimo Miglio | la cura a portata di mano"**
Team 14 – Kuhyar Saeedi, Daniel Mahmoody, Mahyar Emami, Davoud Jokar

Bilingual (Italian / English) web app that makes the path from an approved treatment to the patient's everyday life **lighter, clearer and more affordable**. It works on the *process*, not on a disease, so it fits every age and every condition, and it **asks for no personal data**.

> Educational prototype. General information only: rules and services vary by Region and by case, and the app always sends people back to the care centre, the ASL/URP or a patronato. It never suggests medicines and never replaces a doctor. Official sources only.

## What it does
1. **My path (Il mio percorso)**, a 5-page guided flow (about you → city → where you are → what weighs → your plan, with Next/Back and a progress bar) so each screen shows one thing. All topics are shown as tappable buttons that can be combined; the plan then has one page per chosen topic, switched with a thumb-friendly icon bar fixed at the bottom of the screen. Language, text size, contrast and read-aloud live in a ☰ menu. A **"tell us in one sentence" box** (rule-based keyword understanding, IT/EN, no generative AI) can fill the steps for the person and jump straight to the plan. The person picks where they are (exploring / about to start / in treatment for a while) and what weighs most: understanding information, paperwork, costs, travel, organising visits, feeling supported. A route map (research → approval → Region → centre and pharmacy → home) shows where each burden usually appears. The app builds a plan: concrete steps, *who to ask* (care centre, ASL/URP, pharmacist, patronato, patient associations), questions for the next visit, what to bring, tips for the person's profile, and a **printable one-page plan**.
2. **Clinical studies in plain words.** Phases and approval explained simply, patient rights, myth-or-fact, a child-friendly explanation, and a **finder for studies recruiting in Italy** from the open ClinicalTrials.gov registry. Each study is rewritten with fixed simple sentences (type, phase, who can take part, cities); intervention/drug names are deliberately not shown; every card points back to the doctor and to the official record. If the registry is unreachable the app shows clearly labelled *simulated* examples.
3. **Help and savings.** What to ask about: co-payment exemptions, treatment closer to home, remote visits and renewals, travel and lodging help, carer leave, deductible expenses, what a study covers; links to official sources (AIFA, ClinicalTrials.gov, EU CTIS, EUPATI, Ministry of Health).

4. **Ask (Chiedi).** A free-text box that finds the best-matching existing card (BM25 ranking with an Italian/English synonym table). It is *retrieval-only*: it never generates text, so every answer is a human-written card shown unchanged, with its section and who to ask.
5. **"With someone's help" mode.** A stats strip summarises the plan; the plan can be printed in large type or sent by WhatsApp/email, so a relative, friend or doctor can fill it in for someone who cannot use the app.
6. **Maps everywhere.** Every *who to ask* opens Google Maps on the nearest such place (care centre, ASL/URP, pharmacy, patronato, patient association); each real study site gets *Map* and *Route* links. Plain URLs, no API key; an optional city only goes into the link the person chooses to open.

## Who it is for
| Profile | What changes |
|---|---|
| 🎧 Young people | Right to be addressed directly, school/university letters, paediatric-to-adult transition |
| 🧑‍💼 Adults | Work-compatible scheduling, leave, tracking deductible expenses |
| 🧓 Over 65 | Larger text and read-aloud by default, bring a trusted person, medicine list, collection near home |
| 👨‍👩‍👧 Families & carers | Explaining visits to children, carer leave and benefits, support for those who care |

**Accessibility:** Italian/English, 3 text sizes, high-contrast mode, read-aloud (browser speech synthesis), no information carried by colour alone.

## Design principles
- **Process over disease:** the burdens are the same across conditions, so the tool scales to any age and any condition.
- **Privacy by design:** nothing about the person's health is asked or stored; the only text sent anywhere is an optional search word to the public registry (and, if the person taps a map link, the place and optional city typed by them to Google Maps).
- **Safe by construction:** fixed templates instead of generated text; no drug names; no eligibility judgement; always "ask your doctor".
- **Honest:** plans come from human-written checklists (no claim of AI or clinical validation); general statements are phrased as "ask whether…" because services differ by Region.

## Run it
```bash
pip install -r requirements.txt
streamlit run app.py
```
Tests: `pip install pytest && python -m pytest -q`

## Layout
`app.py` UI · `search.py` retrieval-only search · `maps.py` Google Maps links · `ui.py` CSS, route map, cards · `journey_content.py` bilingual content · `trials.py` registry client and plain-language templates · `printable.py` one-page plan · `i18n.py` strings · `tests/`

## Next steps
Connect regional services and URP offices for up-to-date information; versions for care centres, patient associations and pharmacies; expert and patient review of the texts; more languages; reminders for deadlines and appointments.

The earlier Challenge 02 prototype (safe online medicines) is kept on the branch `challenge-02-safe-medicines`.

## Licence
PolyForm Noncommercial 1.0.0
