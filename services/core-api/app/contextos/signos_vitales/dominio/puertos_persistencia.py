"""Puertos de persistencia y verificación de consulta para Signos Vitales."""

from typing import Protocol

from app.compartido.ids import ConsultaId, MedicoId
from app.contextos.signos_vitales.dominio.registro import RegistroSignosVitales


class RepositorioSignosVitales(Protocol):
    """Puerto de persistencia de lecturas de signos vitales aislado por medico_id."""

    def guardar(self, registro: RegistroSignosVitales) -> RegistroSignosVitales:
        """Persiste una lectura nueva en public.signos_vitales."""
        ...

    def listar_por_consulta(
        self,
        medico_id: MedicoId,
        consulta_id: ConsultaId,
        *,
        solo_pendientes: bool = False,
    ) -> list[RegistroSignosVitales]:
        """Lista las lecturas de la consulta ordenadas por medida_en ascendente."""
        ...

    def actualizar_validaciones(
        self,
        registros: list[RegistroSignosVitales],
    ) -> None:
        """Actualiza validada_en en lote dentro de una misma transacción."""
        ...


class ValidadorConsultaSignosPort(Protocol):
    """Puerto de solo lectura para validar pertenencia y estado de la consulta."""

    def verificar_pertenencia(
        self,
        medico_id: MedicoId,
        consulta_id: ConsultaId,
    ) -> None:
        """Lanza 404 si la consulta no existe o pertenece a otro médico."""
        ...

    def verificar_consulta_activa(
        self,
        medico_id: MedicoId,
        consulta_id: ConsultaId,
    ) -> None:
        """Lanza 404 si no es del médico o 409 consulta_no_activa si no está activa."""
        ...
