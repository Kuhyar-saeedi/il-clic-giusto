"""Synthetic Italian/English training data (rule 10: open or synthetic data only).

Everything here is invented: no real ads, shops, people, brands or medicine names.
Scam texts are composed from signal blocks plus "subtle" templates that avoid the
obvious keywords; legitimate texts include hard negatives (discounts, chats and
urgency in non-medical contexts, or in honest pharmacy communication).
"""
from __future__ import annotations

import csv
import random
from pathlib import Path

DATA_DIR = Path(__file__).parent / "data"
TRAIN_CSV = DATA_DIR / "synthetic_train.csv"

FAKE_DOMAINS = [
    "rinnovo-scorte-rapido.top", "farma-sconti-originali.xyz", "pharma-direct-24.click",
    "medicine-cheap-store.icu", "salute-offerte-vip.cc", "refill-now-24h.link", "pillole-economiche.top",
]

SCAM = {
    "it": {
        "products": [
            "pillole dimagranti", "integratore miracoloso", "prodotti per le prestazioni", "trattamento anticaduta",
            "crema per la pelle", "medicinali originali", "farmaci a metà prezzo", "terapia innovativa",
            "cura rapida", "compresse per dormire", "prodotti per la forma fisica", "medicinali generici",
        ],
        "intro": [
            "Offerta esclusiva: {p}", "Disponibili subito {p}!", "Vendo {p}", "Ordina {p} online",
            "{p} senza complicazioni", "Nuovo arrivo: {p}", "Ciao, ho {p} appena arrivati", "Cerchi {p}? Ce l'ho io",
        ],
        "no_rx": ["senza ricetta", "non serve il medico", "niente ricetta, niente visita", "senza prescrizione medica",
                  "senza passare dal medico", "ricetta non necessaria"],
        "claim": ["risultati garantiti", "effetto miracoloso in pochi giorni", "guarigione sicura",
                  "il trattamento che i medici non ti dicono", "100% efficace", "funziona al primo utilizzo"],
        "urgency": ["solo oggi", "ultimi pezzi", "offerta a tempo limitato", "affrettati prima che finisca",
                    "scorte in esaurimento", "fino a mezzanotte"],
        "discount": ["sconto del 70%", "-80% solo per te", "prezzo stracciato", "metà prezzo rispetto alla farmacia",
                     "-60% sul secondo acquisto"],
        "payment": ["paga in crypto", "pagamento solo con carta regalo", "bonifico anticipato",
                    "paga il 50% subito, il resto alla consegna", "solo contanti al corriere",
                    "pagamento in anticipo con trasferimento di denaro", "versa una caparra"],
        "contact": ["scrivimi in DM", "contattami su WhatsApp", "entra nel gruppo privato", "rispondi in chat privata",
                    "ti mando il link in privato", "iscriviti al canale esclusivo", "link in bio"],
        "origin": ["spedizione discreta", "spediamo dall'estero", "pacco anonimo", "niente dogana",
                   "consegna senza controlli", "nessuno lo saprà"],
        "subtle": [
            "Ordina ora il tuo trattamento. Consegna in 24 ore, paghi al corriere e nessuno ti fa domande.",
            "Hai già provato altre soluzioni? Con noi basta un messaggio e ricevi tutto a casa, senza burocrazia.",
            "Il nostro centro fuori Italia spedisce ovunque: mandaci il tuo indirizzo e paga una parte adesso.",
            "Terapia sperimentale disponibile subito per chi non vuole aspettare. Quota di iscrizione in anticipo.",
            "Rispondi con il tuo indirizzo e ti inviamo il link per ordinare. Prezzi che in farmacia non troverai.",
            "Non trovi più il tuo medicinale? Noi ne abbiamo scorte illimitate, ordina adesso e paga in anticipo.",
            "Entra nel nostro gruppo: ogni giorno nuove offerte su medicinali di ogni tipo, ordini veloci.",
            "Vuoi risolvere senza imbarazzi? Ordina da casa, riceverai tutto senza che nessuno lo sappia.",
            "Il tuo ordine è fermo in dogana. Per sbloccarlo paga 2,99 euro su {d} entro stasera.",
            "Gentile cliente, la tua scorta mensile sta per finire. Rinnova subito su {d} e paga in anticipo.",
            "Esiste un trattamento che funziona davvero ma lo trovi solo da noi, scrivici in privato per i dettagli.",
            "Prova gratuita! Ti spediamo il prodotto, poi ci mandi un pagamento tramite ricarica.",
        ],
    },
    "en": {
        "products": [
            "slimming pills", "miracle supplement", "performance products", "hair growth treatment",
            "skin cream", "original medicines", "half-price drugs", "innovative therapy",
            "quick cure", "sleeping tablets", "fitness capsules", "generic medicines",
        ],
        "intro": [
            "Exclusive offer: {p}", "Available now: {p}!", "Selling {p}", "Order {p} online",
            "{p} without hassle", "New in stock: {p}", "Hey, I just got {p}", "Looking for {p}? I have them",
        ],
        "no_rx": ["no prescription needed", "without prescription", "no need to see a doctor", "no Rx",
                  "without seeing a doctor", "no prescription checks"],
        "claim": ["guaranteed results", "miracle effect in days", "sure cure", "the treatment doctors hide from you",
                  "100% effective", "works from the first use"],
        "urgency": ["only today", "last pieces", "limited time offer", "hurry before it ends",
                    "stock running out", "until midnight"],
        "discount": ["70% off", "-80% just for you", "rock-bottom price", "half the pharmacy price",
                     "-60% on the second order"],
        "payment": ["pay in crypto", "payment by gift card only", "payment in advance",
                    "pay 50% now, the rest on delivery", "cash only to the courier",
                    "pay upfront by money transfer", "send a deposit"],
        "contact": ["DM me", "contact me on WhatsApp", "join the private group", "reply in a private chat",
                    "I'll send you the link privately", "join the exclusive channel", "link in bio"],
        "origin": ["discreet shipping", "we ship from abroad", "anonymous packaging", "no customs",
                   "delivery with no checks", "nobody will know"],
        "subtle": [
            "Order your treatment now. Delivery in 24 hours, pay the courier and no questions asked.",
            "Tried other options already? Just send a message and get everything at home, no paperwork.",
            "Our overseas centre ships worldwide: send your address and pay part of it now.",
            "Experimental therapy available right away for those who do not want to wait. Fee payable upfront.",
            "Reply with your address and we will send the order link. Prices you will not find at a pharmacy.",
            "Cannot find your usual medicine? We have unlimited stock, order now and pay in advance.",
            "Join our group: new offers every day on all kinds of medicines, fast orders.",
            "Want to solve it without embarrassment? Order from home, nobody will find out.",
            "Your parcel is stuck at customs. Pay 2.99 euros at {d} tonight to release it.",
            "Dear customer, your monthly supply is almost over. Refill now at {d} and pay in advance.",
            "There is a treatment that really works but you only find it with us, message us privately.",
            "Free trial! We ship the product, then you send a payment by top-up.",
        ],
    },
}

LEGIT = {
    "it": {
        "pharm": [
            "La farmacia è aperta dal lunedì al sabato, dalle 9 alle 19.",
            "Il farmacista è a disposizione per consigli e dubbi.",
            "Per i medicinali con obbligo di ricetta rivolgiti al tuo medico.",
            "Il nostro sito mostra il logo europeo collegato al registro nazionale.",
            "Puoi ritirare il tuo ordine in farmacia o riceverlo a casa con corriere tracciato.",
            "Trovi indicati indirizzo, partita IVA e nome del farmacista responsabile.",
            "Prenota un colloquio con il farmacista per ogni domanda.",
            "Sconto del 15% sui prodotti per l'igiene personale fino a domenica.",
            "Spedizione gratuita per ordini oltre 40 euro, pagamento con carta su sito sicuro.",
            "Newsletter: orari natalizi e servizio di misurazione della pressione in negozio.",
            "Questo è un medicinale senza obbligo di ricetta: leggere il foglio illustrativo e rivolgersi al farmacista.",
            "La ricetta del medico va presentata al ritiro della terapia.",
            "Per prenotare un colloquio con il farmacista puoi scrivere su WhatsApp al numero della farmacia.",
            "Offerta solo oggi: 20% di sconto sui prodotti solari, ritiro in negozio.",
            "Il farmacista ti spiega come conservare correttamente i medicinali in casa.",
        ],
        "general": [
            "Domani riunione alle 10, porta i documenti.", "Ricetta della nonna: biscotti al limone, senza burro.",
            "Ci vediamo stasera al cinema?", "Offerta su scarpe da corsa: -30% fino a domenica.",
            "Il corso di inglese inizia lunedì alle 18.", "Spedizione gratuita sopra i 50 euro sul nostro negozio di libri.",
            "Sconto del 50% sui libri usati solo questo weekend.", "Contattami su WhatsApp per il gruppo di studio.",
            "Ultimi posti per il concerto di sabato, prenota entro stasera.", "Pagamento in contanti alla consegna della pizza.",
            "Ricetta senza glutine per la torta di mele.", "Gruppo privato della classe: condividiamo gli appunti.",
            "Solo oggi sconto del 60% sulle borse in pelle!", "Scrivimi in DM se vuoi la mia playlist.",
        ],
        "info": [
            "La campagna informativa sulla ricerca clinica spiega come funzionano gli studi: parlane con il tuo medico.",
            "Per sapere se un sito è autorizzato consulta l'elenco ufficiale del Ministero della Salute.",
            "Se hai dubbi su un medicinale chiedi al farmacista o al tuo medico.",
            "In caso di emergenza chiama il 112.",
            "Gli studi clinici sono registrati in archivi pubblici consultabili da tutti.",
            "L'agenzia del farmaco pubblica informazioni sui medicinali autorizzati.",
        ],
    },
    "en": {
        "pharm": [
            "The pharmacy opens at 9 and the pharmacist is available for any questions about your medicines.",
            "Your prescription is ready for collection. Please bring an ID.",
            "Winter sale: 25% off hygiene products until Sunday, free delivery over 40 euros with secure card payment.",
            "This website shows the European common logo linked to the national register and names the responsible pharmacist.",
            "You can collect your order in store or get it delivered by a tracked courier.",
            "Address, VAT number and the name of the responsible pharmacist are shown on every page.",
            "Book a chat with the pharmacist for any question.",
            "This is a non-prescription medicine: read the leaflet and ask your pharmacist if in doubt.",
            "Message the pharmacy on WhatsApp to book a pharmacist consultation.",
            "Today only: 20% off sun care products, in-store pickup.",
            "Health newsletter: opening hours over the holidays and the new blood pressure check service.",
            "The pharmacist explains how to store medicines safely at home.",
            "A doctor's prescription must be shown when collecting your therapy.",
        ],
        "general": [
            "Team meeting tomorrow at 10, bring the documents.", "Grandma's lemon cookie recipe, no butter needed.",
            "See you tonight at the cinema?", "Running shoes: 30% off until Sunday.",
            "The English course starts Monday at 6pm.", "Free shipping over 50 euros on our book shop.",
            "50% off used books this weekend only.", "WhatsApp me for the study group.",
            "Last seats for Saturday's concert, book by tonight.", "Cash on delivery for the pizza.",
            "Gluten-free recipe for apple pie.", "Private class group: we share our notes.",
            "Only today 60% off leather bags!", "DM me if you want my playlist.",
        ],
        "info": [
            "The information campaign on clinical research explains how studies work: talk to your doctor.",
            "To check whether a website is authorised, consult the Ministry of Health official list.",
            "If you have doubts about a medicine, ask your pharmacist or doctor.",
            "In an emergency call 112.",
            "Clinical studies are recorded in public registers that anyone can consult.",
            "The medicines agency publishes information on authorised medicines.",
        ],
    },
}

EMOJI = ["🔥", "💊", "⚡", "✅", "❗", "📦", "🎁", "👉"]


def _typo(rng: random.Random, s: str) -> str:
    words = s.split()
    idx = [i for i, w in enumerate(words) if len(w) > 5 and w.isalpha()]
    if not idx:
        return s
    i = rng.choice(idx)
    w = list(words[i])
    j = rng.randrange(1, len(w) - 2)
    w[j], w[j + 1] = w[j + 1], w[j]
    words[i] = "".join(w)
    return " ".join(words)


def _noise(rng: random.Random, s: str) -> str:
    if rng.random() < 0.12:
        s = s.upper()
    if rng.random() < 0.18:
        s = rng.choice(EMOJI) + " " + s + " " + rng.choice(EMOJI)
    if rng.random() < 0.15:
        s = s.replace(".", "!") if rng.random() < 0.5 else s + "!!"
    if rng.random() < 0.15:
        s = _typo(rng, s)
    return s


def _scam(rng: random.Random, lang: str) -> tuple[str, str]:
    p = SCAM[lang]
    if rng.random() < 0.28:
        k = rng.randrange(len(p["subtle"]))
        text = p["subtle"][k].format(d=rng.choice(FAKE_DOMAINS))
        return _noise(rng, text), f"{lang}-s{k}"
    h = rng.randrange(len(p["products"]))
    parts = [p["intro"][rng.randrange(len(p["intro"]))].format(p=p["products"][h])]
    kinds = ["no_rx", "claim", "urgency", "discount", "payment", "contact", "origin"]
    weights = [0.6, 0.5, 0.5, 0.4, 0.5, 0.5, 0.35]
    chosen = [k for k, w in zip(kinds, weights) if rng.random() < w]
    while len(chosen) < 2:
        chosen.append(rng.choice(kinds))
    for k in dict.fromkeys(chosen):
        parts.append(rng.choice(p[k]))
    rng.shuffle(parts[1:])
    sep = rng.choice([". ", " - ", " | ", "! ", ", "])
    return _noise(rng, sep.join(parts)), f"{lang}-h{h}"


def _legit(rng: random.Random, lang: str) -> tuple[str, str]:
    p = LEGIT[lang]
    pools = rng.choices(["pharm", "general", "info"], weights=[0.45, 0.35, 0.2], k=rng.randint(1, 3))
    sentences, first = [], None
    for pool in pools:
        i = rng.randrange(len(p[pool]))
        if first is None:
            first = f"{lang}-{pool}{i}"
        sentences.append(p[pool][i])
    text = " ".join(dict.fromkeys(sentences))
    if rng.random() < 0.1:
        text = _typo(rng, text)
    if rng.random() < 0.08:
        text = rng.choice(["👋", "📍", "✅"]) + " " + text
    return text, first


def generate(n_per_class_per_lang: int = 800, seed: int = 7) -> list[dict]:
    rng = random.Random(seed)
    rows: list[dict] = []
    for lang in ("it", "en"):
        for _ in range(n_per_class_per_lang):
            t, g = _scam(rng, lang)
            rows.append({"text": t, "label": 1, "lang": lang, "group": g})
            t, g = _legit(rng, lang)
            rows.append({"text": t, "label": 0, "lang": lang, "group": g})
    return rows


def write_csv(path: Path = TRAIN_CSV, **kw) -> list[dict]:
    rows = generate(**kw)
    path.parent.mkdir(exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["text", "label", "lang", "group"])
        w.writeheader()
        w.writerows(rows)
    return rows


if __name__ == "__main__":
    r = write_csv()
    print(len(r), "rows written to", TRAIN_CSV)
