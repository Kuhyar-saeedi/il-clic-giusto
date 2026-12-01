"""Simulated listings for the 'Spot the fake' game. All shops and sites are invented."""

# trustworthy=True means the listing shows the signs of an authorised channel.
ITEMS = [
    {
        "id": "q1",
        "trustworthy": False,
        "it": "OFFERTA LAMPO solo oggi! Pillole dimagranti senza ricetta, -70%. Scrivimi in DM, pagamento in crypto.",
        "en": "FLASH SALE only today! Slimming pills without prescription, -70%. DM me, pay in crypto.",
        "why_it": "Senza ricetta, fretta, sconto enorme, contatto privato e pagamento in cripto: troppi segnali d'allarme.",
        "why_en": "No prescription, rush, huge discount, private contact and crypto payment: far too many warning signs.",
    },
    {
        "id": "q2",
        "trustworthy": True,
        "it": (
            "Farmacia Esempio Alfa (farmaciaesempio-alfa.example): compare nell'elenco ufficiale, mostra il logo "
            "comune europeo collegato al registro nazionale, indica il farmacista responsabile e vende online "
            "solo prodotti senza obbligo di ricetta."
        ),
        "en": (
            "Farmacia Esempio Alfa (farmaciaesempio-alfa.example): appears in the official list, shows the common "
            "European logo linked to the national register, names the responsible pharmacist and sells online "
            "only non-prescription products."
        ),
        "why_it": "Ha tutti i segnali di un canale autorizzato. In ogni caso verifica sempre sull'elenco ufficiale.",
        "why_en": "It has all the signs of an authorised channel. Still, always verify on the official list.",
    },
    {
        "id": "q3",
        "trustworthy": False,
        "it": "Cura miracolosa garantita al 100% in 3 giorni. Spedizione discreta dall'estero, niente domande.",
        "en": "Miracle cure 100% guaranteed in 3 days. Discreet overseas shipping, no questions asked.",
        "why_it": "Nessuna cura è garantita; la spedizione 'discreta' dall'estero nasconde chi vende.",
        "why_en": "No cure is guaranteed; 'discreet' overseas shipping hides who is selling.",
    },
    {
        "id": "q4",
        "trustworthy": True,
        "it": (
            "Parafarmacia Demo Beta: indirizzo fisico e farmacista responsabile indicati, presente nell'elenco "
            "ufficiale, offre un colloquio con il farmacista per ogni dubbio."
        ),
        "en": (
            "Parafarmacia Demo Beta: physical address and responsible pharmacist shown, listed in the official "
            "register, offers a chat with the pharmacist for any question."
        ),
        "why_it": "Trasparenza su chi vende, presenza nell'elenco e accesso al farmacista: buoni segnali.",
        "why_en": "Transparency about the seller, official listing and pharmacist access: good signs.",
    },
    {
        "id": "q5",
        "trustworthy": False,
        "it": "Ultime scorte! Contattami su messaggistica privata. Pagamento solo con carta regalo, poi ti spedisco.",
        "en": "Last stock! Contact me on a private messaging app. Payment only by gift card, then I ship.",
        "why_it": "Fretta, contatto privato e pagamento anticipato con carta regalo: tipico delle truffe.",
        "why_en": "Pressure, private contact and advance gift-card payment: typical of scams.",
    },
    {
        "id": "q6",
        "trustworthy": False,
        "it": "Sito senza indirizzo né farmacista indicato, non compare in nessun elenco, ma 'tutto originale e garantito'.",
        "en": "Site with no address or pharmacist named, not in any list, but 'all original and guaranteed'.",
        "why_it": "Non si capisce chi vende e non è verificabile: le promesse non sostituiscono l'elenco ufficiale.",
        "why_en": "You cannot tell who is selling and it cannot be verified: promises do not replace the official list.",
    },
]
