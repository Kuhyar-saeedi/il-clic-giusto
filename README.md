# 🛡️ Il clic giusto · The Right Click

**Beautiful Hack 2026 – Challenge 02: "Farmaci Online Sicuri: il clic giusto"**
Team 14 – Kuhyar Saeedi, Daniel Mahmoody, Mahyar Emami, Davoud Jokar

Bilingual (Italian / English) web app that helps people of every age tell trustworthy online medicine sellers from scams. Paste a message, an ad or a website address and get a clear 0–100 risk level, the reasons in plain words, and what to do next.

> Educational prototype. Not medical advice and not a guarantee. All shops in the sample list are **simulated** (`.example` domains). No real medicine, brand or company names. No personal or health data is collected or stored.

## Who it is for
| Profile | What changes |
|---|---|
| 🎧 Young people | Social/chat/influencer scenarios, "show it to a trusted adult" nudge, quiz on DMs and discount codes |
| 🧑‍💼 Adults | Ads, fake "refill" emails, shortages and advance-payment tricks |
| 🧓 Over 65 | Larger text and read-aloud by default, calm wording, SMS/email scenarios, "show it to a relative or pharmacist" |
| 👨‍👩‍👧 Families & carers | Conversation starters, a printable sheet, a shared quiz |

Optional **situations** (daily therapy, everyday ailments, weight/skin/hair, sensitive matters, new or hard-to-find therapies) add targeted tips. Users never state a condition and nothing is stored.

**Accessibility:** language switch IT/EN, 3 text sizes, high-contrast mode, read-aloud (browser speech synthesis), results never rely on colour alone (icon + text + number).

## How the score works
Three independent, explainable checks, combined with a noisy-OR:
1. **Transparent rules** – 9 signals (no prescription, no doctor, secret cure, miracle claims, urgency, risky payment, private channel, hidden origin, huge discount) in IT and EN. Generic signals count only when the text is about medicines/health, to avoid false alarms (e.g. a shoe discount).
2. **Address heuristics** – IP/numeric hosts, punycode, hyphens/digits, offer keywords, risky TLDs, missing https. Offline: sites are never visited.
3. **Text model** – TF-IDF (words + character n-grams) + logistic regression, trained at start-up from `data/synthetic_train.csv` (3,200 bilingual synthetic messages, including "polite" scams and hard-negative legitimate texts). Shows the words that weigh most.

A seller found in the registry lowers the score but never cancels the text signals. Levels: low < 25, caution < 55, high ≥ 55.

## Honest evaluation (`python train.py` → `data/metrics.json`)
- Grouped cross-validation on synthetic data (whole sentence templates held out): accuracy 98.9 %, precision 100 %, recall 97.8 %.
- 46 hand-written examples never used for training: rules-only F1 0.88, model-only F1 0.96, combined F1 0.96 (22 TN, 2 FP, 0 FN, 22 TP). The two false positives are shown on purpose in the app.
- Data is synthetic and the hand-written set is small: this shows the method works, not that it is ready for real-world use.

## Run it
```bash
pip install -r requirements.txt
streamlit run app.py
```
Tests: `pip install pytest && python -m pytest -q`. Regenerate data and metrics: `python train.py`.

## Layout
`app.py` UI · `ui.py` CSS/gauge/cards · `content.py` audiences, situations, quiz · `i18n.py` strings IT/EN · `scoring.py` · `redflags.py` · `urlcheck.py` · `model.py` · `synth.py` · `registry.py` · `printable.py` · `data/` · `tests/`

## Limits and scaling
Analyses only pasted text and addresses; the registry is a simulation. Next steps: plug in the official list of authorised sites (Ministry of Health), kits for pharmacies/schools/patient associations, browser extension and messaging bot, more languages, opt-in user reports to retrain.

## Official links
[Ministero della Salute – vendita online](https://www.salute.gov.it/new/it/tema/farmacie/autorizzazione-alla-vendita-line/) · [AIFA – contrasto al crimine farmaceutico](https://www.aifa.gov.it/it/web/guest/contrasto-al-crimine-farmaceutico) · [Polizia Postale](https://www.commissariatodips.it)

## Licence
PolyForm Noncommercial 1.0.0
