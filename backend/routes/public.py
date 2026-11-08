"""
routes/public.py
Endpoint pubblici (no auth richiesta): versione, healthcheck.
"""
from fastapi import APIRouter

router = APIRouter()

APP_VERSION = "0.14.7-beta"
APP_BUILD_DATE = "2026-06-20"
APP_RELEASE_NAME = "IBAN cifrato ed email dei comunicati"


@router.get("/health")
async def health():
    """
    GET /api/health
    Healthcheck usato dal container Docker (HEALTHCHECK del Dockerfile).
    Deve restare estremamente leggero: nessuna query DB o chiamata esterna.
    """
    return {"status": "ok"}


@router.get("/version")
async def get_version():
    """
    GET /api/version
    Restituisce versione applicazione (pubblico, no auth).
    Utile per verificare che frontend e backend siano allineati dopo deploy.
    """
    return {
        "version": APP_VERSION,
        "build_date": APP_BUILD_DATE,
        "release_name": APP_RELEASE_NAME,
    }
