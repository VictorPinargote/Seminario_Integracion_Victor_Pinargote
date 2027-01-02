# app/presentation/api/request_parsing.py
"""Frontera HTTP para los PATCH que aceptan JSON o multipart/form-data.
Convierte el `UploadFile` de Starlette en el `UploadedFile` del dominio y
valida los campos con Pydantic, para que un dato mal formado responda 422."""

from json import JSONDecodeError
from typing import Any

from fastapi import Request
from fastapi.exceptions import RequestValidationError
from pydantic import BaseModel, ValidationError
from starlette.datastructures import UploadFile as StarletteUploadFile

from app.domain.entities.uploaded_file import UploadedFile


async def leer_cambios(
    request: Request, schema: type[BaseModel], campo_archivo: str
) -> tuple[dict[str, Any], UploadedFile | None]:
    archivo: UploadedFile | None = None

    if request.headers.get("content-type", "").startswith("multipart/form-data"):
        form = await request.form()
        # Un campo de texto vacío equivale a no enviarlo.
        datos: Any = {campo: form[campo] for campo in schema.model_fields if form.get(campo)}
        subido = form.get(campo_archivo)
        if isinstance(subido, StarletteUploadFile):
            archivo = UploadedFile(
                filename=subido.filename or "",
                content_type=subido.content_type or "",
                content=await subido.read(),
            )
    else:
        try:
            datos = await request.json()
        except (JSONDecodeError, UnicodeDecodeError) as exc:
            raise RequestValidationError(
                [
                    {
                        "type": "json_invalid",
                        "loc": ("body",),
                        "msg": "JSON decode error",
                        "input": {},
                    }
                ]
            ) from exc

    try:
        validado = schema.model_validate(datos)
    except ValidationError as exc:
        raise RequestValidationError(
            [{**error, "loc": ("body", *error["loc"])} for error in exc.errors()]
        ) from exc

    # Ninguna columna editable admite NULL: un null explícito se ignora.
    return validado.model_dump(exclude_unset=True, exclude_none=True), archivo


def documentar_cuerpo(schema: type[BaseModel], campo_archivo: str) -> dict[str, Any]:
    """`openapi_extra` para que Swagger UI muestre las dos formas de enviar el PATCH."""
    json_schema = schema.model_json_schema()
    form_schema = {
        **json_schema,
        "properties": {
            # Ejemplo vacío: si no, Swagger UI rellena el formulario con "string" y 0, y al
            # subir solo una imagen sobrescribiría los demás campos.
            **{
                campo: {**definicion, "example": ""}
                for campo, definicion in json_schema["properties"].items()
            },
            campo_archivo: {"type": "string", "format": "binary"},
        },
    }
    return {
        "requestBody": {
            "required": True,
            "content": {
                "application/json": {"schema": json_schema},
                "multipart/form-data": {"schema": form_schema},
            },
        }
    }
