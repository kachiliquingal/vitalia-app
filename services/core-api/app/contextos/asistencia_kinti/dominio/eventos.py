"""Eventos de dominio del contexto Asistencia Kinti."""

from dataclasses import dataclass
from uuid import UUID

from app.compartido.eventos import EventoDominio
from app.compartido.ids import ConsultaId, MedicoId


@dataclass(frozen=True)
class TurnoRegistrado(EventoDominio):
    """Se emite cuando un turno procesado se persiste como texto en public.turnos."""

    turno_id: UUID
    consulta_id: ConsultaId
    medico_id: MedicoId
    orden: int


@dataclass(frozen=True)
class AudioDescartado(EventoDominio):
    """Se emite al confirmar la eliminación de audio temporal en memoria."""

    referencia: str
    cantidad_eliminada: int
