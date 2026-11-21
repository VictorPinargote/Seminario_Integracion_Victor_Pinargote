from fastapi import FastAPI
from routers.hello_word_MP import router
from routers.tasks_router_MP import expedientes_router

app = FastAPI(title="Expedientes Policiales - Hernan Varas")
app.include_router(router)
app.include_router(expedientes_router)
