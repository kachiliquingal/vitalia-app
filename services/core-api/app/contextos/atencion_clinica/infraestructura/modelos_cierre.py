"""Modelos ORM de SQLAlchemy para public.resumenes_clinicos y public.receta_items."""

from datetime import datetime
from typing import Any
from uuid import UUID

from sqlalchemy import Boolean, DateTime, Enum, Text, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column

from app.compartido.bd import BaseORM

ORIGEN_DIAGNOSTICO_ENUM = Enum(
    "voz",
    "manual",
    name="origen_diagnostico",
    create_type=False,
)
IDIOMA_TIPO_ENUM = Enum(
    "espanol",
    "kichwa",
    "ingles",
    name="idioma_tipo",
    create_type=False,
)


class ResumenClinicoORM(BaseORM):
    """Mapeo ORM 1:1 de public.resumenes_clinicos."""

    __tablename__ = "resumenes_clinicos"
    __table_args__ = {"schema": "public"}

    consulta_id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    medico_id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), nullable=False)
    borrador: Mapped[dict[str, Any] | None] = mapped_column(JSONB, nullable=True)
    motivo_sintomas: Mapped[str | None] = mapped_column(Text, nullable=True)
    diagnostico: Mapped[str | None] = mapped_column(Text, nullable=True)
    diagnostico_cie10: Mapped[str | None] = mapped_column(Text, nullable=True)
    diagnostico_origen: Mapped[str | None] = mapped_column(
        ORIGEN_DIAGNOSTICO_ENUM,
        nullable=True,
    )
    indicaciones: Mapped[str | None] = mapped_column(Text, nullable=True)
    idioma_entrega: Mapped[str] = mapped_column(
        IDIOMA_TIPO_ENUM,
        nullable=False,
        default="espanol",
    )
    entrega_texto: Mapped[str | None] = mapped_column(Text, nullable=True)
    resumen_confirmado_en: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    alergias_confirmadas_en: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    creado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    actualizado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )


class RecetaItemORM(BaseORM):
    """Mapeo ORM de public.receta_items."""

    __tablename__ = "receta_items"
    __table_args__ = {"schema": "public"}

    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    consulta_id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), nullable=False)
    medico_id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), nullable=False)
    medicamento: Mapped[str] = mapped_column(Text, nullable=False)
    concentracion: Mapped[str | None] = mapped_column(Text, nullable=True)
    via: Mapped[str | None] = mapped_column(Text, nullable=True)
    frecuencia: Mapped[str] = mapped_column(Text, nullable=False)
    duracion: Mapped[str] = mapped_column(Text, nullable=False)
    indicacion: Mapped[str | None] = mapped_column(Text, nullable=True)
    alerta_alergia: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    alerta_aceptada_por_medico: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
    )
    creado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
