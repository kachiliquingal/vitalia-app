"""Repositorio SQLAlchemy para el agregado Medico."""

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.compartido.errores import ConflictoError
from app.compartido.ids import MedicoId
from app.contextos.cuenta_plan.dominio.medico import Medico, PlanTipo
from app.contextos.cuenta_plan.infraestructura.modelos import MedicoORM


def _a_dominio(modelo: MedicoORM) -> Medico:
    return Medico.reconstruir(
        id=MedicoId(modelo.id),
        nombres=modelo.nombres,
        cedula=modelo.cedula,
        registro_msp=modelo.registro_msp,
        especialidad=modelo.especialidad,
        centro_salud=modelo.centro_salud,
        plan=PlanTipo(modelo.plan),
        plan_vence_en=modelo.plan_vence_en,
        pausa_silencio_seg=modelo.pausa_silencio_seg,
        onboarding_completo=modelo.onboarding_completo,
        creado_en=modelo.creado_en,
    )


class RepositorioMedicosSQLAlchemy:
    """Implementación de RepositorioMedicos sobre PostgreSQL con SQLAlchemy 2."""

    def __init__(self, sesion: Session) -> None:
        self._sesion = sesion

    def obtener_por_id(self, medico_id: MedicoId) -> Medico | None:
        modelo = self._sesion.get(MedicoORM, medico_id)
        return _a_dominio(modelo) if modelo is not None else None

    def existe_cedula(self, cedula: str, excluir_medico_id: MedicoId | None = None) -> bool:
        consulta = select(MedicoORM.id).where(MedicoORM.cedula == cedula)
        if excluir_medico_id is not None:
            consulta = consulta.where(MedicoORM.id != excluir_medico_id)
        return self._sesion.execute(consulta).first() is not None

    def existe_registro_msp(
        self,
        registro_msp: str,
        excluir_medico_id: MedicoId | None = None,
    ) -> bool:
        consulta = select(MedicoORM.id).where(MedicoORM.registro_msp == registro_msp)
        if excluir_medico_id is not None:
            consulta = consulta.where(MedicoORM.id != excluir_medico_id)
        return self._sesion.execute(consulta).first() is not None

    def guardar(self, medico: Medico) -> Medico:
        modelo = self._sesion.get(MedicoORM, medico.id)
        if modelo is None:
            modelo = MedicoORM(
                id=medico.id,
                nombres=medico.nombres,
                cedula=medico.cedula,
                registro_msp=medico.registro_msp,
                especialidad=medico.especialidad,
                centro_salud=medico.centro_salud,
                plan=medico.plan.value,
                plan_vence_en=medico.plan_vence_en,
                pausa_silencio_seg=medico.pausa_silencio_seg,
                onboarding_completo=medico.onboarding_completo,
            )
            self._sesion.add(modelo)
        else:
            modelo.nombres = medico.nombres
            modelo.cedula = medico.cedula
            modelo.registro_msp = medico.registro_msp
            modelo.especialidad = medico.especialidad
            modelo.centro_salud = medico.centro_salud
            modelo.pausa_silencio_seg = medico.pausa_silencio_seg
            modelo.onboarding_completo = medico.onboarding_completo

        try:
            self._sesion.commit()
        except IntegrityError as exc:
            self._sesion.rollback()
            raise ConflictoError(
                "Ya existe otro médico registrado con la misma cédula o registro MSP."
            ) from exc

        self._sesion.refresh(modelo)
        return _a_dominio(modelo)
