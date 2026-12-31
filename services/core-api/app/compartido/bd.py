"""Conexión a PostgreSQL/Supabase mediante SQLAlchemy 2 y psycopg."""

from collections.abc import Generator

from sqlalchemy import create_engine, text
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.compartido.config import obtener_configuracion


class BaseORM(DeclarativeBase):
    """Base declarativa para los modelos ORM en las capas de infraestructura."""


def normalizar_database_url(url: str) -> str:
    """Asegura el dialecto postgresql+psycopg:// (psycopg v3) sin requerir psycopg2."""
    limpia = url.strip()
    if limpia.startswith("postgres://"):
        return "postgresql+psycopg://" + limpia.removeprefix("postgres://")
    if limpia.startswith("postgresql://"):
        return "postgresql+psycopg://" + limpia.removeprefix("postgresql://")
    return limpia


_config = obtener_configuracion()
engine = create_engine(normalizar_database_url(_config.database_url), pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)


def obtener_sesion() -> Generator[Session, None, None]:
    """Dependencia FastAPI que entrega una sesión de base de datos por petición."""
    sesion = SessionLocal()
    try:
        yield sesion
    finally:
        sesion.close()


def verificar_conexion_bd() -> bool:
    """Ejecuta una consulta mínima para confirmar conectividad con PostgreSQL."""
    with engine.connect() as conexion:
        conexion.execute(text("SELECT 1"))
    return True
