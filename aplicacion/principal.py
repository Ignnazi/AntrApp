from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from .bd import iniciar_bd
from .configuracion import DIRECTORIO_ESTATICOS, NOMBRE_APP, VERSION_APP
from .rutas import api, vistas


@asynccontextmanager
async def ciclo_vida(_aplicacion: FastAPI):
    iniciar_bd()
    yield


aplicacion = FastAPI(title=NOMBRE_APP, version=VERSION_APP, lifespan=ciclo_vida)

aplicacion.mount(
    "/estaticos",
    StaticFiles(directory=str(DIRECTORIO_ESTATICOS)),
    name="estaticos",
)
aplicacion.include_router(vistas.enrutador)
aplicacion.include_router(api.enrutador)
