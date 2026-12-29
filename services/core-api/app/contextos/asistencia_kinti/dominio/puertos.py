"""Puertos de salida del contexto Asistencia Kinti."""

from dataclasses import dataclass
from typing import Protocol

from app.compartido.ids import ConsultaId, MedicoId
from app.contextos.asistencia_kinti.dominio.audio_temporal import (
    ContextoAudio,
    FormatoAudio,
    ReferenciaAudioTemporal,
)
from app.contextos.asistencia_kinti.dominio.turno import Turno


@dataclass(frozen=True)
class ResultadoTranscripcion:
    """Texto devuelto por services/ai tras transcribir un fragmento de audio."""

    texto: str
    idioma: str


@dataclass(frozen=True)
class ResultadoTraduccion:
    """Texto traducido devuelto por services/ai (Plan B o respaldo Few-Shot)."""

    texto_traducido: str
    origen: str


class AlmacenAudioTemporalPort(Protocol):
    """Puerto para guardar audio efímero en RAM con TTL y borrado explícito."""

    def guardar(
        self,
        referencia: ReferenciaAudioTemporal,
        contenido: bytes,
        ttl_seg: int | None = None,
    ) -> str:
        """Almacena los bytes con TTL y devuelve la clave exacta."""
        ...

    def eliminar(self, clave: str) -> bool:
        """Elimina una clave específica de audio temporal."""
        ...

    def eliminar_por_consulta(self, consulta_id: ConsultaId) -> int:
        """Elimina todos los fragmentos temporales asociados a una consulta."""
        ...


class TranscriptorPort(Protocol):
    """Puerto hacia services/ai (/transcribir)."""

    def transcribir(
        self,
        *,
        audio_ref: str,
        contexto: ContextoAudio,
        formato: FormatoAudio,
        idioma: str = "espanol",
    ) -> ResultadoTranscripcion:
        """Solicita la transcripción del fragmento ubicado en audio_ref."""
        ...


class TraductorPort(Protocol):
    """Puerto hacia services/ai (/traducir)."""

    def traducir(
        self,
        *,
        texto: str,
        idioma_origen: str,
        idioma_destino: str,
    ) -> ResultadoTraduccion:
        """Solicita la traducción de texto clínico entre español y kichwa."""
        ...


class RepositorioTurnos(Protocol):
    """Puerto de persistencia de turnos (solo texto) aislado por medico_id."""

    def listar_por_consulta(
        self,
        medico_id: MedicoId,
        consulta_id: ConsultaId,
    ) -> list[Turno]:
        """Devuelve los turnos de una consulta ordenados por orden ascendente."""
        ...

    def obtener_siguiente_orden(
        self,
        medico_id: MedicoId,
        consulta_id: ConsultaId,
    ) -> int:
        """Calcula el siguiente número secuencial de orden para la consulta."""
        ...

    def guardar(self, turno: Turno) -> Turno:
        """Persiste un turno en public.turnos."""
        ...


class ValidadorConsultaActivaPort(Protocol):
    """Puerto de solo lectura para verificar pertenencia y estado de la consulta."""

    def verificar_consulta_activa(
        self,
        medico_id: MedicoId,
        consulta_id: ConsultaId,
    ) -> str:
        """Devuelve el modo de la consulta si existe y está activa; si no, lanza error."""
        ...

    def verificar_pertenencia(
        self,
        medico_id: MedicoId,
        consulta_id: ConsultaId,
    ) -> None:
        """Verifica que la consulta pertenezca al médico sin exigir estado activo."""
        ...
