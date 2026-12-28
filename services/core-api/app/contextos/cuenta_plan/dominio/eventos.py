"""Eventos de dominio del contexto Cuenta y Plan."""

from dataclasses import dataclass
from datetime import date, datetime

from app.compartido.eventos import EventoDominio
from app.compartido.ids import MedicoId


@dataclass(frozen=True)
class PremioOtorgado(EventoDominio):
    """Se emite cuando un médico en plan esencial completa su 10.ª consulta del día."""

    medico_id: MedicoId
    fecha: date
    consultas_completadas: int


@dataclass(frozen=True)
class CuotaAgotada(EventoDominio):
    """Se emite cuando un médico en plan esencial agota su cuota + premio del día."""

    medico_id: MedicoId
    fecha: date
    consultas_completadas: int
    se_reinicia_en: datetime
