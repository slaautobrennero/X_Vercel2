"""Cifratura dell'IBAN nel database (stessa chiave delle password SMTP: derivata da JWT_SECRET)."""
from typing import Optional

from cryptography.fernet import InvalidToken

from .config import logger
from .email import cifra, decifra

PREFISSO = "enc:"


def cifra_iban(valore: Optional[str]) -> Optional[str]:
    if not valore:
        return valore
    return valore if valore.startswith(PREFISSO) else PREFISSO + cifra(valore)


def leggi_iban(valore: Optional[str]) -> Optional[str]:
    if not valore or not valore.startswith(PREFISSO):
        return valore
    try:
        return decifra(valore[len(PREFISSO):])
    except InvalidToken:
        logger.error("IBAN non decifrabile: JWT_SECRET è stato cambiato?")
        return None


def maschera_iban(valore: Optional[str]) -> str:
    return f"****{valore[-4:]}" if valore else "-"


async def migra_iban_in_chiaro(db) -> int:
    n = 0
    async for u in db.users.find({"iban": {"$type": "string", "$not": {"$regex": f"^{PREFISSO}"}, "$ne": ""}}, {"iban": 1}):
        await db.users.update_one({"_id": u["_id"]}, {"$set": {"iban": cifra_iban(u["iban"])}})
        n += 1
    # Anche il registro attività non deve contenere IBAN in chiaro
    for campo in ("old_value", "new_value"):
        async for a in db.audit_log.find({campo: {"$regex": "^IBAN (?!\\*\\*\\*\\*|-$)"}}, {campo: 1}):
            await db.audit_log.update_one({"_id": a["_id"]}, {"$set": {campo: f"IBAN {maschera_iban(a[campo][5:])}"}})
    return n
