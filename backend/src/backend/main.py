"""Punto de entrada de la API Huellas Wanka (FastAPI)."""
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy import select

from backend.apis import auth, catalogos, reportes, usuarios
from backend.config import UPLOADS_DIR
from backend.database import Base, SessionLocal, engine
from backend.models.models import Distrito, EstadoAtencion, Rol, TipoResiduo


def _inicializar_datos() -> None:
    """Crea tablas y siembra catálogos básicos si la base SQLite está vacía."""
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        if not db.scalar(select(Rol.id)):
            db.add_all([
                Rol(id=1, nombre="Ciudadano", descripcion="Usuario que reporta puntos críticos"),
                Rol(id=2, nombre="Administrador", descripcion="Gestor de reportes y cuadrillas"),
            ])
        if not db.scalar(select(EstadoAtencion.id)):
            db.add_all([
                EstadoAtencion(id=1, nombre="Pendiente"),
                EstadoAtencion(id=2, nombre="En Proceso"),
                EstadoAtencion(id=3, nombre="Recuperado"),
            ])
        if not db.scalar(select(Distrito.id)):
            db.add_all([
                Distrito(nombre="Huancayo"),
                Distrito(nombre="El Tambo"),
                Distrito(nombre="Chilca"),
                Distrito(nombre="Pilcomayo"),
                Distrito(nombre="Huancán"),
                Distrito(nombre="San Agustín de Cajas"),
            ])
        if not db.scalar(select(TipoResiduo.id)):
            db.add_all([
                TipoResiduo(nombre="Basura Domiciliaria", descripcion="Bolsas y desechos comunes"),
                TipoResiduo(nombre="Desmonte y Construcción", descripcion="Escombros, tierra y ladrillos"),
                TipoResiduo(nombre="Residuos Plásticos", descripcion="Botellas, envases y plásticos"),
                TipoResiduo(nombre="Maleza y Poda", descripcion="Ramas, hojas y restos de jardín"),
                TipoResiduo(nombre="Residuos Peligrosos", descripcion="Llantas, baterías, electrónicos"),
            ])
        db.commit()
    finally:
        db.close()


@asynccontextmanager
async def lifespan(aplicacion: FastAPI):
    """Asegura el directorio de uploads y la base de datos SQLite al arrancar."""
    os.makedirs(UPLOADS_DIR, exist_ok=True)
    _inicializar_datos()
    yield


app = FastAPI(
    title="Huellas Wanka",
    description="API para reportar y dar seguimiento a puntos críticos de basura y desmontes en Huancayo.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

os.makedirs(UPLOADS_DIR, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=UPLOADS_DIR), name="uploads")

app.include_router(auth.router)
app.include_router(catalogos.router)
app.include_router(reportes.router)
app.include_router(usuarios.router)


def main() -> None:
    """Ejecuta el servidor de desarrollo con uvicorn."""
    import uvicorn

    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=True)