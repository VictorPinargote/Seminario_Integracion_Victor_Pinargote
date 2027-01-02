# app/presentation/api/routers/health.py
from fastapi import APIRouter

from app.presentation.api import metadata

router = APIRouter(tags=[metadata.SALUD])


@router.get("/health/", summary="Estado de la API")
def health_check() -> dict[str, str]:
    """Endpoint de salud — contrato idéntico al ShopAPI original (Django)."""
    return {"status": "ok", "version": "1.0"}
