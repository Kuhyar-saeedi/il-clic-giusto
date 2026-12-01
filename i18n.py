"""All user-facing text, Italian (default) and English."""

MINISTRY_URL = "https://www.salute.gov.it/new/it/tema/farmacie/autorizzazione-alla-vendita-line/"
AIFA_URL = "https://www.aifa.gov.it/it/web/guest/contrasto-al-crimine-farmaceutico"

TEXT = {
    "it": {
        "lang_label": "Lingua / Language",
        "title": "Farmaci online: controlla prima di comprare",
        "subtitle": "Tre passi semplici per riconoscere i canali autorizzati e i segnali d'allarme.",
        "tab_seller": "1 · Verifica un venditore",
        "tab_offer": "2 · Controlla un'offerta",
        "tab_quiz": "3 · Riconosci il falso",
        "sidebar_disclaimer": (
            "**Strumento informativo.** Non dà consigli medici, non suggerisce né confronta farmaci "
            "e non sostituisce medico o farmacista. In caso di dubbio chiedi al tuo farmacista o al medico. "
            "In emergenza chiama il **112**."
        ),
        "sidebar_official": "Fonti ufficiali",
        "link_ministry": "Ministero della Salute – vendita online autorizzata",
        "link_aifa": "AIFA – contrasto al crimine farmaceutico",
        "demo_note": "I dati di questa demo sono **simulati**: nessun sito reale viene giudicato.",
        # tab 1
        "seller_help": "Scrivi il nome o l'indirizzo del sito (usa un esempio qui sotto per la demo).",
        "seller_input": "Nome o indirizzo del sito",
        "seller_examples": "Esempi della demo",
        "seller_listed_ex": "Presenti nell'elenco di esempio",
        "seller_unlisted_ex": "Non presenti (simulati)",
        "seller_found": "Presente nell'elenco di esempio: {name} ({region})",
        "seller_found_more": (
            "Nella verifica reale controlla sempre l'elenco ufficiale del Ministero e che il sito mostri il "
            "logo comune europeo collegato al registro nazionale."
        ),
        "seller_not_found": "Non risulta nell'elenco: non acquistare finché non lo verifichi sulla fonte ufficiale.",
        "seller_checklist_title": "Prima di comprare, controlla sempre",
        "seller_checklist": [
            "Il sito compare nell'elenco ufficiale del Ministero della Salute.",
            "Mostra il logo comune europeo e, cliccandolo, si apre il registro nazionale.",
            "Indica chiaramente farmacia o parafarmacia, indirizzo e farmacista responsabile.",
            "Vende online solo medicinali senza obbligo di ricetta (SOP), da siti autorizzati.",
            "Hai un dubbio? Chiedi al tuo farmacista o al medico prima di acquistare.",
        ],
        # tab 2
        "offer_help": "Incolla il testo di un annuncio, di un messaggio o di un post sui social.",
        "offer_input": "Testo dell'offerta",
        "offer_example_btn": "Prova con un esempio simulato",
        "offer_example_text": (
            "OFFERTA LAMPO solo oggi! Pillole miracolose senza ricetta, -70%. "
            "Scrivimi in DM, pagamento in crypto, spedizione discreta."
        ),
        "offer_button": "Analizza",
        "offer_none": (
            "Nessun segnale d'allarme trovato. Attenzione: questo **non** significa che sia sicuro. "
            "Verifica sempre il venditore sull'elenco ufficiale."
        ),
        "offer_caution": "Attenzione: ci sono segnali d'allarme. Verifica il venditore sull'elenco ufficiale prima di procedere.",
        "offer_high": "Rischio alto: più segnali d'allarme. Non procedere e verifica sulla fonte ufficiale o chiedi al farmacista.",
        "offer_found": "Segnali trovati",
        "offer_empty": "Incolla prima un testo da analizzare.",
        "flags": {
            "no_prescription": ("Senza ricetta", "Si propone di ottenere farmaci senza la ricetta che servirebbe: è un segnale molto forte."),
            "miracle_claims": ("Promesse miracolose", "Nessun trattamento è garantito al 100%: le promesse di guarigione sicura sono un campanello d'allarme."),
            "urgency": ("Fretta", "Ti spingono a decidere subito per non lasciarti il tempo di controllare."),
            "risky_payment": ("Pagamento rischioso", "Cripto, carte regalo o pagamenti anticipati non sono tracciabili né recuperabili."),
            "private_channel": ("Contatto privato", "Un venditore autorizzato non lavora via messaggi privati o chat."),
            "hidden_origin": ("Origine nascosta", "Spedizioni 'discrete' o dall'estero rendono impossibile controllare chi vende."),
            "big_discount": ("Sconto fuori dal normale", "Uno sconto molto alto è tipico delle truffe (il tool non confronta prezzi)."),
        },
        "levels": {"none": "Nessun segnale", "caution": "Attenzione", "high": "Rischio alto"},
        # tab 3
        "quiz_help": "Annunci simulati. Per ciascuno, scegli se ti fideresti o no.",
        "quiz_trust": "Mi fiderei (sembra autorizzato)",
        "quiz_dont": "Non mi fiderei (segnali d'allarme)",
        "quiz_submit": "Controlla le risposte",
        "quiz_score": "Hai risposto correttamente a {score} su {total}.",
        "quiz_right": "Corretto",
        "quiz_wrong": "Non proprio",
        "quiz_answer_all": "Rispondi a tutte le domande.",
    },
    "en": {
        "lang_label": "Lingua / Language",
        "title": "Medicines online: check before you buy",
        "subtitle": "Three simple steps to recognise authorised channels and warning signs.",
        "tab_seller": "1 · Check a seller",
        "tab_offer": "2 · Check an offer",
        "tab_quiz": "3 · Spot the fake",
        "sidebar_disclaimer": (
            "**Information tool.** It gives no medical advice, does not suggest or compare medicines and "
            "does not replace your doctor or pharmacist. If in doubt, ask your pharmacist or doctor. "
            "In an emergency call **112**."
        ),
        "sidebar_official": "Official sources",
        "link_ministry": "Ministry of Health – authorised online sale",
        "link_aifa": "AIFA – fighting pharmaceutical crime",
        "demo_note": "Data in this demo is **simulated**: no real website is judged.",
        "seller_help": "Enter the site name or address (use a demo example below).",
        "seller_input": "Site name or address",
        "seller_examples": "Demo examples",
        "seller_listed_ex": "Listed in the sample registry",
        "seller_unlisted_ex": "Not listed (simulated)",
        "seller_found": "Listed in the sample registry: {name} ({region})",
        "seller_found_more": (
            "In a real check, always verify the Ministry's official list and that the site shows the common "
            "European logo linking to the national register."
        ),
        "seller_not_found": "Not found in the registry: do not buy until you verify it on the official source.",
        "seller_checklist_title": "Before buying, always check",
        "seller_checklist": [
            "The site appears in the Ministry of Health's official list.",
            "It shows the common European logo, and clicking it opens the national register.",
            "It clearly states pharmacy or parapharmacy, address and responsible pharmacist.",
            "It sells online only non-prescription medicines (SOP), from authorised sites.",
            "In doubt? Ask your pharmacist or doctor before buying.",
        ],
        "offer_help": "Paste the text of an ad, a message or a social post.",
        "offer_input": "Offer text",
        "offer_example_btn": "Try a simulated example",
        "offer_example_text": (
            "FLASH SALE only today! Miracle pills without prescription, -70%. "
            "DM me, pay in crypto, discreet shipping."
        ),
        "offer_button": "Analyse",
        "offer_none": (
            "No warning signs found. Note: this does **not** mean it is safe. "
            "Always verify the seller on the official list."
        ),
        "offer_caution": "Caution: there are warning signs. Verify the seller on the official list before going on.",
        "offer_high": "High risk: several warning signs. Do not proceed; check the official source or ask your pharmacist.",
        "offer_found": "Signs found",
        "offer_empty": "Paste some text to analyse first.",
        "flags": {
            "no_prescription": ("No prescription", "Offers to get medicines without the prescription that would be needed: a very strong sign."),
            "miracle_claims": ("Miracle claims", "No treatment is 100% guaranteed: promises of a sure cure are a red flag."),
            "urgency": ("Pressure to hurry", "They push you to decide now so you have no time to check."),
            "risky_payment": ("Risky payment", "Crypto, gift cards or advance payments are untraceable and unrecoverable."),
            "private_channel": ("Private contact", "An authorised seller does not work through private messages or chats."),
            "hidden_origin": ("Hidden origin", "'Discreet' or overseas shipping makes it impossible to check who is selling."),
            "big_discount": ("Unusually large discount", "Very large discounts are typical of scams (the tool does not compare prices)."),
        },
        "levels": {"none": "No signs", "caution": "Caution", "high": "High risk"},
        "quiz_help": "Simulated listings. For each one, choose whether you would trust it.",
        "quiz_trust": "I would trust it (looks authorised)",
        "quiz_dont": "I would not trust it (warning signs)",
        "quiz_submit": "Check my answers",
        "quiz_score": "You got {score} out of {total} right.",
        "quiz_right": "Correct",
        "quiz_wrong": "Not quite",
        "quiz_answer_all": "Please answer every question.",
    },
}
