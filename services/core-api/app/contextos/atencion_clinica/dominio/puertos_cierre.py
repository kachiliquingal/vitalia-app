"""Puertos de salida para el cierre clínico (resumen, receta, alergias y entrega)."""

from typing import Protocol
from uuid import UUID

from app.compartido.ids import ConsultaId, MedicoId, PacienteId
from app.contextos.atencion_clinica.dominio.receta import LineaReceta
from app.contextos.atencion_clinica.dominio.resumen_clinico import ResumenClinico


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
