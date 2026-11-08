"""Dati di esempio per le schermate della presentazione (SOLO ambiente di prova).
Uso: python seed_demo.py [seed|clean]
"""
import sys
from datetime import datetime, timedelta, timezone

import http.cookiejar

import requests
from bson import ObjectId
from dotenv import dotenv_values
from pymongo import MongoClient

sys.path.insert(0, "/app/backend")
from core.auth import hash_password  # noqa: E402
from core.iban import cifra_iban  # noqa: E402

ENV = dotenv_values("/app/backend/.env")
db = MongoClient(ENV["MONGO_URL"])[ENV["DB_NAME"]]
API = "http://localhost:8001/api"
PWD = "DemoSla2026!"
PDF = b"%PDF-1.4\n1 0 obj<<>>endobj\ntrailer<<>>\n%%EOF"
H = {"CF-Connecting-IP": "10.77.0.1"}
http.cookiejar.DefaultCookiePolicy.return_ok_secure = lambda self, cookie, request: True  # cookie Secure su localhost

SEDI = [("SLA Nazionale", "NAZ", "Roma"), ("Autostrade per l'Italia", "ASPI", "Roma"), ("Autovie Venete", "AVV", "Trieste")]
UTENTI = [
    ("mario.rossi", "Mario", "Rossi", ["delegato"], "A22"),
    ("laura.bianchi", "Laura", "Bianchi", ["segretario"], "A22"),
    ("paolo.verdi", "Paolo", "Verdi", ["cassiere"], "A22"),
    ("giulia.neri", "Giulia", "Neri", ["admin"], "A22"),
    ("anna.gallo", "Anna", "Gallo", ["iscritto"], "A22"),
    ("luca.ferri", "Luca", "Ferri", ["delegato"], "A22"),
    ("franco.esposito", "Franco", "Esposito", ["segretario"], "NAZ"),
    ("sara.romano", "Sara", "Romano", ["delegato"], "ASPI"),
    ("davide.costa", "Davide", "Costa", ["iscritto"], "AVV"),
]


def sede_id(codice):
    return str(db.sedi.find_one({"codice": codice})["_id"])


def sessione(email, password=PWD):
    s = requests.Session()
    s.headers.update(H)
    r = s.post(f"{API}/auth/login", json={"email": email, "password": password})
    r.raise_for_status()
    return s


def clean():
    ids = [str(u["_id"]) for u in db.users.find({"demo": True})]
    db.rimborsi.delete_many({"user_id": {"$in": ids}})
    db.notifiche.delete_many({"user_id": {"$in": ids}})
    db.annunci.delete_many({"demo": True})
    db.contatti.delete_many({"demo": True})
    cart = [str(c["_id"]) for c in db.cartelle.find({"demo": True})]
    db.documenti.delete_many({"cartella_id": {"$in": cart}})
    db.cartelle.delete_many({"demo": True})
    db.users.delete_many({"demo": True})
    db.sedi.delete_many({"demo": True})
    print("puliti dati demo")


def seed():
    clean()
    # Rimuove avanzi dei test (utenti non più esistenti) per schermate pulite
    vivi = {str(u["_id"]) for u in db.users.find({}, {"_id": 1})}
    db.rimborsi.delete_many({"user_id": {"$nin": list(vivi)}})
    db.annunci.delete_many({"autore_id": {"$nin": list(vivi)}})
    db.users.delete_many({"email": "pending1@test.it"})
    db.annunci.delete_many({"titolo": {"$regex": "^Test", "$options": "i"}})

    for nome, codice, citta in SEDI:
        db.sedi.insert_one({"nome": nome, "codice": codice, "indirizzo": citta, "tariffa_km": 0.35, "rimborso_pasti": 15,
                            "rimborso_autostrada": True, "demo": True})
    db.sedi.update_one({"codice": "A22"}, {"$set": {"tariffa_km": 0.38, "rimborso_pasti": 18, "email_config": {"modalita": "nessuna"}}})
    sa = sessione("superadmin@sla.it", "SlaAdmin2024!")
    sa.post(f"{API}/sedi/{sede_id('NAZ')}/marca-nazionale").raise_for_status()

    ora = datetime.now(timezone.utc)
    for i, (user, nome, cognome, ruoli, sede) in enumerate(UTENTI):
        db.users.insert_one({"email": f"{user}@demo-sla.it", "password_hash": hash_password(PWD), "nome": nome, "cognome": cognome,
                             "ruolo": ruoli[0], "ruoli": ruoli, "sede_id": sede_id(sede), "stato_approvazione": "approvato",
                             "telefono": "333 1234567", "indirizzo": "Via Roma 12, Bolzano",
                             "iban": cifra_iban("IT60X0542811101000000123456") if "delegato" in ruoli else None,
                             "privacy_accepted": True, "created_at": (ora - timedelta(days=60 - i)).isoformat(), "demo": True})
    for user, nome, cognome in [("marco.conti", "Marco", "Conti"), ("elena.ricci", "Elena", "Ricci")]:
        db.users.insert_one({"email": f"{user}@demo-sla.it", "password_hash": hash_password(PWD), "nome": nome, "cognome": cognome,
                             "ruolo": "iscritto", "ruoli": ["iscritto"], "sede_id": sede_id("A22"), "stato_approvazione": "in_attesa",
                             "created_at": (ora - timedelta(hours=5)).isoformat(), "demo": True})

    # Rimborsi del delegato
    mario = sessione("mario.rossi@demo-sla.it")
    motivi = {m["nome"]: str(m["_id"]) for m in db.motivi_rimborso.find()}
    viaggi = [
        ("RSA", "Bolzano, Via Roma 12", "Trento, Direzione Tronco A22", 58, True, 7.40, 18, "Riunione RSA di tronco"),
        ("Sede", "Bolzano, Via Roma 12", "Verona, Sede SLA", 152, True, 15.20, 0, "Incontro con la segreteria"),
        ("RSA", "Bolzano, Via Roma 12", "Bressanone, Casello A22", 41, False, 0, 0, "Assemblea lavoratori casello"),
        ("Altro", "Bolzano, Via Roma 12", "Modena, Centro Congressi", 260, True, 22.10, 25, "Corso di formazione sicurezza"),
    ]
    ids = []
    for g, (motivo, da, a, km, auto, pedaggio, pasti, note) in enumerate(viaggi):
        r = mario.post(f"{API}/rimborsi", json={"data": (ora - timedelta(days=30 - g * 7)).date().isoformat(), "motivo_id": motivi[motivo],
                                                "indirizzo_partenza": da, "indirizzo_arrivo": a, "km_andata": km, "andata_ritorno": True,
                                                "uso_autostrada": auto, "costo_autostrada": pedaggio, "importo_pasti": pasti,
                                                "numero_partecipanti_pasto": 1 if pasti else 0, "note": note})
        r.raise_for_status()
        ids.append(r.json()["id"])
    luca = sessione("luca.ferri@demo-sla.it")
    luca.post(f"{API}/rimborsi", json={"data": ora.date().isoformat(), "motivo_id": motivi["RSA"], "indirizzo_partenza": "Rovereto",
                                       "indirizzo_arrivo": "Trento, Direzione Tronco A22", "km_andata": 25, "note": "Commissione turni"}).raise_for_status()
    paolo = sessione("paolo.verdi@demo-sla.it")
    paolo.put(f"{API}/rimborsi/{ids[0]}", json={"stato": "approvato"}).raise_for_status()
    paolo.put(f"{API}/rimborsi/{ids[1]}", json={"stato": "approvato"}).raise_for_status()
    paolo.post(f"{API}/rimborsi/{ids[1]}/contabile", files={"file": ("bonifico.pdf", PDF, "application/pdf")}).raise_for_status()
    paolo.put(f"{API}/rimborsi/{ids[2]}", json={"stato": "rifiutato", "note_admin": "Manca la convocazione"}).raise_for_status()

    # Cartelle e documenti
    giulia = sessione("giulia.neri@demo-sla.it")
    for nome, invio, files in [("Contratti e accordi", "si", ["CCNL Autostrade 2025.pdf", "Accordo turni estate.pdf"]),
                               ("Verbali RSA", "no", ["Verbale riunione maggio.pdf"]),
                               ("Moduli", "no", ["Modulo ferie.pdf", "Richiesta permesso sindacale.pdf"])]:
        c = giulia.post(f"{API}/cartelle", json={"nome": nome})
        c.raise_for_status()
        cid = c.json()["id"]
        db.cartelle.update_one({"_id": ObjectId(cid)}, {"$set": {"demo": True, "invio_email": invio}})
        for f in files:
            giulia.post(f"{API}/documenti", data={"nome": f.replace(".pdf", ""), "cartella_id": cid},
                        files={"file": (f, PDF, "application/pdf")}).raise_for_status()

    # Comunicati
    laura = sessione("laura.bianchi@demo-sla.it")
    franco = sessione("franco.esposito@demo-sla.it")
    for s, titolo, testo, dest in [
        (laura, "Assemblea RSA tronco Trento", "Martedì 15 luglio alle 17:00 presso la sala riunioni di Trento.\nOrdine del giorno: turni estivi e straordinari.", None),
        (franco, "Congresso Nazionale SLA - 23 giugno", "Il Congresso Nazionale si terrà il 23 giugno.\nTutte le RSA sono invitate a partecipare.", "rsa"),
        (franco, "Rinnovo contrattuale: aggiornamento", "Si è concluso il primo incontro con le associazioni datoriali. Seguiranno aggiornamenti.", "tutti"),
        (laura, "Nuovi orari della segreteria", "Da lunedì la segreteria è aperta dal lunedì al venerdì, 9:00-13:00.", None),
    ]:
        data = {"titolo": titolo, "contenuto": testo}
        if dest:
            data["destinatari"] = dest
        r = s.post(f"{API}/annunci", data=data)
        r.raise_for_status()
        db.annunci.update_one({"_id": ObjectId(r.json()["id"])}, {"$set": {"demo": True}})
    for titolo, tipo, valore in [("Segreteria A22", "email", "segreteria@sla-a22.it"), ("WhatsApp delegati", "whatsapp", "+39 333 1234567")]:
        r = laura.post(f"{API}/contatti", json={"titolo": titolo, "tipo": tipo, "valore": valore})
        r.raise_for_status()
        db.contatti.update_one({"_id": ObjectId(r.json()["id"])}, {"$set": {"demo": True}})
    db.sedi.update_one({"codice": "A22"}, {"$set": {"email_config": {"modalita": "smtp", "smtp_host": "smtps.aruba.it", "smtp_port": 465, "smtp_tls": "ssl",
                                                                    "smtp_user": "segreteria@sla-a22.it"}, "email_contatto": "segreteria@sla-a22.it"}})
    print("dati demo creati. Password utenti demo:", PWD)


if __name__ == "__main__":
    clean() if sys.argv[1:] == ["clean"] else seed()
