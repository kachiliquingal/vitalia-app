"""Entidad Antecedente (alergias, enfermedades crónicas y medicación habitual)."""

from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from uuid import UUID

from app.compartido.errores import ReglaNegocioError
from app.compartido.ids import MedicoId, PacienteId


class TipoAntecedente(StrEnum):
    """Categorías clínicas de antecedentes del paciente."""

    ALERGIA = "alergia"
    ENFERMEDAD_CRONICA = "enfermedad_cronica"
    MEDICACION_HABITUAL = "medicacion_habitual"


@dataclass
class Antecedente:
    """Registro individual de alergia, enfermedad crónica o medicación habitual."""

    id: UUID
    paciente_id: PacienteId
    medico_id: MedicoId
    tipo: TipoAntecedente
    descripcion: str
    activo: bool = True
    creado_en: datetime | None = None

    def __post_init__(self) -> None:
        self.tipo = TipoAntecedente(self.tipo)
        if not isinstance(self.descripcion, str) or not self.descripcion.strip():
            raise ReglaNegocioError(
                "La descripción del antecedente es obligatoria.",
                codigo="antecedente_invalido",
            )
        self.descripcion = self.descripcion.strip()
        if not isinstance(self.activo, bool):
            raise ReglaNegocioError(
                "El campo 'activo' del antecedente debe ser booleano.",
                codigo="antecedente_invalido",
            )
