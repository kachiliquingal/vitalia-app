"""Entidad Antecedente (alergias, enfermedades crónicas, medicación, quirúrgicos)."""

from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from uuid import UUID

from app.compartido.errores import ReglaNegocioError
from app.compartido.ids import MedicoId, PacienteId


class TipoAntecedente(StrEnum):
    """Valores permitidos del enum public.tipo_antecedente."""

    ALERGIA = "alergia"
    ENFERMEDAD_CRONICA = "enfermedad_cronica"
    MEDICACION_HABITUAL = "medicacion_habitual"
    QUIRURGICO = "quirurgico"
    OTRO = "otro"


class SeveridadAntecedente(StrEnum):
    """Valores permitidos del enum public.severidad_tipo."""

    LEVE = "leve"
    MODERADA = "moderada"
    GRAVE = "grave"


@dataclass
class Antecedente:
    """Registro individual de antecedente clínico de un paciente."""

    id: UUID
    paciente_id: PacienteId
    medico_id: MedicoId
    tipo: TipoAntecedente
    descripcion: str
    severidad: SeveridadAntecedente | None = None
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
        if self.severidad is not None:
            self.severidad = SeveridadAntecedente(self.severidad)
        if not isinstance(self.activo, bool):
            raise ReglaNegocioError(
                "El campo 'activo' del antecedente debe ser booleano.",
                codigo="antecedente_invalido",
            )
