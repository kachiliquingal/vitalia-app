"""Objetos de valor para la referencia al Audio Temporal en memoria (Redis)."""

from dataclasses import dataclass
from enum import StrEnum
from uuid import UUID

from app.compartido.errores import ReglaNegocioError
from app.compartido.ids import nuevo_uuid

TAMANO_MAXIMO_AUDIO_BYTES = 10 * 1024 * 1024  # 10 MB por fragmento de turno/dictado


class ContextoAudio(StrEnum):
    """Contexto de captura del fragmento de audio temporal."""

    TURNO = "turno"
    DICTADO = "dictado"


class FormatoAudio(StrEnum):
    """Formatos de audio aceptados por el contrato core-api <-> ai."""

    WAV = "wav"
    M4A = "m4a"
    WEBM = "webm"


@dataclass(frozen=True)
class ReferenciaAudioTemporal:
    """Identificador sin datos personales para almacenar audio temporal con TTL."""

    contexto: ContextoAudio
    origen_id: UUID
    fragmento_id: UUID

    @property
    def clave(self) -> str:
        """Clave Redis acordada en ai-openapi.yaml: audio:{contexto}:{origen_id}:{fragmento_id}."""
        return f"audio:{self.contexto.value}:{self.origen_id}:{self.fragmento_id}"

    @classmethod
    def crear(
        cls,
        *,
        contexto: ContextoAudio,
        origen_id: UUID,
    ) -> "ReferenciaAudioTemporal":
        """Genera una referencia nueva con UUID aleatorio de fragmento."""
        return cls(
            contexto=ContextoAudio(contexto),
            origen_id=origen_id,
            fragmento_id=nuevo_uuid(),
        )

    @staticmethod
    def prefijo_consulta(consulta_id: UUID) -> str:
        """Prefijo Redis para descartar todo el audio temporal de una consulta."""
        return f"audio:{ContextoAudio.TURNO.value}:{consulta_id}:"


def validar_contenido_audio(contenido: bytes) -> bytes:
    """Verifica que el fragmento de audio no esté vacío ni supere el límite permitido."""
    if not isinstance(contenido, bytes) or len(contenido) == 0:
        raise ReglaNegocioError(
            "El fragmento de audio no puede estar vacío.",
            codigo="audio_vacio",
        )
    if len(contenido) > TAMANO_MAXIMO_AUDIO_BYTES:
        raise ReglaNegocioError(
            "El fragmento de audio supera el tamaño máximo permitido (10 MB).",
            codigo="audio_demasiado_grande",
        )
    return contenido
