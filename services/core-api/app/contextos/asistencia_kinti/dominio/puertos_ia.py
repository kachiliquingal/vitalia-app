"""Puertos adicionales de Asistencia Kinti para Plan B, TTS Kichwa y anonimización LOPDP."""

from typing import Any, Protocol

from app.compartido.ids import ConsultaId, MedicoId


class CatalogoFrasesPort(Protocol):
    """Obtiene el catálogo de frases clínicas Plan B desde services/ai."""

    def listar_frases(self, *, categoria: str | None = None) -> dict[str, Any]:
        """Consulta GET /frases con filtro opcional por categoría."""
        ...


class SintetizadorVozPort(Protocol):
    """Sintetiza texto clínico en Kichwa vía services/ai (POST /voz)."""

    def sintetizar_voz(self, *, texto: str, idioma: str = "kichwa") -> dict[str, Any]:
        """Devuelve audio WAV en base64 y metadatos del modelo TTS."""
        ...


class LectorIdentificadoresKintiPort(Protocol):
    """Lee nombres, cédula y teléfono del paciente para anonimización LOPDP (AJ-04)."""

    def obtener_identificadores(
        self,
        medico_id: MedicoId,
        consulta_id: ConsultaId,
    ) -> dict[str, str | None] | None:
        """Devuelve {nombres, cedula, telefono} o None si no existe."""
        ...
