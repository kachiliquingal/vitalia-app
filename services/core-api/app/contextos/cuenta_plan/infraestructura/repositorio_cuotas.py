"""Repositorio SQLAlchemy para el control de cuota diaria del médico."""

from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.compartido.errores import NoEncontradoError
from app.compartido.ids import MedicoId
from app.contextos.cuenta_plan.dominio.cuota import CuotaDiaria
from app.contextos.cuenta_plan.dominio.medico import PlanTipo
from app.contextos.cuenta_plan.infraestructura.modelos import CuotaDiariaORM, MedicoORM


class RepositorioCuotasSQLAlchemy:
    """Implementación de RepositorioCuotas sobre PostgreSQL."""

    def __init__(self, sesion: Session) -> None:
        self._sesion = sesion

    def obtener_o_inicializar(self, medico_id: MedicoId, fecha: date) -> CuotaDiaria:
        plan_valor = self._sesion.execute(
            select(MedicoORM.plan).where(MedicoORM.id == medico_id)
        ).scalar_one_or_none()
        if plan_valor is None:
            raise NoEncontradoError(
                "El perfil profesional del médico aún no ha sido registrado."
            )

        fila = self._sesion.execute(
            select(CuotaDiariaORM).where(
                CuotaDiariaORM.medico_id == medico_id,
                CuotaDiariaORM.fecha == fecha,
            )
        ).scalar_one_or_none()

        if fila is None:
            return CuotaDiaria.reconstruir(
                medico_id=medico_id,
                fecha=fecha,
                plan=PlanTipo(plan_valor),
                consultas_completadas=0,
                premio_otorgado=False,
            )

        return CuotaDiaria.reconstruir(
            medico_id=medico_id,
            fecha=fila.fecha,
            plan=PlanTipo(plan_valor),
            consultas_completadas=fila.consultas_completadas,
            premio_otorgado=fila.premio_otorgado,
        )

    def guardar(self, cuota: CuotaDiaria) -> CuotaDiaria:
        fila = self._sesion.execute(
            select(CuotaDiariaORM).where(
                CuotaDiariaORM.medico_id == cuota.medico_id,
                CuotaDiariaORM.fecha == cuota.fecha,
            )
        ).scalar_one_or_none()

        if fila is None:
            fila = CuotaDiariaORM(
                medico_id=cuota.medico_id,
                fecha=cuota.fecha,
                consultas_completadas=cuota.consultas_completadas,
                premio_otorgado=cuota.premio_otorgado,
            )
            self._sesion.add(fila)
        else:
            fila.consultas_completadas = cuota.consultas_completadas
            fila.premio_otorgado = cuota.premio_otorgado

        self._sesion.commit()
        return cuota
