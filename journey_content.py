"""Ultimo Miglio (Challenge 01) – bilingual content.

Design rules: process, not disease. Nothing here asks for or stores health data.
Statements about rights/benefits are deliberately general ("ask whether...") because rules vary by
Region and case: the app always sends people to the care team, the ASL/URP or a patronato to confirm.
Never suggests a medicine and never replaces a doctor.
"""
from __future__ import annotations

STAGES = ["explore", "start", "ongoing"]
STAGE = {
    "explore": {"icon": "🔭", "name": {"it": "Sto cercando opzioni", "en": "I'm exploring options"},
                "extra": {"it": "Chiedi al medico se esistono studi clinici adatti alla tua situazione e dove si svolgono: sono informazioni pubbliche, ma solo lui può dire se fanno al caso tuo.",
                          "en": "Ask your doctor whether clinical studies may be suitable and where they take place: the information is public, but only they can say if it fits your case."}},
    "start": {"icon": "🚦", "name": {"it": "Sto per iniziare", "en": "I'm about to start"},
              "extra": {"it": "Chiedi un colloquio per capire tappe, tempi e referenti: chi chiamare, dove andare, quali documenti portare al primo appuntamento.",
                        "en": "Ask for a conversation about the steps, timing and contacts: who to call, where to go, which documents to bring to the first appointment."}},
    "ongoing": {"icon": "🔁", "name": {"it": "Sono in cura da tempo", "en": "I've been in treatment for a while"},
                "extra": {"it": "Chiedi un riesame periodico del percorso: che cosa si può semplificare, ridurre o fare più vicino a casa?",
                          "en": "Ask for a periodic review of the path: what can be simplified, reduced or done closer to home?"}},
}

# who can help (ids used in BURDEN[..]["ask"])
WHO = {
    "team": {"q": "ospedale", "icon": "🏥", "it": "Il centro di cura", "en": "The care centre"},
    "gp": {"q": "medico di famiglia", "icon": "🩺", "it": "Il medico di famiglia", "en": "The family doctor"},
    "urp": {"q": "URP ASL", "icon": "🏛️", "it": "L'URP della ASL", "en": "The ASL's URP office"},
    "pharm": {"q": "farmacia", "icon": "💊", "it": "Il farmacista", "en": "The pharmacist"},
    "patronato": {"q": "patronato CAF", "icon": "📎", "it": "Un patronato o CAF", "en": "A patronato or CAF"},
    "assoc": {"q": "associazione pazienti", "icon": "🤝", "it": "Un'associazione di pazienti", "en": "A patient association"},
}

BURDENS = ["understand", "docs", "cost", "travel", "plan", "support"]
BURDEN = {
    "understand": {
        "icon": "💡", "station": 0,
        "name": {"it": "Capire le informazioni", "en": "Understanding the information"},
        "why": {"it": "Parole difficili e informazioni ovunque: è facile sentirsi persi o fidarsi della fonte sbagliata.",
                "en": "Hard words and information everywhere: it is easy to feel lost or to trust the wrong source."},
        "steps": {"it": ["Prima della visita scrivi 3 domande; durante, chiedi di ripetere con parole semplici e fai prendere appunti a chi ti accompagna.",
                         "Usa solo fonti ufficiali: AIFA, Ministero della Salute, registri pubblici degli studi, associazioni di pazienti riconosciute.",
                         "Chiedi un foglio riassuntivo: situazione in parole semplici, terapia, prossimi controlli e a chi telefonare."],
                  "en": ["Write 3 questions before the visit; during it, ask them to repeat in simple words and let your companion take notes.",
                         "Use official sources only: AIFA, the Ministry of Health, public study registers, recognised patient associations.",
                         "Ask for a summary sheet: the situation in plain words, the treatment, next check-ups and who to call."]},
        "ask": ["team", "assoc", "pharm"],
        "q": {"it": "Può spiegarmi con parole semplici qual è il prossimo passo e perché?",
              "en": "Could you explain in simple words what the next step is and why?"},
        "bring": {"it": "Un blocco per gli appunti o il telefono per registrare (se il centro è d'accordo)",
                  "en": "A notepad or your phone to record (if the centre agrees)"},
    },
    "docs": {
        "icon": "📄", "station": 2,
        "name": {"it": "Documenti e burocrazia", "en": "Paperwork and bureaucracy"},
        "why": {"it": "Piani terapeutici, impegnative, rinnovi e certificati si moltiplicano e ognuno ha la sua scadenza.",
                "en": "Treatment plans, referrals, renewals and certificates pile up, each with its own deadline."},
        "steps": {"it": ["Crea una cartellina unica (carta o foto sul telefono) con tessera sanitaria, eventuali esenzioni, piano terapeutico, referti e elenco farmaci.",
                         "Chiedi al centro quali documenti scadono e quando; metti ogni scadenza in calendario con un promemoria 30 giorni prima.",
                         "Chiedi se ricette e rinnovi possono essere gestiti a distanza o dal medico di famiglia, e se hai attivato il Fascicolo Sanitario Elettronico. Se assisti qualcuno, chiedi come delegare una persona di fiducia."],
                  "en": ["Create one folder (paper or phone photos) with health card, any exemptions, treatment plan, reports and medicine list.",
                         "Ask the centre which documents expire and when; put each deadline in your calendar with a reminder 30 days before.",
                         "Ask whether prescriptions and renewals can be handled remotely or by your family doctor, and whether your electronic health record (FSE) is active. If you care for someone, ask how to delegate a trusted person."]},
        "ask": ["team", "gp", "urp"],
        "q": {"it": "Quali documenti scadono nei prossimi mesi e come si rinnovano?",
              "en": "Which documents expire in the coming months and how are they renewed?"},
        "bring": {"it": "Cartellina documenti con tessera sanitaria ed esenzioni",
                  "en": "Document folder with health card and exemptions"},
    },
    "cost": {
        "icon": "💶", "station": 2,
        "name": {"it": "Costi e spese", "en": "Costs and expenses"},
        "why": {"it": "Ticket, spostamenti, giorni di lavoro persi e prestazioni non coperte possono pesare sul bilancio familiare.",
                "en": "Co-payments, travel, lost working days and uncovered services can weigh on the family budget."},
        "steps": {"it": ["Chiedi alla ASL se hai diritto a esenzioni dal ticket (per patologia, reddito o invalidità) e quali documenti servono.",
                         "Chiedi se la terapia può essere ritirata in una farmacia vicina a casa invece che in ospedale: in alcune Regioni esiste la distribuzione per conto, con meno viaggi e meno spese.",
                         "Conserva scontrini e ricevute sanitarie: molte spese possono essere detraibili. Chiedi a un CAF o a un patronato."],
                  "en": ["Ask your ASL whether you are entitled to co-payment exemptions (by condition, income or disability) and which documents are needed.",
                         "Ask whether treatment can be collected at a pharmacy near home instead of the hospital: some Regions offer this, with fewer trips and lower costs.",
                         "Keep receipts for health expenses: many can be tax-deductible. Ask a CAF or patronato."]},
        "ask": ["gp", "urp", "patronato"],
        "q": {"it": "Quali costi sono coperti e per quali posso chiedere un'esenzione o un aiuto?",
              "en": "Which costs are covered and for which can I ask for an exemption or help?"},
        "bring": {"it": "Ricevute e scontrini sanitari raccolti in una busta",
                  "en": "Health receipts collected in one envelope"},
    },
    "travel": {
        "icon": "🚆", "station": 3,
        "name": {"it": "Distanza e viaggi", "en": "Distance and travel"},
        "why": {"it": "Il centro giusto può essere lontano: viaggi, giorni di lavoro persi e organizzazione di chi accompagna.",
                "en": "The right centre may be far away: trips, lost workdays and logistics for whoever accompanies you."},
        "steps": {"it": ["Chiedi se alcuni controlli possono essere fatti in televisita, vicino a casa o dal medico di famiglia.",
                         "Chiedi alla segreteria del centro di raggruppare visite ed esami nello stesso giorno, quando possibile.",
                         "Chiedi all'URP o a un'associazione di pazienti se nella tua Regione esistono rimborsi di viaggio, ospitalità vicino al centro o trasporto sanitario."],
                  "en": ["Ask whether some check-ups can be done by video, near home or by your family doctor.",
                         "Ask the centre's office to group visits and tests on the same day whenever possible.",
                         "Ask the URP or a patient association whether your Region offers travel refunds, lodging near the centre or medical transport."]},
        "ask": ["team", "urp", "assoc"],
        "q": {"it": "Quali controlli si possono fare vicino a casa o a distanza?",
              "en": "Which check-ups can be done near home or remotely?"},
        "bring": {"it": "Orari e indirizzi dei prossimi appuntamenti in un unico foglio",
                  "en": "Times and addresses of upcoming appointments on one sheet"},
    },
    "plan": {
        "icon": "🗓️", "station": 3,
        "name": {"it": "Organizzare visite e terapie", "en": "Organising visits and therapies"},
        "why": {"it": "Visite, esami, terapie e ritiri vanno incastrati con lavoro, scuola e famiglia.",
                "en": "Visits, tests, treatments and pick-ups have to fit around work, school and family."},
        "steps": {"it": ["Chiedi un calendario unico dei prossimi mesi (visite, esami, ritiri) e tienilo sul telefono e stampato.",
                         "Scegli due referenti: una persona del centro da chiamare e una persona di famiglia che coordina.",
                         "Prepara un piano B: chi ti accompagna se qualcuno non può, e chiedi al medico come comportarti in caso di imprevisto."],
                  "en": ["Ask for a single calendar of the next months (visits, tests, pick-ups) and keep it on your phone and on paper.",
                         "Choose two contacts: someone at the centre to call, and a family member who coordinates.",
                         "Prepare a plan B: who accompanies you if someone cannot, and ask your doctor what to do if something unexpected happens."]},
        "ask": ["team", "gp", "pharm"],
        "q": {"it": "Chi posso chiamare per cambiare un appuntamento o per un dubbio urgente?",
              "en": "Who can I call to change an appointment or for an urgent question?"},
        "bring": {"it": "Calendario dei prossimi appuntamenti",
                  "en": "Calendar of upcoming appointments"},
    },
    "support": {
        "icon": "🫶", "station": 4,
        "name": {"it": "Sentirsi sostenuti", "en": "Feeling supported"},
        "why": {"it": "Un percorso lungo stanca anche emotivamente: non devi farcela da solo.",
                "en": "A long path is tiring emotionally too: you do not have to do it alone."},
        "steps": {"it": ["Chiedi al centro se c'è uno psicologo o un servizio di supporto per pazienti e famiglie.",
                         "Cerca un'associazione di pazienti riconosciuta per la tua situazione: offre ascolto, informazioni e a volte aiuto pratico.",
                         "Condividi questo piano con una persona di fiducia e decidete insieme chi fa cosa."],
                  "en": ["Ask the centre whether a psychologist or support service exists for patients and families.",
                         "Look for a recognised patient association for your situation: it offers listening, information and sometimes practical help.",
                         "Share this plan with someone you trust and decide together who does what."]},
        "ask": ["team", "assoc", "gp"],
        "q": {"it": "Esiste un servizio di supporto per me e per la mia famiglia?",
              "en": "Is there a support service for me and my family?"},
        "bring": {"it": "Il nome di una persona di fiducia che ti accompagni",
                  "en": "The name of a trusted person to accompany you"},
    },
}

# journey stations for the map
STATIONS = [
    {"icon": "🔬", "name": {"it": "Ricerca", "en": "Research"}, "sub": {"it": "Studi clinici", "en": "Clinical studies"}},
    {"icon": "✅", "name": {"it": "Approvazione", "en": "Approval"}, "sub": {"it": "EMA → AIFA", "en": "EMA → AIFA"}},
    {"icon": "🏛️", "name": {"it": "Regione", "en": "Region"}, "sub": {"it": "ASL e accesso", "en": "ASL and access"}},
    {"icon": "🏥", "name": {"it": "Centro e farmacia", "en": "Centre and pharmacy"}, "sub": {"it": "Cura e ritiro", "en": "Care and pick-up"}},
    {"icon": "🏠", "name": {"it": "Casa", "en": "Home"}, "sub": {"it": "Vita di ogni giorno", "en": "Everyday life"}},
]

AUDIENCES = ["young", "adult", "senior", "family"]
AUD = {
    "young": {"icon": "🎧", "scale": 100, "read": False, "name": {"it": "Giovani", "en": "Young people"}},
    "adult": {"icon": "🧑‍💼", "scale": 100, "read": False, "name": {"it": "Adulti", "en": "Adults"}},
    "senior": {"icon": "🧓", "scale": 130, "read": True, "name": {"it": "Over 65", "en": "Over 65"}},
    "family": {"icon": "👨‍👩‍👧", "scale": 115, "read": False, "name": {"it": "Famiglie e caregiver", "en": "Families and carers"}},
}

# audience-specific tone and tips
JAUD = {
    "young": {
        "tag": {"it": "Hai il diritto di capire e di decidere insieme al team.", "en": "You have the right to understand and to decide together with the team."},
        "tips": {"it": ["Chiedi che le spiegazioni siano rivolte anche a te, non solo a chi ti accompagna.",
                        "Chiedi lettere o certificati per scuola o università quando le visite ti fanno saltare le lezioni.",
                        "Se passi dai servizi pediatrici a quelli per adulti, chiedi al centro come organizzare il passaggio."],
                 "en": ["Ask for explanations to be addressed to you too, not only to whoever accompanies you.",
                        "Ask for letters or certificates for school or university when visits make you miss classes.",
                        "If you are moving from paediatric to adult services, ask the centre how the transition will work."]},
    },
    "adult": {
        "tag": {"it": "Poco tempo e tanti impegni: semplifichiamo il percorso.", "en": "Little time and many commitments: let's simplify the path."},
        "tips": {"it": ["Chiedi se visite e ritiri possono essere fissati in orari compatibili con il lavoro.",
                        "Verifica con datore di lavoro o patronato quali permessi e flessibilità ti spettano.",
                        "Tieni traccia delle spese sanitarie: alcune possono essere detraibili. Chiedi a un CAF."],
                 "en": ["Ask whether visits and pick-ups can be scheduled at times that fit your work.",
                        "Check with your employer or a patronato which leave and flexibility you are entitled to.",
                        "Keep track of health expenses: some may be tax-deductible. Ask a CAF."]},
    },
    "senior": {
        "tag": {"it": "Con calma: ogni domanda è una buona domanda.", "en": "Take your time: every question is a good question."},
        "tips": {"it": ["Porta un familiare o una persona di fiducia alle visite importanti.",
                        "Tieni un elenco aggiornato di tutti i farmaci che prendi, anche quelli da banco, e mostralo a ogni visita.",
                        "Chiedi se i farmaci possono essere ritirati in una farmacia vicina o consegnati a casa."],
                 "en": ["Bring a relative or trusted person to important visits.",
                        "Keep an up-to-date list of every medicine you take, including over-the-counter ones, and show it at every visit.",
                        "Ask whether medicines can be collected at a nearby pharmacy or delivered at home."]},
    },
    "family": {
        "tag": {"it": "Per chi si prende cura di un figlio, di un genitore o di un nonno.", "en": "For those caring for a child, a parent or a grandparent."},
        "tips": {"it": ["Per un bambino: spiegate la visita con parole e giochi, e chiedete se c'è uno specialista che aiuta i più piccoli.",
                        "Se assistete un genitore: informatevi su permessi e agevolazioni per chi assiste (ad esempio la Legge 104).",
                        "Prendetevi cura di chi cura: chiedete un supporto anche per voi."],
                 "en": ["For a child: explain the visit with words and play, and ask whether a specialist helps young children.",
                        "If you care for a parent: look into leave and benefits for carers (for example Law 104).",
                        "Look after those who care: ask for support for yourselves too."]},
    },
}

# ----------------------------------------------------------------------------- clinical studies in plain words
PHASES = {
    "EARLY_PHASE1": {"it": "Primissimi test: si controlla la sicurezza su pochi partecipanti.", "en": "Very first tests: safety is checked on a few participants."},
    "PHASE1": {"it": "Fase 1: primi test di sicurezza su pochi partecipanti.", "en": "Phase 1: first safety tests with a few participants."},
    "PHASE2": {"it": "Fase 2: si osserva se funziona e quale dose è adatta.", "en": "Phase 2: researchers look at whether it works and which dose is suitable."},
    "PHASE3": {"it": "Fase 3: confronto su molte persone con la cura già in uso.", "en": "Phase 3: comparison with the current care in many people."},
    "PHASE4": {"it": "Fase 4: dopo l'approvazione, si osservano gli effetti nel tempo.", "en": "Phase 4: after approval, effects are followed over time."},
    "NA": {"it": "Fase non indicata (di solito studi non su farmaci).", "en": "No phase given (usually studies that are not about medicines)."},
}
PATH = [
    {"icon": "1️⃣", "t": {"it": "Fase 1", "en": "Phase 1"}, "d": {"it": "Primi test di sicurezza, pochi partecipanti.", "en": "First safety tests, few participants."}},
    {"icon": "2️⃣", "t": {"it": "Fase 2", "en": "Phase 2"}, "d": {"it": "Funziona? Quale dose? Un gruppo più ampio.", "en": "Does it work? Which dose? A larger group."}},
    {"icon": "3️⃣", "t": {"it": "Fase 3", "en": "Phase 3"}, "d": {"it": "Confronto con la cura già in uso su molte persone.", "en": "Comparison with current care in many people."}},
    {"icon": "✅", "t": {"it": "Approvazione", "en": "Approval"}, "d": {"it": "Le autorità (EMA, poi AIFA) valutano dati e sicurezza.", "en": "Authorities (EMA, then AIFA) review data and safety."}},
    {"icon": "4️⃣", "t": {"it": "Dopo", "en": "After"}, "d": {"it": "Si continua a monitorare e si decide l'accesso Regione per Regione.", "en": "Monitoring continues and access is decided Region by Region."}},
]
RIGHTS = {
    "it": ["Partecipare è sempre volontario: puoi dire di no.",
           "Prima di decidere ricevi spiegazioni scritte e hai il tempo di farti tutte le domande.",
           "Puoi ritirarti in qualsiasi momento, senza perdere le cure a cui hai diritto.",
           "Il tuo medico resta il tuo punto di riferimento.",
           "Chiedi allo staff dello studio che cosa è coperto, comprese eventuali spese di viaggio: di solito ciò che è previsto dallo studio non è a tuo carico."],
    "en": ["Taking part is always voluntary: you can say no.",
           "Before deciding you receive written explanations and time to ask every question.",
           "You can withdraw at any time without losing the care you are entitled to.",
           "Your doctor remains your point of reference.",
           "Ask the study staff what is covered, including any travel costs: what the study requires is usually not charged to you."],
}
MYTHS = [
    {"m": {"it": "«Partecipare a uno studio vuol dire fare da cavia.»", "en": "“Joining a study means being a guinea pig.”"},
     "f": {"it": "Gli studi sono regolati, approvati da comitati etici e i partecipanti hanno diritti precisi.", "en": "Studies are regulated and approved by ethics committees, and participants have specific rights."}},
    {"m": {"it": "«Placebo vuol dire restare senza cure.»", "en": "“Placebo means being left without treatment.”"},
     "f": {"it": "Spesso il confronto è con la cura già in uso. Chiedi allo staff come funziona lo studio che ti interessa.", "en": "Often the comparison is with the care already in use. Ask the staff how the study you are interested in works."}},
    {"m": {"it": "«Se entro non posso più uscire.»", "en": "“Once I join I can't leave.”"},
     "f": {"it": "Puoi ritirarti quando vuoi.", "en": "You can withdraw whenever you wish."}},
    {"m": {"it": "«Lo studio prende il posto del mio medico.»", "en": "“The study replaces my doctor.”"},
     "f": {"it": "No: il medico resta il tuo riferimento e va informato.", "en": "No: your doctor stays your reference and should be informed."}},
    {"m": {"it": "«Gli studi sono solo per chi non ha altre possibilità.»", "en": "“Studies are only for people with no other options.”"},
     "f": {"it": "Dipende: esistono studi in fasi diverse della malattia e anche di prevenzione. Solo il medico può dire se ne esiste uno adatto.", "en": "It depends: there are studies at different stages of a condition and also on prevention. Only a doctor can say whether a suitable one exists."}},
]
KIDS = {
    "it": "Uno studio è come un grande esperimento di squadra con i dottori per trovare cure migliori per tutti. Nessuno ti obbliga: decidono i grandi insieme a te. Puoi fare tutte le domande che vuoi e puoi dire «basta» quando vuoi. I dottori ti spiegano cosa succede prima di ogni cosa.",
    "en": "A study is like a big team experiment with the doctors to find better treatments for everyone. Nobody makes you: the grown-ups decide together with you. You can ask all the questions you want and say “stop” whenever you want. The doctors explain what will happen before each thing.",
}

# areas for the finder: id -> (icon, names, search term in the registry's English)
AREAS = {
    "cancer": ("🎗️", {"it": "Tumori", "en": "Cancer"}, "cancer"),
    "heart": ("❤️", {"it": "Cuore e circolazione", "en": "Heart and circulation"}, "heart disease"),
    "diabetes": ("🩸", {"it": "Diabete e metabolismo", "en": "Diabetes and metabolism"}, "diabetes"),
    "neuro": ("🧠", {"it": "Sistema nervoso", "en": "Nervous system"}, "neurological disease"),
    "mental": ("🌤️", {"it": "Salute mentale", "en": "Mental health"}, "depression"),
    "immune": ("🛡️", {"it": "Autoimmuni e infiammazioni", "en": "Autoimmune and inflammation"}, "autoimmune disease"),
    "resp": ("🫁", {"it": "Respiro", "en": "Breathing"}, "asthma"),
    "rare": ("🧬", {"it": "Malattie rare", "en": "Rare diseases"}, "rare disease"),
    "infection": ("🦠", {"it": "Infezioni", "en": "Infections"}, "infection"),
    "kidney": ("💧", {"it": "Reni", "en": "Kidneys"}, "kidney disease"),
}
AGE_BANDS = ["any", "child", "adult", "senior"]
AGE_BAND = {
    "any": {"it": "Qualsiasi età", "en": "Any age"},
    "child": {"it": "Bambini e adolescenti (sotto i 18)", "en": "Children and teens (under 18)"},
    "adult": {"it": "Adulti (18–64)", "en": "Adults (18–64)"},
    "senior": {"it": "Over 65", "en": "Over 65"},
}

# ----------------------------------------------------------------------------- help and savings guide
AIDS = [
    {"icon": "🧾", "t": {"it": "Esenzioni dal ticket", "en": "Co-payment exemptions"},
     "d": {"it": "In base a patologia, reddito o invalidità, alcune prestazioni e farmaci possono essere esenti o a costo ridotto.",
           "en": "Depending on condition, income or disability, some services and medicines may be exempt or cheaper."},
     "ask": ["urp", "gp"]},
    {"icon": "🏪", "t": {"it": "Terapia vicino a casa", "en": "Treatment closer to home"},
     "d": {"it": "In alcune Regioni certi farmaci possono essere ritirati in una farmacia sul territorio invece che in ospedale: meno viaggi, meno costi.",
           "en": "In some Regions certain medicines can be collected at a local pharmacy instead of the hospital: fewer trips, lower costs."},
     "ask": ["team", "pharm"]},
    {"icon": "💻", "t": {"it": "Visite e rinnovi a distanza", "en": "Remote visits and renewals"},
     "d": {"it": "Televisita, ricetta elettronica e Fascicolo Sanitario Elettronico possono ridurre spostamenti e attese, se il centro li offre.",
           "en": "Video visits, e-prescriptions and the electronic health record can reduce trips and waiting, if the centre offers them."},
     "ask": ["team", "gp"]},
    {"icon": "🚌", "t": {"it": "Viaggi e ospitalità", "en": "Travel and lodging"},
     "d": {"it": "Rimborsi di viaggio, trasporto sanitario o ospitalità vicino al centro dipendono dalla Regione e dalle associazioni locali.",
           "en": "Travel refunds, medical transport or lodging near the centre depend on the Region and local associations."},
     "ask": ["urp", "assoc"]},
    {"icon": "👨‍👩‍👧", "t": {"it": "Permessi per chi assiste", "en": "Leave for carers"},
     "d": {"it": "Chi assiste un familiare può avere diritto a permessi lavorativi e agevolazioni (ad esempio la Legge 104): conferma con un patronato.",
           "en": "People caring for a relative may be entitled to work leave and benefits (for example Law 104): confirm with a patronato."},
     "ask": ["patronato"]},
    {"icon": "🧮", "t": {"it": "Spese detraibili", "en": "Deductible expenses"},
     "d": {"it": "Molte spese sanitarie possono essere detraibili in dichiarazione: conserva scontrini e ricevute.",
           "en": "Many health expenses may be tax-deductible: keep your receipts."},
     "ask": ["patronato"]},
    {"icon": "🔬", "t": {"it": "Se partecipi a uno studio", "en": "If you join a study"},
     "d": {"it": "Chiedi allo staff che cosa è coperto, compresi eventuali rimborsi spese di viaggio: è un diritto chiedere.",
           "en": "Ask the study staff what is covered, including any travel reimbursement: you have every right to ask."},
     "ask": ["team"]},
    {"icon": "🤝", "t": {"it": "Associazioni di pazienti", "en": "Patient associations"},
     "d": {"it": "Offrono ascolto, informazioni e a volte aiuto pratico: chiedi al centro quali sono riconosciute.",
           "en": "They offer listening, information and sometimes practical help: ask the centre which ones are recognised."},
     "ask": ["team"]},
]
SOURCES = [
    {"name": "AIFA", "url": "https://www.aifa.gov.it", "d": {"it": "Agenzia italiana del farmaco", "en": "Italian Medicines Agency"}},
    {"name": "ClinicalTrials.gov", "url": "https://clinicaltrials.gov", "d": {"it": "Registro pubblico degli studi clinici", "en": "Public clinical study registry"}},
    {"name": "EU CTIS", "url": "https://euclinicaltrials.eu", "d": {"it": "Portale europeo degli studi clinici", "en": "EU clinical trials portal"}},
    {"name": "EUPATI", "url": "https://eupati.eu", "d": {"it": "Formazione per i pazienti sulla ricerca", "en": "Patient education on research"}},
    {"name": "Ministero della Salute", "url": "https://www.salute.gov.it", "d": {"it": "Informazioni e servizi sanitari", "en": "Health information and services"}},
]
