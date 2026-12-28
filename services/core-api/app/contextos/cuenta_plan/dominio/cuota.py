"""Agregado CuotaDiaria: control de 10 consultas + 1 premio y bloqueo hasta 00:00 EC."""

from datetime import date, datetime

from app.compartido.errores import ReglaNegocioError
from app.compartido.eventos import EventoDominio
from app.compartido.ids import MedicoId
from app.compartido.tiempo import medianoche_siguiente_ecuador
from app.contextos.cuenta_plan.dominio.eventos import CuotaAgotada, PremioOtorgado
from app.contextos.cuenta_plan.dominio.medico import PlanTipo

LIMITE_BASE_ESENCIAL = 10
CONSULTAS_EXTRA_PREMIO = 1


class CuotaDiaria:
    """Controla la cuota diaria del médico según su plan vigente."""

    def __init__(
        self,
        *,
        medico_id: MedicoId,
        fecha: date,
        plan: PlanTipo,
        consultas_completadas: int = 0,
        premio_otorgado: bool = False,
    ) -> None:
        if isinstance(consultas_completadas, bool) or not isinstance(consultas_completadas, int):
            raise ReglaNegocioError(
                "El contador de consultas completadas debe ser un número entero.",
                codigo="cuota_invalida",
            )
        if consultas_completadas < 0:
            raise ReglaNegocioError(
                "El contador de consultas completadas no puede ser negativo.",
                codigo="cuota_invalida",
            )
        if not isinstance(premio_otorgado, bool):
            raise ReglaNegocioError(
                "El indicador de premio otorgado debe ser booleano.",
                codigo="cuota_invalida",
            )

        self._medico_id = medico_id
        self._fecha = fecha
        self._plan = PlanTipo(plan)
        self._consultas_completadas = consultas_completadas
        self._premio_otorgado = premio_otorgado
        self._eventos: list[EventoDominio] = []

    @classmethod
    def reconstruir(
        cls,
        *,
        medico_id: MedicoId,
        fecha: date,
        plan: PlanTipo,
        consultas_completadas: int,
        premio_otorgado: bool,
    ) -> "CuotaDiaria":
        """Reconstruye una cuota diaria desde BD."""
        cuota = cls.__new__(cls)
        cuota._medico_id = medico_id
        cuota._fecha = fecha
        cuota._plan = PlanTipo(plan)
        cuota._consultas_completadas = consultas_completadas
        cuota._premio_otorgado = premio_otorgado
        cuota._eventos = []
        return cuota

    @property
    def medico_id(self) -> MedicoId:
        return self._medico_id

    @property
    def fecha(self) -> date:
        return self._fecha

    @property
    def plan(self) -> PlanTipo:
        return self._plan

    @property
    def consultas_completadas(self) -> int:
        return self._consultas_completadas

    @property
    def premio_otorgado(self) -> bool:
        return self._premio_otorgado

    @property
    def tiene_limite(self) -> bool:
        return self._plan == PlanTipo.ESENCIAL

    @property
    def limite_diario(self) -> int | None:
        """Límite efectivo del día (10 base, 11 con premio en esencial; None si es ilimitado)."""
        if not self.tiene_limite:
            return None
        return LIMITE_BASE_ESENCIAL + (CONSULTAS_EXTRA_PREMIO if self._premio_otorgado else 0)

    @property
    def consultas_restantes(self) -> int | None:
        """Consultas disponibles hoy o None si el plan no tiene límite."""
        limite = self.limite_diario
        if limite is None:
            return None
        return max(0, limite - self._consultas_completadas)

    @property
    def bloqueada(self) -> bool:
        """Indica si el médico alcanzó su cuota máxima hasta las 00:00 de Ecuador."""
        limite = self.limite_diario
        if limite is None:
            return False
        return self._consultas_completadas >= limite

    @property
    def puede_iniciar_consulta(self) -> bool:
        return not self.bloqueada

    @property
    def se_reinicia_en(self) -> datetime:
        """Medianoche siguiente en America/Guayaquil."""
        return medianoche_siguiente_ecuador(self._fecha)

    def registrar_consulta_guardada(self) -> None:
        """Incrementa el contador al guardar una consulta y evalúa premio + bloqueo."""
        self._consultas_completadas += 1
        if not self.tiene_limite:
            return

        if self._consultas_completadas == LIMITE_BASE_ESENCIAL and not self._premio_otorgado:
            self._premio_otorgado = True
            self._eventos.append(
                PremioOtorgado(
                    medico_id=self._medico_id,
                    fecha=self._fecha,
                    consultas_completadas=self._consultas_completadas,
                )
            )

        if self.bloqueada:
            self._eventos.append(
                CuotaAgotada(
                    medico_id=self._medico_id,
                    fecha=self._fecha,
                    consultas_completadas=self._consultas_completadas,
                    se_reinicia_en=self.se_reinicia_en,
                )
            )

    def extraer_eventos(self) -> tuple[EventoDominio, ...]:
        """Devuelve los eventos pendientes y vacía la cola interna."""
        pendientes = tuple(self._eventos)
        self._eventos = []
        return pendientes
