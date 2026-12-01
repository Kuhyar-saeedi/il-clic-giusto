# Farmaci online sicuri · Safe Medicines Online

Beautiful Hack 2026 · Challenge 02 "Farmaci Online Sicuri: il clic giusto"

A simple, bilingual (Italian/English) web app that helps people **recognise authorised online channels** and **spot warning signs in offers, ads and social messages before buying**, and that raises awareness among young people and families.

> Information tool only. It gives no medical advice, never suggests, compares or doses medicines, and does not replace the doctor or the pharmacist. In an emergency call 112.

## The problem
More and more people look for and buy medicines online, but most illegal listings go unrecognised. People with little digital confidence need a clear answer in seconds, not a legal guide.

## What it does
1. **Check a seller** – looks a shop name or address up in a registry and always sends the user to the official Ministry of Health list for the real check, together with a five-point "before you buy" checklist.
2. **Check an offer** – paste an ad, message or social post; a transparent rule engine highlights warning signs (no prescription, miracle claims, pressure to hurry, risky payment, private contact, hidden origin, unusually large discount) and explains each one in plain language. It never says an offer is "safe".
3. **Spot the fake** – a short quiz with simulated listings that teaches the same signs, with an explanation after every answer.

## Accessibility
Large text, three tabs, one action per screen, plain verdicts, Italian by default with an English toggle, no sign-up, no personal data collected.

## How it respects the hackathon rules
- **Non-commercial, no brands:** no company, product or medicine names; no prices compared; nothing is sold or recommended.
- **Official sources, no accusations:** the seller check points to the Ministry of Health's official list. All shops and sites in the demo and quiz are **simulated** (reserved `.example` domains); no real website is judged.
- **Not diagnostic, not a substitute:** no symptoms, no eligibility, no medicine advice; every screen refers to the pharmacist or doctor.
- **Open or synthetic data:** no health data is processed at all.
- **Open source, non-commercial licence:** [PolyForm Noncommercial 1.0.0](LICENSE).
- **Written during the hackathon.**

## Run it
```bash
pip install -r requirements.txt
streamlit run app.py
pytest            # 11 tests: rules, registry lookup, UI flows in both languages
```

## Technology
Python, Streamlit, a rule-based detector with explainable signals (regular expressions in Italian and English), CSV registry, pytest with Streamlit's AppTest.

## Scalability and next steps
- `data/registry_sample.csv` is a drop-in placeholder: load an export of the official lists (same lookup logic) and the seller check works on real data.
- Rules live in one list in `redflags.py` with a weight and a plain-language explanation each; adding a language or a signal is a few lines. A text classifier trained on synthetic examples can be added next to the rules while keeping the explanations.
- Strings are separated in `i18n.py`, so more languages and a larger quiz can be added without touching the logic.
- Possible follow-ups, co-designed with patient associations and pharmacists: a browser extension and a mobile-friendly kiosk mode for pharmacies and schools.

## Limitations
Rules can miss new scam wording, and "no signs found" is never a guarantee of safety. The registry in this repo is a simulated sample.

## Team
Team 14 – Kuhyar Saeedi, Daniel Mahmoody, Mahyar Emami, Davoud Jokar

## Licence
PolyForm Noncommercial License 1.0.0 – see [LICENSE](LICENSE).
