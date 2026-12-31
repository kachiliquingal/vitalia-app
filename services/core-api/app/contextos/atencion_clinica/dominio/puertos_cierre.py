"""Puertos de salida para el cierre clínico (resumen, receta, alergias, IA y guardado atómico)."""

from dataclasses import dataclass
from datetime import datetime
from typing import Any, Protocol
from uuid import UUID

from app.compartido.ids import ConsultaId, MedicoId, PacienteId
from app.contextos.atencion_clinica.dominio.receta import LineaReceta
from app.contextos.atencion_clinica.dominio.resumen_clinico import ResumenClinico


@dataclass(frozen=True)
class ResultadoGuardadoAtomico:
    """Resumen del cierre atómico de consulta, signos vitales y cuota diaria."""

    consulta_id: ConsultaId
    guardada_en: datetime
    signos_validados: int
    consultas_completadas_hoy: int
    premio_otorgado: bool
    audio_purgado: int


class RepositorioResumenes(Protocol):
    """Puerto de persistencia 1:1 de ResumenClinico aislado por medico_id."""

    def obtener_por_consulta(
        self,
        medico_id: MedicoId,
        consulta_id: ConsultaId,
    ) -> ResumenClinico | None:
        """Devuelve el resumen clínico de la consulta o None si aún no existe."""
        ...

    def guardar(self, resumen: ResumenClinico) -> ResumenClinico:
        """Crea o actualiza el registro en public.resumenes_clinicos."""
        ...


class RepositorioReceta(Protocol):
    """Puerto de persistencia para las líneas de tratamiento de una consulta."""

    def listar_por_consulta(
        self,
        medico_id: MedicoId,
        consulta_id: ConsultaId,
    ) -> list[LineaReceta]:
        """Lista todas las líneas de receta de la consulta."""
        ...

    def obtener_por_id(
        self,
        medico_id: MedicoId,
        consulta_id: ConsultaId,
        item_id: UUID,
    ) -> LineaReceta | None:
        """Obtiene una línea de receta puntual perteneciente al médico."""
        ...

    def guardar(self, linea: LineaReceta) -> LineaReceta:
        """Crea o actualiza una línea de receta en public.receta_items."""
        ...

    def eliminar(
        self,
        medico_id: MedicoId,
        consulta_id: ConsultaId,
        item_id: UUID,
    ) -> bool:
        """Elimina una línea de receta; devuelve False si no existe."""
        ...


class LectorAlergiasPacientePort(Protocol):
    """Puerto de solo lectura para obtener alergias activas del paciente."""

    def listar_alergias_activas(
        self,
        medico_id: MedicoId,
        paciente_id: PacienteId,
    ) -> list[str]:
        """Devuelve las descripciones de antecedentes activos de tipo 'alergia'."""
        ...


class LectorIdentificadoresPacientePort(Protocol):
    """Lee nombres, cédula y teléfono del paciente para anonimización LOPDP (AJ-04)."""

    def obtener_identificadores(
        self,
        medico_id: MedicoId,
        paciente_id: PacienteId,
    ) -> dict[str, str | None] | None:
        """Devuelve {nombres, cedula, telefono} o None si no existe."""
        ...


class ClienteIACierrePort(Protocol):
    """Puerto hacia services/ai para generar borrador clínico y traducir entrega hablada."""

    def generar_borrador(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Invoca POST /resumen y devuelve el borrador anonimizado de la IA."""
        ...

    def traducir_entrega(
        self,
        *,
        texto: str,
        idioma_origen: str,
        idioma_destino: str,
        identificadores_paciente: dict[str, str | None] | None = None,
    ) -> str:
        """Invoca POST /traducir para generar entrega_texto en el idioma del paciente."""
        ...


class PurgadorAudioConsultaPort(Protocol):
    """Puerto para purgar cualquier fragmento temporal pendiente en Redis."""

    def purgar_audio_consulta(self, consulta_id: ConsultaId) -> int:
        """Elimina las claves audio:turno:{consulta_id}:* en Redis."""
        ...


class UnidadGuardadoConsultaPort(Protocol):
    """Ejecuta en una sola transacción: cierre de consulta, signos vitales y cuota diaria."""

    def guardar_en_transaccion(
        self,
        *,
        medico_id: MedicoId,
        consulta_id: ConsultaId,
        resumen: ResumenClinico,
        cuando: datetime,
    ) -> ResultadoGuardadoAtomico:
        """Persiste el cierre completo o hace rollback total ante cualquier fallo."""
        ...
