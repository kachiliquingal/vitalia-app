"""Repositorio SQLAlchemy de Consultas y lectura de Agenda diaria."""

from datetime import datetime

from sqlalchemy import select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.compartido.errores import ConflictoError
from app.compartido.ids import ConsultaId, MedicoId, PacienteId
from app.contextos.atencion_clinica.dominio.consulta import (
    ESTADOS_ACTIVOS,
    Consulta,
    EstadoConsulta,
    ModoConsulta,
)
from app.contextos.atencion_clinica.dominio.puertos import ElementoAgenda
from app.contextos.atencion_clinica.infraestructura.modelos import ConsultaORM

SQL_AGENDA_DIA = text(
    """
    SELECT
        c.id AS consulta_id,
        c.paciente_id,
        p.nombres AS paciente_nombres,
        p.numero_hc AS paciente_numero_hc,
        p.idioma::text AS paciente_idioma,
        c.estado::text AS estado,
        c.modo::text AS modo,
        c.programada_para
    FROM public.consultas c
    INNER JOIN public.pacientes p
        ON p.id = c.paciente_id AND p.medico_id = c.medico_id
    WHERE c.medico_id = :medico_id
      AND c.estado = 'programada'
      AND c.programada_para >= :inicio_dia
      AND c.programada_para < :fin_dia
    ORDER BY c.programada_para ASC
    """
)


def _consulta_a_dominio(modelo: ConsultaORM) -> Consulta:
    return Consulta.reconstruir(
        id=ConsultaId(modelo.id),
        medico_id=MedicoId(modelo.medico_id),
        paciente_id=PacienteId(modelo.paciente_id),
        estado=EstadoConsulta(modelo.estado),
        modo=ModoConsulta(modelo.modo),
        programada_para=modelo.programada_para,
        iniciada_en=modelo.iniciada_en,
        guardada_en=modelo.guardada_en,
        nota_clinica=modelo.nota_clinica,
        creado_en=modelo.creado_en,
    )


class RepositorioConsultasSQLAlchemy:
    """Implementación de RepositorioConsultas sobre PostgreSQL."""

    def __init__(self, sesion: Session) -> None:
        self._sesion = sesion

    def obtener_por_id(self, medico_id: MedicoId, consulta_id: ConsultaId) -> Consulta | None:
        consulta = select(ConsultaORM).where(
            ConsultaORM.id == consulta_id,
            ConsultaORM.medico_id == medico_id,
        )
        modelo = self._sesion.execute(consulta).scalar_one_or_none()
        return _consulta_a_dominio(modelo) if modelo is not None else None

    def obtener_activa(self, medico_id: MedicoId) -> Consulta | None:
        estados = [e.value for e in ESTADOS_ACTIVOS]
        consulta = select(ConsultaORM).where(
            ConsultaORM.medico_id == medico_id,
            ConsultaORM.estado.in_(estados),
        )
        modelo = self._sesion.execute(consulta).scalar_one_or_none()
        return _consulta_a_dominio(modelo) if modelo is not None else None

    def listar_agenda(
        self,
        medico_id: MedicoId,
        inicio_dia: datetime,
        fin_dia: datetime,
    ) -> list[ElementoAgenda]:
        filas = self._sesion.execute(
            SQL_AGENDA_DIA,
            {
                "medico_id": medico_id,
                "inicio_dia": inicio_dia,
                "fin_dia": fin_dia,
            },
        ).mappings()
        return [
            ElementoAgenda(
                consulta_id=ConsultaId(f["consulta_id"]),
                paciente_id=PacienteId(f["paciente_id"]),
                paciente_nombres=str(f["paciente_nombres"]),
                paciente_numero_hc=str(f["paciente_numero_hc"]),
                paciente_idioma=str(f["paciente_idioma"]),
                estado=str(f["estado"]),
                modo=str(f["modo"]),
                programada_para=f["programada_para"],
            )
            for f in filas
        ]

    def guardar(self, consulta: Consulta) -> Consulta:
        stmt = select(ConsultaORM).where(
            ConsultaORM.id == consulta.id,
            ConsultaORM.medico_id == consulta.medico_id,
        )
        modelo = self._sesion.execute(stmt).scalar_one_or_none()

        if modelo is None:
            modelo = ConsultaORM(
                id=consulta.id,
                medico_id=consulta.medico_id,
                paciente_id=consulta.paciente_id,
                estado=consulta.estado.value,
                modo=consulta.modo.value,
                programada_para=consulta.programada_para,
                iniciada_en=consulta.iniciada_en,
                guardada_en=consulta.guardada_en,
                nota_clinica=consulta.nota_clinica,
            )
            self._sesion.add(modelo)
        else:
            modelo.estado = consulta.estado.value
            modelo.modo = consulta.modo.value
            modelo.programada_para = consulta.programada_para
            modelo.iniciada_en = consulta.iniciada_en
            modelo.guardada_en = consulta.guardada_en
            modelo.nota_clinica = consulta.nota_clinica

        try:
            self._sesion.commit()
        except IntegrityError as exc:
            self._sesion.rollback()
            raise ConflictoError(
                "El médico ya tiene una consulta activa en curso."
            ) from exc

        self._sesion.refresh(modelo)
        return _consulta_a_dominio(modelo)
