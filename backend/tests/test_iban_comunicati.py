"""IBAN cifrato nel database e destinatari/visibilità dei comunicati (sede e Nazionale)."""
import uuid

import pytest
import requests
from bson import ObjectId

from core.auth import hash_password
from tests.conftest import PUBLIC, mongo_db

API = f"{PUBLIC}/api"
TAG = uuid.uuid4().hex[:6]
PWD = "Test!Pass123"
IBAN = "IT60X0542811101000000123456"


def _login(email, password=PWD):
    s = requests.Session()
    r = s.post(f"{API}/auth/login", json={"email": email, "password": password})
    assert r.status_code == 200, r.text
    return s


@pytest.fixture(scope="module")
def env():
    db = mongo_db()
    naz_prec = db.sedi.find_one({"is_nazionale": True})
    sN = str(db.sedi.insert_one({"nome": f"TEST_Naz_{TAG}", "codice": f"N{TAG}"}).inserted_id)
    sA = str(db.sedi.insert_one({"nome": f"TEST_A_{TAG}", "codice": f"A{TAG}"}).inserted_id)
    sB = str(db.sedi.insert_one({"nome": f"TEST_B_{TAG}", "codice": f"B{TAG}"}).inserted_id)
    sa = _login("superadmin@sla.it", "SlaAdmin2024!")
    assert sa.post(f"{API}/sedi/{sN}/marca-nazionale").status_code == 200
    u = {}
    for k, ruoli, sede in [("segnaz", ["segretario"], sN), ("isnaz", ["iscritto"], sN), ("sega", ["segretario"], sA),
                           ("dela", ["delegato", "cassiere"], sA), ("isa", ["iscritto"], sA), ("segdelb", ["segretario", "delegato"], sB),
                           ("isb", ["iscritto"], sB)]:
        email = f"test_c{k}_{TAG}@example.com"
        db.users.insert_one({"email": email, "password_hash": hash_password(PWD), "nome": k, "cognome": "T", "ruolo": ruoli[0],
                             "ruoli": ruoli, "sede_id": sede, "stato_approvazione": "approvato", "created_at": "2026-01-01T00:00:00+00:00"})
        u[k] = email
    yield {"db": db, "u": u, "sA": sA, "sN": sN}
    db.annunci.delete_many({"titolo": {"$regex": f"^TEST_{TAG}"}})
    ids = [str(x["_id"]) for x in db.users.find({"email": {"$regex": f"_{TAG}@example.com$"}})]
    db.notifiche.delete_many({"user_id": {"$in": ids}})
    db.users.delete_many({"email": {"$regex": f"_{TAG}@example.com$"}})
    if naz_prec:
        sa.post(f"{API}/sedi/{naz_prec['_id']}/marca-nazionale")
    db.sedi.delete_many({"codice": {"$in": [f"N{TAG}", f"A{TAG}", f"B{TAG}"]}})


def _ricevuti(env, annuncio_id):
    ids = {n["user_id"] for n in env["db"].notifiche.find({"annuncio_id": annuncio_id})}
    return {x["email"] for x in env["db"].users.find({"_id": {"$in": [ObjectId(i) for i in ids]}})}


def _pubblica(s, titolo, destinatari=None):
    data = {"titolo": f"TEST_{TAG}_{titolo}", "contenuto": "Testo\nsu due righe"}
    if destinatari:
        data["destinatari"] = destinatari
    r = s.post(f"{API}/annunci", data=data)
    assert r.status_code == 200, r.text
    return r.json()


def _vede(email, annuncio_id):
    return any(a["id"] == annuncio_id for a in _login(email).get(f"{API}/annunci").json())


class TestIban:
    def test_iban_salvato_cifrato_e_letto_in_chiaro(self, env):
        s = _login(env["u"]["dela"])
        me = s.get(f"{API}/auth/me").json()
        assert s.put(f"{API}/users/{me['id']}", json={"iban": IBAN}).status_code == 200
        grezzo = env["db"].users.find_one({"email": env["u"]["dela"]})["iban"]
        assert grezzo.startswith("enc:") and IBAN not in grezzo
        assert s.get(f"{API}/auth/me").json()["iban"] == IBAN
        audit = env["db"].audit_log.find_one({"target_id": me["id"], "new_value": {"$regex": "^IBAN"}}, sort=[("_id", -1)])
        assert audit and IBAN not in audit["new_value"] and audit["new_value"].endswith("3456")

    def test_migrazione_iban_in_chiaro(self, env):
        import asyncio
        from motor.motor_asyncio import AsyncIOMotorClient
        import os
        from core.iban import leggi_iban, migra_iban_in_chiaro
        env["db"].users.update_one({"email": env["u"]["segdelb"]}, {"$set": {"iban": IBAN}})

        async def run():
            mdb = AsyncIOMotorClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
            return await migra_iban_in_chiaro(mdb)
        loop = asyncio.new_event_loop()
        try:
            assert loop.run_until_complete(run()) >= 1
        finally:
            loop.close()
            asyncio.set_event_loop(asyncio.new_event_loop())
        grezzo = env["db"].users.find_one({"email": env["u"]["segdelb"]})["iban"]
        assert grezzo.startswith("enc:") and leggi_iban(grezzo) == IBAN


class TestComunicati:
    def test_comunicato_sede_solo_iscritti_sede(self, env):
        a = _pubblica(_login(env["u"]["sega"]), "sede")
        assert a["destinatari"] == "sede"
        assert _ricevuti(env, a["id"]) == {env["u"]["dela"], env["u"]["isa"]}
        assert _vede(env["u"]["isa"], a["id"]) and not _vede(env["u"]["isb"], a["id"])

    def test_nazionale_segretari(self, env):
        a = _pubblica(_login(env["u"]["segnaz"]), "segretari", "segretari")
        assert _ricevuti(env, a["id"]) >= {env["u"]["sega"], env["u"]["segdelb"]}
        assert not _ricevuti(env, a["id"]) & {env["u"]["dela"], env["u"]["isa"], env["u"]["isb"], env["u"]["isnaz"]}
        assert _vede(env["u"]["sega"], a["id"]) and not _vede(env["u"]["isa"], a["id"]) and not _vede(env["u"]["dela"], a["id"])

    def test_nazionale_rsa_senza_doppioni(self, env):
        a = _pubblica(_login(env["u"]["segnaz"]), "rsa", "rsa")
        notifiche = list(env["db"].notifiche.find({"annuncio_id": a["id"]}))
        assert len(notifiche) == len({n["user_id"] for n in notifiche})
        r = _ricevuti(env, a["id"])
        assert {env["u"]["sega"], env["u"]["dela"], env["u"]["segdelb"]} <= r
        assert not r & {env["u"]["isa"], env["u"]["isb"]}
        assert _vede(env["u"]["dela"], a["id"]) and not _vede(env["u"]["isb"], a["id"])

    def test_nazionale_tutti(self, env):
        a = _pubblica(_login(env["u"]["segnaz"]), "tutti", "tutti")
        r = _ricevuti(env, a["id"])
        assert {env["u"]["isa"], env["u"]["isb"], env["u"]["isnaz"], env["u"]["dela"]} <= r
        assert env["u"]["segnaz"] not in r
        assert _vede(env["u"]["isb"], a["id"])

    def test_nazionale_solo_nazionale(self, env):
        a = _pubblica(_login(env["u"]["segnaz"]), "naz", "nazionale")
        assert _ricevuti(env, a["id"]) == {env["u"]["isnaz"]}
        assert not _vede(env["u"]["isa"], a["id"])

    def test_destinatari_non_validi(self, env):
        r = _login(env["u"]["segnaz"]).post(f"{API}/annunci", data={"titolo": f"TEST_{TAG}_x", "contenuto": "x", "destinatari": "boh"})
        assert r.status_code == 400

    def test_template_email_comunicato(self):
        from core import email as mail
        oggetto, html = mail.tpl_comunicato({"nome": "Mario"}, "Sciopero", "Riga 1\n<script>x</script>", "Segreteria")
        assert "Sciopero" in oggetto and "<br>" in html and "<script>" not in html
        mail._assert_safe_email(oggetto, html)
