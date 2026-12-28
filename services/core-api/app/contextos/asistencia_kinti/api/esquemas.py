"""Esquemas Pydantic de entrada y salida para Dictado, Turnos y Audio Temporal."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from app.contextos.asistencia_kinti.dominio.turno import (
    HablanteTurno,
    IdiomaTurno,
    TipoTurno,
    Turno,
)


class DictadoResponse(BaseModel):
    """Texto limpio devuelto por POST /dictado."""

    texto: str
    idioma: str


class CrearTurnoTextoRequest(BaseModel):
    """Cuerpo JSON para registrar un turno de diálogo o frase seleccionada (Plan B)."""

    hablante: HablanteTurno
    tipo: TipoTurno = TipoTurno.TRANSCRIPCION
    idioma: IdiomaTurno = IdiomaTurno.ESPANOL
    texto_original: str = Field(..., min_length=1)
    texto_traducido: str | None = None
    traducir_a: IdiomaTurno | None = None
    marca_sensor: str | None = None


class TurnoResponse(BaseModel):
    """Turno persistido en public.turnos (únicamente texto)."""

    id: UUID
    consulta_id: UUID
    orden: int
    tipo: str
    hablante: str
    idioma: str
    texto_original: str
    texto_traducido: str | None = None
    marca_sensor: str | None = None
    creado_en: datetime | None = None

    @classmethod
    def desde_dominio(cls, turno: Turno) -> "TurnoResponse":
        return cls(
            id=turno.id,
            consulta_id=turno.consulta_id,
            orden=turno.orden,
            tipo=turno.tipo.value,
            hablante=turno.hablante.value,
            idioma=turno.idioma.value,
            texto_original=turno.texto_original,
            texto_traducido=turno.texto_traducido,
            marca_sensor=turno.marca_sensor,
            creado_en=turno.creado_en,
        )


class AudioDescartadoResponse(BaseModel):
    """Confirmación de purga de fragmentos temporales en Redis."""

    eliminados: int
