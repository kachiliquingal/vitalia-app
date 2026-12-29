"""Eventos de dominio del cierre clínico (borrador, validación y alergias)."""

from dataclasses import dataclass
from datetime import datetime

from app.compartido.eventos import EventoDominio
from app.compartido.ids import ConsultaId, MedicoId


@dataclass(frozen=True)
class BorradorDeResumenGenerado(EventoDominio):
    """Se emite cuando se incorpora el borrador inicial de la IA al resumen."""

    consulta_id: ConsultaId
    medico_id: MedicoId


@dataclass(frozen=True)
class ResumenValidado(EventoDominio):
    """Se emite cuando el médico confirma el paso 1 de Validación Médica."""

    consulta_id: ConsultaId
    medico_id: MedicoId
    confirmado_en: datetime


@dataclass(frozen=True)
class AlergiasConfirmadas(EventoDominio):
    """Se emite cuando el médico confirma el paso 2 de Validación Médica."""

    consulta_id: ConsultaId
    medico_id: MedicoId
    confirmadas_en: datetime
