# Portale SLA — PRD

## Original Problem
Portale gestionale "Sindacato Lavoratori Autostradali" (SLA) per 30 concessionarie autostradali. Sistema con 8 ruoli **multi-assegnabili** (SuperAdmin, SuperUser, Admin, Cassiere, Segretario, Segreteria, Delegato, Iscritto). Funzionalità: registrazione differenziata, rimborsi con calcolo KM via Google Maps, modulistica/documenti (max 5MB), bacheca/comunicati, notifiche, export PDF/Excel. Deploy locale Raspberry Pi 4 (DietPi) con Docker.

## Tech Stack
- Frontend: React + Tailwind + shadcn/ui
- Backend: FastAPI + MongoDB
- Deploy: Docker Compose su Raspberry Pi 4
- Hosting pubblico: Cloudflare Tunnel + dominio Aruba `portale-sla.it`
- Backup automatico: rclone → Google Drive (cron 03:00 DB / 03:15 uploads)
- Maps: Google Directions API

## Stato attuale
- ✅ Online su https://portale-sla.it via Cloudflare Tunnel (HTTPS)
- ✅ Backup MongoDB cifrati AES-256 + uploads + Google Drive sync verificati (30/05/2026)
- ✅ Multi-upload ricevute + Export PDF/Excel/CSV verificati
- ✅ **Multi-ruolo (31/05/2026)**: un utente può possedere PIÙ ruoli contemporaneamente (es. Admin+Cassiere, Delegato+Cassiere). Solo `Iscritto` resta single-role.
- ✅ **Sicurezza (14/02/2026)**: MongoDB Authentication, HTTP Security Headers (CSP/HSTS), 2FA TOTP per Admin/SuperAdmin
- ✅ **Versioning (14/02/2026)**: badge versione visibile (`v0.10.0-beta` in basso a sinistra), endpoint `GET /api/version` per verifica CLI. Sorgenti: `frontend/src/version.js` + `backend/server.py` + `backend/routes/public.py` (APP_VERSION). Aggiornare TUTTI E TRE ad ogni rilascio significativo.
- ✅ **Refactor server.py Step 2 (15/02/2026)**: server.py da 2228 → 252 righe (-89%). Endpoint splittati in 13 moduli `routes/` (auth, users, audit, maps, sedi, motivi, rimborsi, annunci, contatti, documenti, notifiche, system, reports, public).
- ✅ **Cleanup legacy ruolo (15/02/2026)**: il backend NON scrive più il campo `ruolo` stringa per nuovi utenti — solo `ruoli` array. Fallback di lettura mantenuto per safety. Da rimuovere fisicamente dal DB dopo 30 giorni di stabilità.
- ✅ **Frontend healthcheck fix (15/02/2026)**: cambiato `localhost` → `127.0.0.1` nel Dockerfile (conflitto IPv4/IPv6 in Alpine).
- ✅ **Dependency security upgrade (15/02/2026)**: certifi, idna, PyJWT, pyotp, requests, urllib3 aggiornati alle ultime versioni patch/minor. Tutte le altre dipendenze invariate (pymongo/motor/fastapi/bcrypt: rischio rotture, evitati).
- ✅ **v0.10.1-beta - Filtro sedi (15/02/2026)**: dropdown "Sede" nella lista utenti (contatori automatici, ordine alfabetico, visibile solo se >1 sede tra utenti caricati).
- ✅ **v0.11.0-beta - Anti brute-force (15/02/2026)**: rate limiting via `slowapi` su endpoint sensibili (login 10/min, register 3/ora, reset-password 20/ora, calcola-km 60/ora) + safety-net globale 200/min. Integrazione **hCaptcha** su registrazione con modalità *fail-open* se `HCAPTCHA_SECRET` vuoto. CSP aggiornata per whitelistare hcaptcha.com. Test 15/15 passati.
- ✅ **v0.11.1-beta - Favicon & Branding (15/02/2026)**: favicon multi-size generato dal logo SLA (favicon.ico multi-frame + PNG 16/32 + apple-touch-icon 180 + SVG fallback + 8 PWA icons + 2 maskable). Titolo tab: "Portale SLA — Sindacato Lavoratori Autostradali". Meta theme-color `#1E4D8C`, apple-web-app title "SLA", manifest.json aggiornato con 10 icone e lingua `it-IT`. Base PWA pronta.
- ✅ **v0.11.2-beta - Favicon con logo originale (15/02/2026)**: rigenerate tutte le icone estraendo solo la scritta blu SLA con sfondo trasparente (padding 5% = logo al 90% del canvas per massima leggibilità). Apple-touch-icon e PWA icon con sfondo bianco per compatibilità iOS/Android. Design coerente al 100% con il logo mostrato in sidebar.
- ✅ **v0.11.3-beta - Fix load .env (15/02/2026)**: root cause dei bug secret: creato `.dockerignore` con esclusione `*.env`, `load_dotenv(override=False)` in `core/config.py` e `utils/config.py`, rimosso `backend/.env` e `frontend/.env` dal tracking git. I secret ora vengono SOLO da docker-compose env, mai sovrascritti dal `.env` locale del container. Test 12/12 passati.
- ✅ **v0.11.4-beta - Fix rate limit slowapi (15/02/2026)**: BUG P0 CRITICO. Endpoint `calcola-km` e `admin_reset_password` erano rotti (HTTP 500 dopo la chiamata a Google): mancava `response: Response` nella firma della funzione, richiesto da slowapi per iniettare gli header `X-RateLimit-*`. Aggiunto anche endpoint `GET /api/health` (elimina 404 spam dal Docker healthcheck), rimosso `version: '3.8'` obsoleto da docker-compose. Test 13/13 passati.
- ✅ **v0.12.0-beta - Privacy & Legal Compliance / GDPR (15/02/2026)**: Compliance MVP completa. Nuovo modulo `core/legal_templates.py` con 3 template legali (Informativa Privacy art. 13 GDPR + Cookie Policy + Termini di Servizio) precompilati e renderizzati dinamicamente con placeholder popolati da collection `impostazioni_sindacato` (denominazione='SLA - CISAL', sede='Via Arpinati 22/1 - Rapallo GE', CF='91027960102'). Nuovo router `/api/gdpr` con 8 endpoint: GET privacy/cookie-policy/termini/impostazioni-sindacato/versioni-documenti pubblici; PUT impostazioni (SuperAdmin), GET my-data / POST richiedi-cancellazione / POST annulla-cancellazione / GET stato-cancellazione (utente); GET registro-trattamenti (art. 30 GDPR) + richieste-cancellazione (SuperAdmin). Registrazione ora richiede `privacy_accepted` E `termini_accepted` obbligatori (400 altrimenti), salva record in `consensi_privacy` con IP+timestamp+versione. Frontend: pagine pubbliche /privacy /cookie-policy /termini con renderer markdown, 2 checkbox obbligatorie in registrazione, footer con link legali in MainLayout + LoginPage. Grace period cancellazione 30 giorni con possibilità di annullamento. Registro dei trattamenti pre-compilato con 4 processi. Test 20/20 passati.
- ✅ **v0.13.0-beta - SuperAdmin Settings & GDPR UI (15/02/2026)**: Nuova pagina SuperAdmin **"⚙️ Impostazioni Sindacato"** con 3 tab. **Tab 1 Dati Sindacato**: form modificabile senza 2FA (denominazione, sede, CF, P.IVA, PEC, sito, foro, DPO, email privacy). **Tab 2 Documenti Legali**: editor markdown per Privacy/Cookie/Termini con **step-up 2FA obbligatorio** al salvataggio se l'utente ha TOTP abilitato + pulsante Anteprima template + auto-increment versione. **Tab 3 Compliance**: visualizzazione registro trattamenti art. 30 GDPR + export **CSV/XLSX/PDF** + lista richieste cancellazione con stato. **ProfiloPage**: nuova sezione "Privacy & I miei dati" con download JSON, download **archivio ZIP** (dati + ricevute), richiesta cancellazione con conferma modale, annullamento richiesta. **MainLayout**: banner notifica non bloccante per nuove versioni documenti legali (POST /marca-documenti-visti per dismiss). **Report rimborsi**: colonna **"Data Approvazione"** in export CSV/XLSX/PDF (fallback su `updated_at` per rimborsi storici). **Backend**: rimborso ora salva `approvato_il`+`approvato_da`+`approvato_da_nome` alla transizione stato→approvato. Nuovi endpoint: PUT `/documenti-legali/{tipo}` (con TOTP step-up), GET `/documenti-legali/{tipo}/anteprima`, GET `/gdpr/registro-trattamenti/export`, GET `/gdpr/export-zip`, GET `/gdpr/nuovi-documenti`, POST `/gdpr/marca-documenti-visti`. **Scheduler GDPR**: task giornaliero automatico che dopo 30gg dalla richiesta disabilita l'account e dopo il 31/03 dell'anno successivo alla richiesta anonimizza i dati anagrafici (email/nome/cognome/telefono/indirizzo/IBAN sostituiti da placeholder) mantenendo i rimborsi contabili per obbligo fiscale art. 2220 c.c.
- ✅ **v0.14.1-beta - Guide e Allegati nel DB (15/06/2026)**: pagina `/guida` (menu "Guide") con 7 guide animate (Iscritto, Delegato, Segreteria/Segretario, Cassiere, Admin, SuperAdmin, Sicurezza) filtrate per ruolo (`frontend/src/data/guide/*.js`, `guideVisibili`); sezioni Sicurezza "Dettagli tecnici" e "Limiti noti" solo admin/superuser/superadmin. Download HTML autonomo offline (`lib/guidaOffline.js`, singola o tutte). Allegati: `core/storage.py` salva su disco + copia GridFS (bucket `allegati`), ripristino automatico se manca il file locale, sync file preesistenti all'avvio. Fix GDPR my-data/export-zip (user_id stringa, allegati per `path`, contabile e spese inclusi). Test iteration_9 + pytest 6/6.
- ✅ **v0.14.2-beta - Approvazione registrazioni + uscita automatica (15/06/2026)**: register crea `stato_approvazione=in_attesa` senza cookie, notifica segretario/admin della sede + superadmin; login 403 finché non approvato. Endpoint `POST /api/users/{id}/approva|rifiuta` (rifiuta = elimina utente+consensi), audit. `get_current_user`/refresh bloccano utenti disabled/in_attesa. UI: riquadro "Registrazioni da approvare" in Utenti, schermata "Registrazione inviata". `InattivitaLogout` 30 min con avviso 60s (sincronizzato tra schede via localStorage). Montato `<Toaster/>` sonner (prima i toast non comparivano). Handler globale InvalidId→400. Guide aggiornate. Test iteration_10.
- ✅ **v0.14.3-beta - Audit sicurezza (15/06/2026)**: isolamento sede su update utente/ruoli/reset/disable (`_target_gestibile`: no cross-sede, no admin/superuser/superadmin, no self-role; admin assegna max fino a cassiere/segretario), audit modifica IBAN; JWT_SECRET obbligatoria ≥32 (no default), ADMIN_PASSWORD obbligatoria, SuperAdmin non più resettato all'avvio; rimossa cancellazione automatica sedi≠A22 e motivi custom all'avvio (BUG dati); CSRF Origin check; IP reale CF-Connecting-IP / ultimo XFF; revoca sessioni `token_version`; must_change_password forzato (backend 403 + redirect /profilo); magic bytes upload + estensione da contenuto; link solo http(s) (annunci + LegalPage); CSV/XLSX formula injection; notifiche ownership; ricevute upload sede check; importi ≥0; avvisi sicurezza SuperAdmin in Dashboard; porta 8001 su 127.0.0.1; fastapi 0.129.2/starlette 0.49.3; rimossi package morti utils/ services/. Test iteration_11 (32/32).
- ✅ **v0.14.4-beta - Email e Cartelle (15/06/2026)**: Emergent Managed Email (`core/email.py`, gate G2/G3, retry 429, semaforo, task in background): registrazione approvata/rifiutata, nuova registrazione agli approvatori, stato rimborso approvato/rifiutato/pagato, password dimenticata (`/auth/forgot-password`, `/auth/reset-password`, token sha256 30 min, cooldown 2 min), avvisi sicurezza (password cambiata/reimpostata, blocco 5 tentativi, 2FA on/off). NO email per annunci (vietato invio massivo). Reply-to = `sedi.email_contatto` (PUT `/sedi/{id}/email-contatto`, card in Profilo). Cartelle documenti (`routes/cartelle.py`): create/eliminate da Admin sede/SuperAdmin, eliminazione solo se vuota, riservata/visibile, migrazione categorie→cartelle all'avvio. Brochure A4 (`/app/brochure`, output in `frontend/public/brochure/`). Test iteration_12 (14/14 + frontend 100%).
- ✅ **v0.14.5-beta - Push gratuite + email per sede (15/06/2026)**: Web Push VAPID self-hosted (`core/push.py`, chiavi auto-generate in db.impostazioni, `/api/push/*`), agganciato a tutte le notifiche; service worker solo push (nessuna cache); card Profilo 'Notifiche sul telefono' (hint iPhone). Email per sede `sedi.email_config.modalita` nessuna(default)/smtp(Fernet da JWT_SECRET)/emergent(solo se EMERGENT_EMAIL_KEY); `/api/sedi/{id}/email-config` + test; superadmin usa config Sede Nazionale. Test iteration_13 (13/13). NB: cambiare JWT_SECRET rende illeggibili le password SMTP salvate (vanno reinserite).
- ✅ **Guida aggiornamento Pi (15/02/2026)**: creato `docs/GUIDA_AGGIORNAMENTO_PI.md` con procedura completa git pull + rebuild Docker + troubleshooting cache + alias bash `sla-update`.
- ✅ **v0.14.9-beta - Cartelle per concessionaria + codice modificabile**: Documenti con menu "Concessionaria" per SuperAdmin e Admin/Segretari del Nazionale (preimpostato sul Nazionale = sue cartelle + comuni; altre sedi solo le loro; Nazionale in sola lettura sulle altre). GET /api/cartelle?sede_id=, PUT /api/cartelle/{id} (rinomina). Admin crea solo per la propria sede. Codice sede modificabile solo dal SuperAdmin (unico, maiuscolo). Test: pytest 173 pass, testing agent iteration_15 10/10.
- ✅ **v0.14.8-beta - Installa app + presentazione congresso (giugno 2026)**: pulsante "Installa l'app" (login + menu sinistro sotto i contatti; Android/Chrome prompt nativo, iPhone e altri browser istruzioni; nascosto se già installata; nessun popup). Presentazione in `frontend/public/presentazione/` (14 slide HTML 16:9 con schermate reali da dati demo, modalità manuale e automatica con voce OpenAI TTS onyx + sottotitoli, video MP4 5 min con sottotitoli impressi, testo relatore stampabile, QR portale-sla.it). Sorgenti e rigenerazione in `/app/presentazione/` (README). Dati demo solo in preview (`seed_demo.py clean` per rimuoverli; utenti *@demo-sla.it, password DemoSla2026!).
- ✅ **v0.14.7-beta - IBAN cifrato + email comunicati (giugno 2026)**: IBAN cifrato in DB (`core/iban.py`, prefisso `enc:`, Fernet da JWT_SECRET; migrazione automatica all'avvio + mascheramento IBAN nel registro attività; decifrato in get_current_user, lista utenti, report/export). Comunicati: della sede → notifica+email sempre a tutti gli utenti attivi della sede (casella della sede); del Nazionale/SuperAdmin → campo `destinatari` (tutti / rsa=segretario+delegato / segretari / nazionale), visibili in Bacheca solo ai destinatari (`ruoli_destinatari`), email dalla casella del Nazionale, nessun doppione. Rimossa cache sede nazionale (`get_sede_nazionale_id` legge sempre il DB). Test: pytest 171 pass (`tests/test_iban_comunicati.py`).
- ✅ **v0.14.6-beta - Impostazioni per concessionaria (20/06/2026)**: nuova voce menu "Impostazioni" (Admin sede + SuperAdmin) che sostituisce le pagine Sedi e Motivi Rimborso. SuperAdmin: riepilogo di tutte le concessionarie (Nazionale in cima, GET /api/sedi/riepilogo-impostazioni), crea/elimina/rendi Nazionale. Schede per sede: Rimborsi (tariffe + motivi; motivi `sede_ids` vuoto=tutte, creabili solo dal SuperAdmin), Email (spostata dal Profilo; menu 14 provider con server/porta precompilati + Altro; errori SMTP spiegati), Invii automatici (per cartella `invio_email`: no/si, cartelle comuni no/nazionale/tutte; email via config della sede di ogni destinatario). Profilo: interruttore `email_documenti`. Testato: pytest 162 pass, testing agent iteration_14 frontend 12/12.
- ✅ **Pulizia progetto (giugno 2026)**: eliminati script/test/documenti obsoleti (backend_test.py, vercel.json, migrate_mongo_auth.sh, ISTRUZIONI_AMICO, 11 guide sovrapposte, cache, report xml). Guida tecnica unica: `docs/GUIDA_TECNICA.md` (installazione, aggiornamento `sla-update`, Cloudflare, backup/ripristino, Tailscale, push/email, problemi, go-live). README breve. `.gitignore` deduplicato. Test backend riorganizzati per funzione in `backend/tests/` con `conftest.py` comune (dirotta su backend locale con IP finto per test → niente 429; helper `approva`, `cartella_test`); test che riscrivono `.env` saltati salvo `RUN_ENV_TESTS=1`. Esito: 155 passed, 26 skipped.

## Ruoli (permessi BASE — atomici)
| Ruolo | Crea rimborso | Approva/Rifiuta | Paga rimborso | Vede rimborsi |
|---|:---:|:---:|:---:|---|
| delegato | ✅ | ❌ | ❌ | Solo i suoi |
| segretario | ✅ | ❌ | ❌ | Della sua sede |
| segreteria | ✅ | ❌ | ❌ | Della sua sede |
| cassiere | ❌ | ❌ | ✅ | Della sua sede |
| admin | ✅ | ✅ | ✅ | Della sua sede |
| superadmin | ✅ | ✅ | ✅ | Tutte le sedi |
| superuser | ❌ | ❌ | ❌ | Tutte (read-only) |
| iscritto | ❌ | ❌ | ❌ | Nulla |

**Multi-ruolo**: l'utente eredita l'UNIONE dei permessi dei ruoli che possiede. Esempio: `["cassiere", "delegato"]` → può creare E pagare rimborsi.

## Modello dati chiave
- `users`: email, password_hash, **`ruolo`** (legacy, = ruoli[0]), **`ruoli: List[str]`** (sorgente di verità), sede_id, nome, cognome, iban, indirizzo, disabled, must_change_password
- `sedi`: nome, codice, indirizzo, tariffa_km, rimborso_pasti, rimborso_autostrada
- `motivi_rimborso`: nome, richiede_note
- `rimborsi`: user_id, sede_id, data, motivo_id, km, importi, stato (in_attesa→approvato→pagato | rifiutato), contabile, ricevute, ricevute_spese, pagato_by_nome
- `annunci`: titolo, contenuto, link_documento, allegato_filename, allegato_path, sede_id, autore
- `documenti`: nome, categoria, descrizione, filename, path, sede_id
- `notifiche`: user_id, sede_id, tipo, titolo, messaggio, letto
- `contatti`: titolo, descrizione, tipo (link|whatsapp|telegram|email|telefono), valore, sede_id
- `audit_log`: actor_name, action, target_type, target_label, old_value, new_value

## Flusso Rimborsi
```
Iscritto → "in_attesa" (BIANCO)
                ↓
Admin/Cassiere approva  → "approvato" (GIALLO) → carica contabile → "pagato" (VERDE)
Admin/Cassiere rifiuta  → "rifiutato" (ROSSO)
Admin/Cassiere paga diretto (con contabile) → "pagato" (VERDE)
```
- Contabile **obbligatoria** per arrivare a "pagato"
- Notifiche: nuovo rimborso → Admin + Cassiere; approvato/rifiutato → utente; pagato → utente + admin + cassiere

## Architettura Multi-Ruolo (31/05/2026)
**Backend**:
- Helper centralizzati: `user_has_role(user, "X")`, `user_has_any_role(user, [...])`, `_user_roles(user)`
- `_notify_users_by_role` query con `$or: [{ruolo: ...}, {ruoli: ...}]` (legacy + nuovo)
- Migrazione automatica su startup: utenti senza `ruoli` → `ruoli: [ruolo]`
- Endpoint `PUT /users/{id}/ruolo` accetta JSON `{ruoli: [...]}` (validato, dedup, iscritto-exclusive)
- Tutti i `user["ruolo"] in [...]` sostituiti con helper

**Frontend**:
- Helper `hasRole(user, role)`, `hasAnyRole(user, roles)`, `getUserRoles(user)` in `lib/utils.js`
- `RUOLO_BADGE_COLOR` mappa colori per badge per ruolo
- Sidebar mostra tutte le voci di menu in base all'unione dei ruoli
- `UtentiPage`: checkbox multipli con vincolo "iscritto esclusivo"
- Lista utenti / Profilo / Dashboard: visualizza tutti i ruoli come pillole separate

## Architettura backend (refactoring 08/06/2026)
```
backend/
├── server.py          (~2050 righe — routes + startup)
├── models_api.py      Pydantic models (User, Sede, Rimborso, ...)
├── core/
│   ├── config.py      env, paths, logger, CORS regex
│   ├── db.py          connessione MongoDB
│   ├── auth.py        JWT, password, get_current_user
│   ├── roles.py       multi-ruolo (helper, validazione)
│   ├── notifications.py  _notify_users_by_role/_user/_all_in_sede
│   ├── audit.py       _log_audit
│   └── scheduler.py   promemoria rimborsi >7gg (loop async)
├── routes/            (vuota, pronta per estrazione successiva)
└── server.py.bak      backup pre-refactoring
```
Le route HTTP sono ancora dentro `server.py` (estrazione completa pianificata in step successivo).
Tutti gli endpoint funzionano identici a prima (verified via curl).

## Sicurezza (10/06/2026)
- **MongoDB con autenticazione** username/password (configurato via `docker/.env`)
- **Security headers HTTP** (CSP, HSTS, X-Frame-Options, X-Content-Type-Options, Referrer-Policy, Permissions-Policy)
- **2FA TOTP** opzionale per admin/superadmin (compatibile Google Authenticator/Authy/1Password)
- **Backup MongoDB cifrati AES-256** (già esistente)
- **Rate limit login** 5 tentativi → lockout 15 min (già esistente)
- **JWT in cookie httpOnly + Secure + SameSite=None** (già esistente)
- **bcrypt** per password (già esistente)

## Backlog prossime sessioni
- 🟠 P1: PWA completa (service worker + install prompt)
- 🟠 P1 (prima della migrazione VPS): cifratura campo-per-campo IBAN/telefono/indirizzo con chiave in .env
- 🔵 P3: Guida interattiva primo accesso (rimandata dall'utente)
- 🟡 P2: Modulo Elezioni (v0.15.0)
- 🟡 Brochure: in attesa di conferma utente (dominio www.portale-sla.it, logo ufficiale, contatti)
- 🔵 P3: Storico versioni documenti legali side-by-side, switcher ruolo
- 🟠 P1: Filtri avanzati rimborsi (date range, stato, utente, importo)
- 🟠 P1: Promemoria rimborsi pendenti >7gg (notifiche admin/cassieri)
- 🟡 P2: PWA installabile (manifest.json + service-worker già pronti)
- 🟡 P2: GDPR (consenso privacy, export dati personali, cancellazione)
- 🟡 P2: Email integration (Resend/SendGrid: forgot-password, conferma registrazione, notifica pagamento)
- 🔵 P3: Ricerca globale, Favicon SLA, Auto-logout 30 min
- 🔵 P3: Refactoring `server.py` (>2400 righe) in moduli `routes/`
- 🔵 P3: Fase 4 multi-ruolo — rimozione campo legacy `ruolo` quando tutto stabile

## Endpoint principali
- `/api/auth/login`, `/api/auth/register`, `/api/auth/logout`, `/api/auth/me`
- `/api/sedi`, `/api/motivi-rimborso`
- `/api/rimborsi` (GET/POST/PUT)
- `/api/rimborsi/{id}/contabile`, `/ricevute`, `/ricevute-multi`, `/ricevute-spese`
- `/api/calcola-km` (Google Directions)
- `/api/annunci` (con allegato file), `/api/annunci/{id}/download`
- `/api/documenti` (upload), `/api/documenti/{id}/download`
- `/api/notifiche`, `/api/contatti` (CRUD)
- `/api/users` (lista include `ruoli` array), `/api/users/{id}/ruolo` (PUT con `{ruoli: [...]}`)
- `/api/reports/rimborsi-annuali`, `/api/reports/rimborsi-export?formato=pdf|xlsx|csv`
- `/api/audit-log`
