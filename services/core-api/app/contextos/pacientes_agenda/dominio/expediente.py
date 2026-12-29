"""Modelos de lectura para el expediente clínico consolidado del paciente."""

from dataclasses import dataclass
from datetime import datetime

from app.compartido.ids import ConsultaId
from app.contextos.pacientes_agenda.dominio.antecedente import Antecedente
from app.contextos.pacientes_agenda.dominio.paciente import Paciente


@dataclass(frozen=True)
class ConsultaExpediente:
    """Resumen de una consulta guardada perteneciente al expediente del paciente."""

    consulta_id: ConsultaId
    estado: str
    modo: str | None
    programada_para: datetime | None
    guardada_en: datetime | None
    motivo_sintomas: str | None
    diagnostico: str | None
    diagnostico_cie10: str | None
    indicaciones: str | None


@dataclass(frozen=True)
class ExpedientePaciente:
    """Vista consolidada: perfil del paciente, antecedentes activos e historial."""

    paciente: Paciente
    antecedentes: tuple[Antecedente, ...]
    consultas: tuple[ConsultaExpediente, ...]
