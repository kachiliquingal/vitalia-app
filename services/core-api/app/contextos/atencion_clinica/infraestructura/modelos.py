"""Modelos ORM de SQLAlchemy para el contexto Atención Clínica."""

from datetime import datetime
from uuid import UUID

from sqlalchemy import DateTime, Enum, Text, func
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column

from app.compartido.bd import BaseORM

CONSULTA_ESTADO_ENUM = Enum(
    "programada",
    "en_curso",
    "en_dialogo",
    "validada",
    "guardada",
    "cancelada",
    name="consulta_estado",
    create_type=False,
)
MODO_CONSULTA_ENUM = Enum(
    "mismo_idioma",
    "interprete",
    name="modo_consulta",
    create_type=False,
)


class ConsultaORM(BaseORM):
    """Mapeo ORM de public.consultas en Supabase/PostgreSQL."""

    __tablename__ = "consultas"
    __table_args__ = {"schema": "public"}

    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    medico_id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), nullable=False)
    paciente_id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), nullable=False)
    estado: Mapped[str] = mapped_column(CONSULTA_ESTADO_ENUM, nullable=False, default="programada")
    modo: Mapped[str] = mapped_column(MODO_CONSULTA_ENUM, nullable=False, default="mismo_idioma")
    programada_para: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    iniciada_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    guardada_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    nota_clinica: Mapped[str | None] = mapped_column(Text, nullable=True)
    creado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
