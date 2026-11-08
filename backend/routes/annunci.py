"""
routes/annunci.py
Bacheca/comunicati: CRUD + download allegati.
"""
import uuid
from datetime import datetime, timezone
from typing import Optional

from bson import ObjectId
from fastapi import APIRouter, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse

from core.auth import get_current_user
from core.db import db
from core.storage import delete_upload, get_local_path, require_ext, save_upload
from core import email as mail
from core.notifications import _notify_users
from core.roles import (
    get_sede_nazionale_id,
    is_sede_nazionale_member,
    user_has_any_role,
    user_has_role,
)

router = APIRouter()

# Pubblico dei comunicati del Nazionale: ruoli che li ricevono (None = tutti)
RUOLI_DESTINATARI = {"nazionale": None, "segretari": ["segretario"], "rsa": ["segretario", "delegato"], "tutti": None}
ETICHETTE_DESTINATARI = {"nazionale": "Solo Nazionale", "segretari": "Solo Segretari", "rsa": "RSA (Segretari e Delegati)", "tutti": "Tutti gli iscritti"}


def filtro_destinatari_comunicato(sede_id: Optional[str], ruoli: Optional[list], autore_id: str) -> dict:
    """Utenti attivi che ricevono il comunicato: ogni persona una sola volta, anche con più ruoli."""
    query = {"_id": {"$ne": ObjectId(autore_id)}, "disabled": {"$ne": True}, "stato_approvazione": {"$ne": "in_attesa"}}
    if sede_id:
        query["sede_id"] = sede_id
    if ruoli:
        query["$or"] = [{"ruoli": {"$in": ruoli}}, {"ruolo": {"$in": ruoli}}]
    return query


@router.get("/annunci")
async def get_annunci(request: Request):
    user = await get_current_user(request)

    query = {}
    if not user_has_any_role(user, ["superadmin", "superuser"]):
        miei_ruoli = user.get("ruoli") or [user.get("ruolo")]
        query["$or"] = [
            {"sede_id": user.get("sede_id")},
            {"sede_id": None, "ruoli_destinatari": None},
            {"sede_id": None, "ruoli_destinatari": {"$in": miei_ruoli}},
            {"autore_id": user["id"]},
        ]
        if await is_sede_nazionale_member(user, roles=["admin", "segretario", "segreteria"]):
            query["$or"].append({"sede_id": None})

    annunci = []
    async for annuncio in db.annunci.find(query).sort("created_at", -1).limit(50):
        annuncio["id"] = str(annuncio["_id"])
        annuncio.pop("_id")
        annunci.append(annuncio)

    return annunci


@router.post("/annunci")
async def create_annuncio(
    request: Request,
    titolo: str = Form(...),
    contenuto: str = Form(...),
    link_documento: Optional[str] = Form(None),
    solo_nazionale: Optional[bool] = Form(False),
    destinatari: Optional[str] = Form(None),
    file: Optional[UploadFile] = File(None),
):
    user = await get_current_user(request)

    if not user_has_any_role(user, ["segreteria", "segretario", "admin", "superadmin"]):
        raise HTTPException(status_code=403, detail="Permessi insufficienti")

    if link_documento and not link_documento.strip().lower().startswith(("http://", "https://")):
        raise HTTPException(status_code=400, detail="Il link deve iniziare con http:// o https://")

    allegato_filename = None
    allegato_path = None

    if file and file.filename:
        if file.content_type not in ["application/pdf", "image/jpeg", "image/png", "image/jpg"]:
            raise HTTPException(status_code=400, detail="Formato file non supportato (solo PDF, JPG, PNG)")

        content = await file.read()
        if len(content) > 5 * 1024 * 1024:
            raise HTTPException(status_code=400, detail="File troppo grande. Max 5MB")

        file_id = str(uuid.uuid4())
        ext = require_ext(content)
        stored_name = f"annuncio_{file_id}.{ext}"
        await save_upload(stored_name, content)

        allegato_filename = file.filename
        allegato_path = stored_name

    # v0.14.0: Sede Nazionale — broadcast automatico se autore è del Nazionale
    # (a meno che non spunti "solo_nazionale" per limitare visibilità ai membri Nazionale).
    is_naz = await is_sede_nazionale_member(user, roles=["admin", "segretario", "segreteria"])
    sede_nazionale_id = await get_sede_nazionale_id()

    da_nazionale = user_has_role(user, "superadmin") or is_naz
    if da_nazionale:
        destinatari = destinatari or ("nazionale" if solo_nazionale else "tutti")
        if destinatari not in RUOLI_DESTINATARI:
            raise HTTPException(status_code=400, detail="Destinatari non validi")
        if destinatari == "nazionale" and not sede_nazionale_id:
            raise HTTPException(status_code=400, detail="Nessuna Sede Nazionale configurata")
        target_sede_id = sede_nazionale_id if destinatari == "nazionale" else None
        broadcast_nazionale = destinatari != "nazionale"
    else:
        destinatari = "sede"
        target_sede_id = user.get("sede_id")  # sede locale
        broadcast_nazionale = False
    ruoli_destinatari = RUOLI_DESTINATARI.get(destinatari)

    annuncio_doc = {
        "titolo": titolo,
        "contenuto": contenuto,
        "link_documento": link_documento if link_documento else None,
        "allegato_filename": allegato_filename,
        "allegato_path": allegato_path,
        "sede_id": target_sede_id,
        "broadcast_nazionale": broadcast_nazionale,
        "destinatari": destinatari,
        "destinatari_label": ETICHETTE_DESTINATARI.get(destinatari),
        "ruoli_destinatari": ruoli_destinatari,
        "autore_id": user["id"],
        "autore_nome": f"{user['nome']} {user['cognome']}",
        "autore_sede_id": user.get("sede_id"),
        "created_at": datetime.now(timezone.utc).isoformat(),
    }

    result = await db.annunci.insert_one(annuncio_doc)
    annuncio_doc["id"] = str(result.inserted_id)
    annuncio_doc.pop("_id", None)

    utenti = [u async for u in db.users.find(
        filtro_destinatari_comunicato(target_sede_id, ruoli_destinatari, user["id"]),
        {"email": 1, "nome": 1, "sede_id": 1},
    )]
    await _notify_users(
        [str(u["_id"]) for u in utenti],
        {
            "sede_id": annuncio_doc["sede_id"],
            "tipo": "annuncio",
            "titolo": "Nuovo comunicato in bacheca",
            "messaggio": f"{annuncio_doc['autore_nome']}: {titolo}",
            "annuncio_id": annuncio_doc["id"],
        },
    )
    # Email sempre: dalla casella della concessionaria, o da quella del Nazionale per i suoi comunicati
    mittente = await db.sedi.find_one({"is_nazionale": True}) if da_nazionale else None
    mail.invia_email_a_molti(
        utenti,
        lambda u: mail.tpl_comunicato(u, titolo, contenuto, annuncio_doc["autore_nome"]),
        sede=mittente,
    )

    return annuncio_doc


@router.get("/annunci/{annuncio_id}/download")
async def download_allegato_annuncio(annuncio_id: str, request: Request):
    user = await get_current_user(request)

    annuncio = await db.annunci.find_one({"_id": ObjectId(annuncio_id)})
    if not annuncio:
        raise HTTPException(status_code=404, detail="Annuncio non trovato")

    if not annuncio.get("allegato_path"):
        raise HTTPException(status_code=404, detail="Nessun allegato per questo annuncio")

    if not user_has_any_role(user, ["superadmin", "superuser"]):
        if annuncio.get("sede_id") and annuncio["sede_id"] != user.get("sede_id"):
            raise HTTPException(status_code=403, detail="Non autorizzato")

    filepath = await get_local_path(annuncio["allegato_path"])
    if not filepath:
        raise HTTPException(status_code=404, detail="File non trovato")

    return FileResponse(filepath, filename=annuncio.get("allegato_filename", "allegato"))


@router.delete("/annunci/{annuncio_id}")
async def delete_annuncio(annuncio_id: str, request: Request):
    user = await get_current_user(request)

    if not user_has_any_role(user, ["segreteria", "segretario", "admin", "superadmin"]):
        raise HTTPException(status_code=403, detail="Permessi insufficienti")

    annuncio = await db.annunci.find_one({"_id": ObjectId(annuncio_id)})
    if not annuncio:
        raise HTTPException(status_code=404, detail="Annuncio non trovato")

    if annuncio.get("allegato_path"):
        await delete_upload(annuncio["allegato_path"])

    await db.annunci.delete_one({"_id": ObjectId(annuncio_id)})

    return {"message": "Annuncio eliminato"}
