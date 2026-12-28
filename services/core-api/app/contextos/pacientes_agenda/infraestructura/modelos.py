"""Modelos ORM de SQLAlchemy para el contexto Pacientes y Agenda."""

from datetime import date, datetime
from decimal import Decimal
from uuid import UUID

from sqlalchemy import Boolean, Date, DateTime, Enum, Numeric, Text, func, text
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column

from app.compartido.bd import BaseORM

SEXO_ENUM = Enum("femenino", "masculino", "otro", name="sexo_tipo", create_type=False)
IDIOMA_ENUM = Enum("espanol", "kichwa", "ingles", name="idioma_tipo", create_type=False)
TIPO_ANTECEDENTE_ENUM = Enum(
    "alergia",
    "enfermedad_cronica",
    "medicacion_habitual",
    "quirurgico",
    "otro",
    name="tipo_antecedente",
    create_type=False,
)
SEVERIDAD_ENUM = Enum("leve", "moderada", "grave", name="severidad_tipo", create_type=False)


class PacienteORM(BaseORM):
    """Mapeo ORM de public.pacientes en Supabase/PostgreSQL."""

    __tablename__ = "pacientes"
    __table_args__ = {"schema": "public"}

    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    medico_id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), nullable=False)
    numero_hc: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        unique=True,
        server_default=text("('HC-' || lpad(nextval('public.seq_numero_hc')::text, 4, '0'))"),
    )
    nombres: Mapped[str] = mapped_column(Text, nullable=False)
    cedula: Mapped[str] = mapped_column(Text, nullable=False)
    fecha_nacimiento: Mapped[date] = mapped_column(Date, nullable=False)
    sexo: Mapped[str] = mapped_column(SEXO_ENUM, nullable=False)
    idioma: Mapped[str] = mapped_column(IDIOMA_ENUM, nullable=False, default="espanol")
    telefono_emergencia: Mapped[str | None] = mapped_column(Text, nullable=True)
    grupo_sanguineo: Mapped[str | None] = mapped_column(Text, nullable=True)
    peso_kg: Mapped[Decimal | None] = mapped_column(Numeric(5, 2), nullable=True)
    talla_m: Mapped[Decimal | None] = mapped_column(Numeric(3, 2), nullable=True)
    consentimiento_audio: Mapped[bool] = mapped_column(Boolean, nullable=False)
    consentimiento_audio_en: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    creado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )


class AntecedenteORM(BaseORM):
    """Mapeo ORM de public.antecedentes en Supabase/PostgreSQL."""

    __tablename__ = "antecedentes"
    __table_args__ = {"schema": "public"}

    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    paciente_id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), nullable=False)
    medico_id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), nullable=False)
    tipo: Mapped[str] = mapped_column(TIPO_ANTECEDENTE_ENUM, nullable=False)
    descripcion: Mapped[str] = mapped_column(Text, nullable=False)
    severidad: Mapped[str | None] = mapped_column(SEVERIDAD_ENUM, nullable=True)
    activo: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    creado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
