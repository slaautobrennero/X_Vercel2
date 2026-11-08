"""Contenuti della presentazione: slide, testo narrato (voce/sottotitoli) e note per il relatore."""

DOMINIO = "portale-sla.it"

SLIDE = [
    {
        "id": "copertina", "tipo": "copertina",
        "titolo": "Il Portale SLA",
        "sottotitolo": "Il sindacato a portata di clic, per tutte le concessionarie",
        "punti": [],
        "img": None,
        "voce": "Benvenuti. In questi pochi minuti vi presentiamo il Portale SLA, lo strumento digitale del Sindacato Lavoratori Autostradali. "
                "È pensato per tutti: per gli iscritti, per i delegati, per le segreterie e per il Nazionale. "
                "Funziona dal computer e dal telefono, ed è facile da usare anche per chi non ha molta dimestichezza con la tecnologia.",
        "nota": "Presentati e spiega in una frase cos'è: un unico posto per rimborsi, comunicati e documenti. Guarda la sala, non lo schermo.",
    },
    {
        "id": "perche", "titolo": "Perché un portale",
        "sottotitolo": "Un solo posto al posto di carta, email e messaggi sparsi",
        "punti": ["Rimborsi chiari e tracciati, dalla richiesta al bonifico", "Comunicati che arrivano davvero a tutti", "Documenti sempre aggiornati e a portata di mano", "Costi sotto controllo per ogni concessionaria e per il Nazionale"],
        "img": None,
        "voce": "Perché un portale? Oggi le informazioni viaggiano su carta, per email e nei gruppi di messaggi, e spesso si perdono. "
                "Con il portale tutto è in un unico posto. I rimborsi sono chiari e tracciati, dalla richiesta fino al bonifico. "
                "I comunicati arrivano davvero a tutti, e i documenti sono sempre aggiornati. "
                "E ogni concessionaria, insieme al Nazionale, può tenere sotto controllo i costi.",
        "nota": "Chiedi alla sala: quante volte avete cercato un modulo o un comunicato nei messaggi? Il portale risolve questo.",
    },
    {
        "id": "accesso", "titolo": "Come si entra",
        "sottotitolo": "Registrazione in due minuti, approvata dalla propria segreteria",
        "punti": ["Vai su " + DOMINIO + " e premi «Registrati»", "Scegli la tua concessionaria e il tuo ruolo", "La segreteria approva e ricevi l'avviso", "«Installa l'app»: l'icona SLA sul telefono"],
        "img": "login.jpg", "formato": "telefono",
        "voce": "Entrare è semplice. Si va sul sito " + DOMINIO.replace(".", " punto ") + " e si preme Registrati. "
                "Si inseriscono i propri dati e si sceglie la concessionaria in cui si lavora. "
                "Per sicurezza, ogni nuova iscrizione viene controllata e approvata dalla segreteria della propria concessionaria. "
                "Con il pulsante Installa l'app, il portale diventa un'icona sul telefono, proprio come una normale applicazione.",
        "nota": "Sottolinea che l'approvazione evita intrusi. Se c'è tempo, mostra il QR finale e invita a registrarsi subito.",
    },
    {
        "id": "home", "titolo": "Tutto a colpo d'occhio",
        "sottotitolo": "La pagina iniziale mostra subito ciò che conta",
        "punti": ["Ultimi comunicati della bacheca", "Stato dei propri rimborsi", "Notifiche da leggere", "I contatti utili della propria sede"],
        "img": "dashboard.jpg",
        "voce": "Appena entrati, la pagina iniziale mostra subito quello che conta: gli ultimi comunicati, lo stato dei propri rimborsi e le notifiche da leggere. "
                "A sinistra c'è il menu, sempre uguale, e in basso i contatti della propria segreteria, come l'email o il gruppo dei delegati.",
        "nota": "Indica con la mano: a sinistra il menu, al centro le novità, a destra i rimborsi.",
    },
    {
        "id": "rimborso", "titolo": "Chiedere un rimborso",
        "sottotitolo": "Pochi campi, i chilometri li calcola il portale",
        "punti": ["Data, motivo e destinazione", "Chilometri calcolati in automatico con le mappe", "Pedaggi e pasti, con le foto delle ricevute", "Tariffe stabilite da ciascuna concessionaria"],
        "img": "nuovo_rimborso.jpg",
        "voce": "Vediamo il cuore del portale: il rimborso spese. Il delegato indica la data, il motivo e la destinazione. "
                "I chilometri li calcola il portale con le mappe, partendo dall'indirizzo di casa. "
                "Si aggiungono, se servono, il pedaggio autostradale e i pasti, e si allegano le foto delle ricevute fatte con il telefono. "
                "L'importo viene calcolato in automatico, con le tariffe decise dalla propria concessionaria.",
        "nota": "Messaggio chiave: niente più fogli e calcoli a mano. La foto della ricevuta basta.",
    },
    {
        "id": "stati", "titolo": "Il rimborso passo per passo",
        "sottotitolo": "Si vede sempre a che punto è",
        "punti": ["In attesa: la richiesta è arrivata", "Approvato: il cassiere ha verificato", "Pagato: con la contabile del bonifico", "Rifiutato: con il motivo scritto"],
        "img": "rimborsi.jpg",
        "voce": "Dopo l'invio, il rimborso si può seguire passo per passo. In attesa significa che la richiesta è arrivata. "
                "Approvato significa che il cassiere l'ha verificata. Pagato significa che il bonifico è stato fatto, e la contabile è lì da scaricare. "
                "Se manca qualcosa, il rimborso viene rifiutato, ma sempre con il motivo scritto. Ad ogni passaggio arriva una notifica.",
        "nota": "Questa è la parte più apprezzata dai delegati: trasparenza totale, niente più telefonate per sapere se è stato pagato.",
    },
    {
        "id": "gestione", "titolo": "Per cassieri e amministratori",
        "sottotitolo": "Controllo, report ed export in un clic",
        "punti": ["Tutte le richieste della propria sede in un elenco", "Approvazione e pagamento con la contabile", "Report annuale per persona", "Export in Excel, PDF e CSV"],
        "img": "report.jpg",
        "voce": "Per cassieri e amministratori il lavoro diventa più semplice. Tutte le richieste della sede sono in un unico elenco, filtrabile per stato. "
                "Si approva, si carica la contabile del bonifico, e il delegato viene avvisato. "
                "Il report annuale mostra quanto è stato speso, per persona e in totale, e si può scaricare in Excel, PDF o CSV per la contabilità.",
        "nota": "Per le segreterie: i numeri per il bilancio sono pronti, senza ricopiare nulla.",
    },
    {
        "id": "bacheca", "titolo": "Comunicati che arrivano a tutti",
        "sottotitolo": "Bacheca, notifica sul telefono ed email",
        "punti": ["La concessionaria scrive ai propri iscritti", "Il Nazionale sceglie a chi scrivere: a tutti, alle RSA o ai soli segretari", "Ognuno vede solo ciò che lo riguarda", "Una sola email anche per chi ha più incarichi"],
        "img": "bacheca_nazionale.jpg", "img2": "bacheca_mobile.jpg",
        "voce": "La bacheca raccoglie i comunicati. Ogni concessionaria scrive ai propri iscritti, che ricevono una notifica sul telefono e, se la sede l'ha attivata, anche un'email. "
                "Il Nazionale può scegliere a chi scrivere: a tutti gli iscritti, alle RSA, cioè segretari e delegati, oppure ai soli segretari, di tutte le concessionarie. "
                "Ognuno vede solo i comunicati che lo riguardano, e chi ha più incarichi riceve comunque un solo messaggio.",
        "nota": "Esempio concreto: la convocazione di questo congresso poteva arrivare a tutte le RSA con un solo clic.",
    },
    {
        "id": "documenti", "titolo": "Documenti in ordine",
        "sottotitolo": "Contratti, verbali e moduli divisi in cartelle",
        "punti": ["Cartelle create da ogni concessionaria", "Cartelle comuni del Nazionale per tutti", "Avviso automatico quando arriva un nuovo file", "Scaricabili dal telefono in ogni momento"],
        "img": "documenti.jpg",
        "voce": "I documenti sono ordinati in cartelle: contratti e accordi, verbali, moduli. Ogni concessionaria crea le proprie, e il Nazionale ha le cartelle comuni per tutti. "
                "Quando viene caricato un nuovo documento, gli iscritti possono ricevere un avviso automatico. Così il contratto o il modulo giusto è sempre a portata di mano, anche dal telefono.",
        "nota": "Niente più versioni vecchie che girano: c'è un solo posto dove trovare il documento aggiornato.",
    },
    {
        "id": "notifiche", "titolo": "Avvisi gratuiti sul telefono",
        "sottotitolo": "Nessun costo obbligatorio per le concessionarie",
        "punti": ["Notifiche sul telefono gratuite per tutti", "Email con la casella che la sede ha già (Gmail, Aruba, Libero…)", "Oppure nessuna email: si usano solo le notifiche", "Ognuno sceglie dal proprio profilo"],
        "img": "profilo_mobile.jpg", "formato": "telefono",
        "voce": "Gli avvisi non costano nulla. Le notifiche sul telefono sono gratuite: basta attivarle dal proprio profilo. "
                "Per le email, ogni concessionaria usa la casella che ha già, per esempio Gmail, Aruba o Libero, oppure sceglie di non usare le email e di affidarsi solo alle notifiche. "
                "Nessuna concessionaria è obbligata a spendere.",
        "nota": "Punto importante per le sedi con poco budget: il portale non richiede abbonamenti.",
    },
    {
        "id": "sedi", "titolo": "Ogni concessionaria con le sue regole",
        "sottotitolo": "Un solo portale, tante sedi, un Nazionale che coordina",
        "punti": ["Tariffe al chilometro, pasti e pedaggi per sede", "Email e invii automatici scelti dalla sede", "Il Nazionale vede l'insieme e coordina", "I dati di una sede restano della sua sede"],
        "img": "impostazioni.jpg",
        "voce": "Un solo portale, ma ogni concessionaria mantiene le proprie regole: la tariffa al chilometro, i pasti, i pedaggi, il modo di inviare le email. "
                "Il Nazionale ha una visione d'insieme e coordina, mentre i dati di ogni sede restano riservati alla sua sede.",
        "nota": "Rassicura le sedi: autonomia locale, coordinamento nazionale.",
    },
    {
        "id": "sicurezza", "titolo": "Sicurezza e privacy",
        "sottotitolo": "I dati degli iscritti sono protetti",
        "punti": ["Ogni iscrizione approvata dalla segreteria", "Uscita automatica dopo 30 minuti di inattività", "IBAN cifrato e backup protetti", "Diritti privacy: scarica o cancella i tuoi dati"],
        "img": None, "icone": ["user-check", "timer", "lock", "shield"],
        "richiamo": "Nessuno del sindacato ti chiederà mai la password: né per email, né per telefono.",
        "voce": "La sicurezza è stata una priorità. Ogni iscrizione viene approvata dalla segreteria. Dopo trenta minuti di inattività si esce in automatico. "
                "L'IBAN è salvato in forma cifrata, i backup sono protetti, e ognuno può scaricare o chiedere la cancellazione dei propri dati, come prevede la legge sulla privacy.",
        "nota": "Ricorda: nessuno del sindacato chiederà mai la password, né per email né per telefono.",
    },
    {
        "id": "guide", "titolo": "Nessuno resta indietro",
        "sottotitolo": "Guide passo passo per ogni ruolo, dentro il portale",
        "punti": ["Guida per iscritti, delegati, segreterie e cassieri", "Spiegazioni semplici, passo dopo passo", "Scaricabili e leggibili anche senza internet", "La segreteria della sede è sempre il primo aiuto"],
        "img": "guida.jpg",
        "voce": "Nessuno resta indietro. Dentro il portale ci sono le guide per ogni ruolo, con spiegazioni semplici passo dopo passo, che si possono anche scaricare. "
                "E per qualsiasi dubbio, la segreteria della propria concessionaria è il primo punto di riferimento.",
        "nota": "Invita i segretari a fare da riferimento per i colleghi meno pratici nelle prime settimane.",
    },
    {
        "id": "chiusura", "tipo": "chiusura",
        "titolo": "Registrati oggi",
        "sottotitolo": DOMINIO,
        "punti": ["Inquadra il codice con la fotocamera", "Registrati e scegli la tua concessionaria", "Attiva le notifiche dal profilo"],
        "img": None,
        "voce": "Per iniziare basta inquadrare il codice con la fotocamera del telefono, oppure andare su " + DOMINIO.replace(".", " punto ") + ". "
                "Registratevi, scegliete la vostra concessionaria e attivate le notifiche. Il sindacato, da oggi, è anche a portata di clic. Grazie.",
        "nota": "Lascia questa slide accesa durante le domande. Invita a registrarsi subito: la segreteria approverà nei prossimi giorni.",
    },
]
