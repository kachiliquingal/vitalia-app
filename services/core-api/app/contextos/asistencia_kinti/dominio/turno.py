"""Entidad Turno para transcripción y diálogo de cierre (solo texto, sin audio)."""

from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from uuid import UUID

from app.compartido.errores import ReglaNegocioError
from app.compartido.ids import ConsultaId, MedicoId


class TipoTurno(StrEnum):
    """Valores permitidos del enum public.turno_tipo."""

    TRANSCRIPCION = "transcripcion"
    DIALOGO = "dialogo"


class HablanteTurno(StrEnum):
    """Valores permitidos del enum public.hablante_tipo."""

    MEDICO = "medico"
    PACIENTE = "paciente"
    KINTI = "kinti"


class IdiomaTurno(StrEnum):
    """Valores permitidos del enum public.idioma_tipo."""

    ESPANOL = "espanol"
    KICHWA = "kichwa"
    INGLES = "ingles"


@dataclass
class Turno:
    """Intervención individual de una consulta guardada únicamente como texto."""

    id: UUID
    consulta_id: ConsultaId
    medico_id: MedicoId
    orden: int
    tipo: TipoTurno
    hablante: HablanteTurno
    idioma: IdiomaTurno
    texto_original: str
    texto_traducido: str | None = None
    marca_sensor: str | None = None
    creado_en: datetime | None = None

    def __post_init__(self) -> None:
        if isinstance(self.orden, bool) or not isinstance(self.orden, int) or self.orden <= 0:
            raise ReglaNegocioError(
                "El orden del turno debe ser un entero mayor que cero.",
                codigo="orden_turno_invalido",
            )
        self.tipo = TipoTurno(self.tipo)
        self.hablante = HablanteTurno(self.hablante)
        self.idioma = IdiomaTurno(self.idioma)
        if not isinstance(self.texto_original, str) or not self.texto_original.strip():
            raise ReglaNegocioError(
                "El texto original del turno es obligatorio.",
                codigo="texto_turno_invalido",
            )
        self.texto_original = self.texto_original.strip()
        if isinstance(self.texto_traducido, str):
            limpio = self.texto_traducido.strip()
            self.texto_traducido = limpio or None
        if isinstance(self.marca_sensor, str):
            marca = self.marca_sensor.strip()
            self.marca_sensor = marca or None

    @classmethod
    def reconstruir(
        cls,
        *,
        id: UUID,
        consulta_id: ConsultaId,
        medico_id: MedicoId,
        orden: int,
        tipo: TipoTurno,
        hablante: HablanteTurno,
        idioma: IdiomaTurno,
        texto_original: str,
        texto_traducido: str | None = None,
        marca_sensor: str | None = None,
        creado_en: datetime | None = None,
    ) -> "Turno":
        """Reconstruye un Turno desde BD sin re-ejecutar validaciones de alta."""
        turno = cls.__new__(cls)
        turno.id = id
        turno.consulta_id = consulta_id
        turno.medico_id = medico_id
        turno.orden = orden
        turno.tipo = TipoTurno(tipo)
        turno.hablante = HablanteTurno(hablante)
        turno.idioma = IdiomaTurno(idioma)
        turno.texto_original = texto_original
        turno.texto_traducido = texto_traducido
        turno.marca_sensor = marca_sensor
        turno.creado_en = creado_en
        return turno
