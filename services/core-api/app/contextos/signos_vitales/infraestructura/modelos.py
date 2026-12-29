"""Modelo ORM de SQLAlchemy para public.signos_vitales."""

from datetime import datetime
from decimal import Decimal
from uuid import UUID

from sqlalchemy import DateTime, Enum, Numeric, SmallInteger, Text, func
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column

from app.compartido.bd import BaseORM

ORIGEN_LECTURA_ENUM = Enum(
    "simulado",
    "sensor",
    "manual",
    name="origen_lectura",
    create_type=False,
)


class SignoVitalORM(BaseORM):
    """Mapeo ORM de public.signos_vitales en Supabase/PostgreSQL."""

    __tablename__ = "signos_vitales"
    __table_args__ = {"schema": "public"}

    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    consulta_id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), nullable=False)
    medico_id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), nullable=False)
    medida_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    temperatura_c: Mapped[Decimal | None] = mapped_column(Numeric(4, 1), nullable=True)
    spo2_pct: Mapped[int | None] = mapped_column(SmallInteger, nullable=True)
    sistolica_mmhg: Mapped[int | None] = mapped_column(SmallInteger, nullable=True)
    diastolica_mmhg: Mapped[int | None] = mapped_column(SmallInteger, nullable=True)
    frecuencia_cardiaca_lpm: Mapped[int | None] = mapped_column(SmallInteger, nullable=True)
    peso_kg: Mapped[Decimal | None] = mapped_column(Numeric(5, 2), nullable=True)
    origen: Mapped[str] = mapped_column(ORIGEN_LECTURA_ENUM, nullable=False)
    alertas: Mapped[list[str]] = mapped_column(ARRAY(Text), nullable=False, default=list)
    validada_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
