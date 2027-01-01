# app/presentation/api/routers/debug.py
from datetime import datetime, timezone

from fastapi import APIRouter

from app.presentation.api import metadata
from app.presentation.api.schemas.user import UserOut

router = APIRouter(tags=[metadata.DEPURACION])


@router.get("/_debug/users-sample/", summary="Usuario de ejemplo", response_model=UserOut)
def users_sample() -> UserOut:
    """Devuelve un usuario ficticio para comprobar el formato de las respuestas."""
    return UserOut(
        id=999,
        username="usuario_demo",
        email="demo@shopapi.test",
        first_name="Demo",
        last_name="ShopAPI",
        is_staff=False,
        is_active=True,
        date_joined=datetime.now(timezone.utc),
    )
