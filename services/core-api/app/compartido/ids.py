"""Utilidades y alias de identificadores del dominio."""

from typing import NewType
from uuid import UUID, uuid4

MedicoId = NewType("MedicoId", UUID)
PacienteId = NewType("PacienteId", UUID)
ConsultaId = NewType("ConsultaId", UUID)


def nuevo_uuid() -> UUID:
    """Genera un UUID v4 nuevo."""
    return uuid4()
