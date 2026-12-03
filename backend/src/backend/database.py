"""Conexión a SQL Server (HuellasWankaDB) con SQLAlchemy 2.x y pyodbc."""
from urllib.parse import quote_plus

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from backend.config import DB_DRIVER, DB_NAME, DB_PASSWORD, DB_SERVER, DB_USER


def _construir_url() -> str:
    """Arma la cadena de conexión ODBC: autenticación SQL si hay usuario, si no Windows."""
    partes = [
        f"DRIVER={{{DB_DRIVER}}}",
        f"SERVER={DB_SERVER}",
        f"DATABASE={DB_NAME}",
        "TrustServerCertificate=yes",
    ]
    if DB_USER and DB_PASSWORD:
        partes += [f"UID={DB_USER}", f"PWD={DB_PASSWORD}"]
    else:
        partes.append("Trusted_Connection=yes")
    return "mssql+pyodbc:///?odbc_connect=" + quote_plus(";".join(partes))


SQLALCHEMY_DATABASE_URL = _construir_url()


class Base(DeclarativeBase):
    """Clase base de todos los modelos ORM."""


engine = create_engine(SQLALCHEMY_DATABASE_URL, pool_pre_ping=True)

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


def get_db():
    """Dependencia de FastAPI que provee una sesión de base de datos y siempre la cierra."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
