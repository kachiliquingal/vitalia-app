"""Modelos ORM de SQLAlchemy para el contexto Asistencia Kinti."""

from datetime import datetime
from uuid import UUID

from sqlalchemy import DateTime, Enum, Integer, Text, func
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column

from app.compartido.bd import BaseORM

TURNO_TIPO_ENUM = Enum("transcripcion", "dialogo", name="turno_tipo", create_type=False)
HABLANTE_TIPO_ENUM = Enum("medico", "paciente", "kinti", name="hablante_tipo", create_type=False)
IDIOMA_TIPO_ENUM = Enum("espanol", "kichwa", "ingles", name="idioma_tipo", create_type=False)


class TurnoORM(BaseORM):
    """Mapeo ORM de public.turnos en Supabase/PostgreSQL (solo texto, sin audio)."""

    __tablename__ = "turnos"
    __table_args__ = {"schema": "public"}

    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    consulta_id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), nullable=False)
    medico_id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), nullable=False)
    orden: Mapped[int] = mapped_column(Integer, nullable=False)
    tipo: Mapped[str] = mapped_column(TURNO_TIPO_ENUM, nullable=False)
    hablante: Mapped[str] = mapped_column(HABLANTE_TIPO_ENUM, nullable=False)
    idioma: Mapped[str] = mapped_column(IDIOMA_TIPO_ENUM, nullable=False)
    texto_original: Mapped[str] = mapped_column(Text, nullable=False)
    texto_traducido: Mapped[str | None] = mapped_column(Text, nullable=True)
    marca_sensor: Mapped[str | None] = mapped_column(Text, nullable=True)
    creado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
