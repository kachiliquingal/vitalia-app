"""Casos de uso de cuota diaria del contexto Cuenta y Plan."""

from datetime import date

from app.compartido.eventos import BusEventos
from app.compartido.ids import MedicoId
from app.compartido.tiempo import fecha_hoy_ecuador
from app.contextos.cuenta_plan.dominio.cuota import CuotaDiaria
from app.contextos.cuenta_plan.dominio.puertos import RepositorioCuotas


class ServicioCuotaDiaria:
    """Fuente de verdad para consultar y actualizar la cuota diaria en hora de Ecuador."""

    def __init__(
        self,
        repo_cuotas: RepositorioCuotas,
        bus_eventos: BusEventos | None = None,
    ) -> None:
        self._repo = repo_cuotas
        self._bus = bus_eventos or BusEventos()

    def obtener_cuota(self, medico_id: MedicoId, fecha: date | None = None) -> CuotaDiaria:
        """Devuelve la cuota vigente del día en America/Guayaquil."""
        dia = fecha if fecha is not None else fecha_hoy_ecuador()
        return self._repo.obtener_o_inicializar(medico_id, dia)

    def registrar_consulta_completada(
        self,
        medico_id: MedicoId,
        fecha: date | None = None,
    ) -> CuotaDiaria:
        """Incrementa la cuota al guardar una consulta y despacha PremioOtorgado/CuotaAgotada."""
        dia = fecha if fecha is not None else fecha_hoy_ecuador()
        cuota = self._repo.obtener_o_inicializar(medico_id, dia)
        cuota.registrar_consulta_guardada()
        guardada = self._repo.guardar(cuota)
        for evento in cuota.extraer_eventos():
            self._bus.publicar(evento)
        return guardada
