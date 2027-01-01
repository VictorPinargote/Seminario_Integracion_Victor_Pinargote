# app/presentation/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.infrastructure.config import settings
from app.presentation.api import metadata
from app.presentation.api.error_handlers import register_exception_handlers
from app.presentation.api.metadata import errores
from app.presentation.api.routers import (
    auth,
    categories,
    debug,
    emails,
    health,
    orders,
    products,
    root,
    users,
)

app = FastAPI(
    title=metadata.TITULO,
    description=metadata.DESCRIPCION,
    version=metadata.VERSION,
    contact={"name": metadata.ESTUDIANTE, "url": metadata.REPOSITORIO},
    openapi_tags=metadata.TAGS,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

register_exception_handlers(app)

app.include_router(root.router)
app.include_router(health.router, prefix="/api")
app.include_router(debug.router, prefix="/api")
app.include_router(auth.router, prefix="/api", responses=errores(400, 401))
app.include_router(categories.router, prefix="/api", responses=errores(400, 401, 403, 404))
app.include_router(products.router, prefix="/api", responses=errores(400, 401, 403, 404))
app.include_router(orders.router, prefix="/api", responses=errores(400, 401, 403, 404))
app.include_router(users.router, prefix="/api", responses=errores(400, 401, 403, 404))
app.include_router(emails.router, prefix="/api", responses=errores(400, 401, 403))

settings.MEDIA_ROOT.mkdir(parents=True, exist_ok=True)
app.mount(settings.MEDIA_URL, StaticFiles(directory=settings.MEDIA_ROOT), name="media")
