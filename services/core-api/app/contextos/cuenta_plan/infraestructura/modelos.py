"""Modelos ORM de SQLAlchemy para el contexto Cuenta y Plan."""

from datetime import date, datetime
from uuid import UUID

from sqlalchemy import Boolean, Date, DateTime, Enum, SmallInteger, Text, func
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column

from app.compartido.bd import BaseORM

PLAN_TIPO_ENUM = Enum("esencial", "ilimitado", "pro", name="plan_tipo", create_type=False)


class MedicoORM(BaseORM):
    """Mapeo ORM de la tabla public.medicos en Supabase/PostgreSQL."""

    __tablename__ = "medicos"
    __table_args__ = {"schema": "public"}

    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    nombres: Mapped[str] = mapped_column(Text, nullable=False)
    cedula: Mapped[str] = mapped_column(Text, nullable=False, unique=True)
    registro_msp: Mapped[str] = mapped_column(Text, nullable=False, unique=True)
    especialidad: Mapped[str] = mapped_column(Text, nullable=False)
    centro_salud: Mapped[str] = mapped_column(Text, nullable=False)
    plan: Mapped[str] = mapped_column(PLAN_TIPO_ENUM, nullable=False, default="esencial")
    plan_vence_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    pausa_silencio_seg: Mapped[int] = mapped_column(SmallInteger, nullable=False, default=3)
    onboarding_completo: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    creado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )


class CuotaDiariaORM(BaseORM):
    """Mapeo ORM de public.cuotas_diarias en Supabase/PostgreSQL."""

    __tablename__ = "cuotas_diarias"
    __table_args__ = {"schema": "public"}

    medico_id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    fecha: Mapped[date] = mapped_column(Date, primary_key=True)
    consultas_completadas: Mapped[int] = mapped_column(SmallInteger, nullable=False, default=0)
    premio_otorgado: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
