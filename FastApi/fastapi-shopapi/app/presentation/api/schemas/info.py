# app/presentation/api/schemas/info.py
from pydantic import BaseModel


class InfoOut(BaseModel):
    estudiante: str
    proyecto: str
    version: str


class AboutOut(InfoOut):
    asignatura: str
    paralelo: str
    docente: str
    descripcion: str
    repositorio: str
    tutorial: str
