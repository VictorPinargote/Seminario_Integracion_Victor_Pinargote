# app/presentation/api/routers/root.py
from fastapi import APIRouter

from app.presentation.api import metadata
from app.presentation.api.schemas.info import AboutOut, InfoOut

router = APIRouter(tags=[metadata.INICIO])


@router.get("/", response_model=InfoOut, summary="Identidad del proyecto")
def root() -> InfoOut:
    """Devuelve el nombre completo del estudiante, el nombre del proyecto y la versión."""
    return InfoOut(
        estudiante=metadata.ESTUDIANTE, proyecto=metadata.PROYECTO, version=metadata.VERSION
    )


@router.get("/about", response_model=AboutOut, summary="Acerca del proyecto")
def about() -> AboutOut:
    """Amplía la identidad con la asignatura, el docente, el repositorio y el tutorial."""
    return AboutOut(
        estudiante=metadata.ESTUDIANTE,
        proyecto=metadata.PROYECTO,
        version=metadata.VERSION,
        asignatura=metadata.ASIGNATURA,
        paralelo=metadata.PARALELO,
        docente=metadata.DOCENTE,
        descripcion="API REST de una tienda en línea con FastAPI y Clean Architecture.",
        repositorio=metadata.REPOSITORIO,
        tutorial=metadata.TUTORIAL,
    )
