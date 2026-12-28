"""Eventos de dominio de Signos Vitales.

Los dos primeros son el contrato hacia Atención Clínica definido en
ARCHITECTURE.md (`SV -- LecturaRegistrada · AlertaDeSignosEmitida --> AC`).
"""

from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from app.compartido.eventos import EventoDominio
from app.compartido.ids import ConsultaId
from app.contextos.signos_vitales.dominio.alertas import Alerta


@dataclass(frozen=True)
class LecturaRegistrada(EventoDominio):
    """Hay una lectura nueva en la consulta, pendiente de que el médico la valide."""

    registro_id: UUID
    consulta_id: ConsultaId
    medida_en: datetime
    tiene_alertas: bool


@dataclass(frozen=True)
class AlertaDeSignosEmitida(EventoDominio):
    """Una lectura registrada en la consulta superó un umbral clínico."""

    registro_id: UUID
    consulta_id: ConsultaId
    alerta: Alerta
    medida_en: datetime


@dataclass(frozen=True)
class SignosVitalesValidados(EventoDominio):
    """El médico revisó y confirmó los signos vitales de la consulta."""

    registro_id: UUID
    consulta_id: ConsultaId
    validada_en: datetime
