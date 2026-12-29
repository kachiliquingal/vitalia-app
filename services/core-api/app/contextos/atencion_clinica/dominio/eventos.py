"""Eventos de dominio del contexto Atención Clínica."""

from dataclasses import dataclass
from datetime import datetime

from app.compartido.eventos import EventoDominio
from app.compartido.ids import ConsultaId, MedicoId, PacienteId


@dataclass(frozen=True)
class ConsultaIniciada(EventoDominio):
    """Se emite cuando una consulta pasa a estado en_curso."""

    consulta_id: ConsultaId
    medico_id: MedicoId
    paciente_id: PacienteId
    iniciada_en: datetime


@dataclass(frozen=True)
class ConsultaGuardada(EventoDominio):
    """Se emite cuando una consulta validada se cierra y guarda definitivamente."""

    consulta_id: ConsultaId
    medico_id: MedicoId
    paciente_id: PacienteId
    guardada_en: datetime


@dataclass(frozen=True)
class ConsultaCancelada(EventoDominio):
    """Se emite cuando una consulta es cancelada antes de guardarse."""

    consulta_id: ConsultaId
    medico_id: MedicoId
    paciente_id: PacienteId
