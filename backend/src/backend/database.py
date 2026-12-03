"""Conexión a la base de datos SQLite (huellas_wanka.db) con SQLAlchemy 2.x."""
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

BASE_DIR = Path(__file__).resolve().parents[2]
DB_PATH = BASE_DIR / "huellas_wanka.db"
SQLALCHEMY_DATABASE_URL = f"sqlite:///{DB_PATH}"


class Base(DeclarativeBase):
    """Clase base de todos los modelos ORM."""


engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
)

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


def get_db():
    """Dependencia de FastAPI que provee una sesión de base de datos y siempre la cierra."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()