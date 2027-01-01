# app/presentation/api/metadata.py
"""Identidad del proyecto y textos de la documentación OpenAPI (/docs y /redoc)."""

ESTUDIANTE = "Victor Joel Pinargote Alvarez"
PROYECTO = "ShopAPI"
VERSION = "1.0.0"
ASIGNATURA = "Seminario de Integración"
PARALELO = "A"
DOCENTE = "Ing. Francisco Javier Higuera González"
REPOSITORIO = "https://github.com/VictorPinargote/Seminario_Integracion_Victor_Pinargote"
TUTORIAL = "https://francisco-higuera.site/tutorials/shopapi-en-fastapi"

TITULO = f"{PROYECTO} - {ESTUDIANTE}"
DESCRIPCION = f"""
API REST de una tienda en línea: autenticación con JWT, categorías, productos, pedidos,
usuarios, imágenes y notificaciones por correo.

**Estudiante:** {ESTUDIANTE}

**Asignatura:** {ASIGNATURA}, paralelo "{PARALELO}"

**Docente:** {DOCENTE}

Está organizada con Clean Architecture (dominio, aplicación, infraestructura y presentación)
y conserva el contrato de la ShopAPI original.

**Cómo probarla:** registra una cuenta, copia el valor de `access` y pégalo
en el botón **Authorize**.
"""

INICIO = "Inicio"
SALUD = "Salud"
DEPURACION = "Depuración"
AUTENTICACION = "Autenticación"
CATEGORIAS = "Categorías"
PRODUCTOS = "Productos"
PEDIDOS = "Pedidos"
USUARIOS = "Usuarios"
CORREOS = "Correos"

TAGS = [
    {"name": INICIO, "description": "Datos del estudiante y del proyecto."},
    {"name": SALUD, "description": "Comprobación de que la API está en línea."},
    {
        "name": AUTENTICACION,
        "description": "Registro, sesión con JWT y recuperación de contraseña.",
    },
    {"name": CATEGORIAS, "description": "Categorías del catálogo. Escribir requiere ser staff."},
    {
        "name": PRODUCTOS,
        "description": "Catálogo, inventario e imágenes. Escribir requiere ser staff.",
    },
    {"name": PEDIDOS, "description": "Pedidos: cada cliente ve los suyos; staff los ve todos."},
    {"name": USUARIOS, "description": "Perfil propio y administración de cuentas (staff)."},
    {"name": CORREOS, "description": "Notificaciones por correo (staff)."},
    {"name": DEPURACION, "description": "Respuesta de ejemplo, sin datos reales."},
]

_ERRORES = {
    400: "Regla de negocio incumplida.",
    401: "Falta el token o no es válido.",
    403: "Se necesita una cuenta de staff.",
    404: "El recurso no existe.",
}


def errores(*codigos: int) -> dict[int | str, dict]:
    """Respuestas de error documentadas en OpenAPI para un router."""
    return {codigo: {"description": _ERRORES[codigo]} for codigo in codigos}
