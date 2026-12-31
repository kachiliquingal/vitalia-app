"""Repositorio SQLAlchemy de Turnos y validador de consulta activa sin acoplar contextos."""

from sqlalchemy import func, select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.compartido.errores import ConflictoError, ErrorAplicacion, NoEncontradoError
from app.compartido.ids import ConsultaId, MedicoId
from app.contextos.asistencia_kinti.dominio.turno import (
    HablanteTurno,
    IdiomaTurno,
    TipoTurno,
    Turno,
)
from app.contextos.asistencia_kinti.infraestructura.modelos import TurnoORM

ESTADOS_ESCUCHA = frozenset({"en_curso", "en_dialogo"})

SQL_CONSULTA_ESTADO = text(
    """
    SELECT estado::text AS estado, modo::text AS modo
    FROM public.consultas
    WHERE id = :consulta_id
      AND medico_id = :medico_id
    """
)


def _turno_a_dominio(modelo: TurnoORM) -> Turno:
    return Turno.reconstruir(
        id=modelo.id,
        consulta_id=ConsultaId(modelo.consulta_id),
        medico_id=MedicoId(modelo.medico_id),
        orden=modelo.orden,
        tipo=TipoTurno(modelo.tipo),
        hablante=HablanteTurno(modelo.hablante),
        idioma=IdiomaTurno(modelo.idioma),
        texto_original=modelo.texto_original,
        texto_traducido=modelo.texto_traducido,
        marca_sensor=modelo.marca_sensor,
        creado_en=modelo.creado_en,
    )


class RepositorioTurnosSQLAlchemy:
    """Implementación de RepositorioTurnos aislada por medico_id."""

    def __init__(self, sesion: Session) -> None:
        self._sesion = sesion

    def listar_por_consulta(
        self,
        medico_id: MedicoId,
        consulta_id: ConsultaId,
    ) -> list[Turno]:
        stmt = (
            select(TurnoORM)
            .where(
                TurnoORM.medico_id == medico_id,
                TurnoORM.consulta_id == consulta_id,
            )
            .order_by(TurnoORM.orden.asc())
        )
        filas = self._sesion.execute(stmt).scalars().all()
        return [_turno_a_dominio(f) for f in filas]

    def obtener_siguiente_orden(
        self,
        medico_id: MedicoId,
        consulta_id: ConsultaId,
    ) -> int:
        stmt = select(func.coalesce(func.max(TurnoORM.orden), 0)).where(
            TurnoORM.medico_id == medico_id,
            TurnoORM.consulta_id == consulta_id,
        )
        max_actual = int(self._sesion.execute(stmt).scalar_one())
        return max_actual + 1

    def guardar(self, turno: Turno) -> Turno:
        modelo = TurnoORM(
            id=turno.id,
            consulta_id=turno.consulta_id,
            medico_id=turno.medico_id,
            orden=turno.orden,
            tipo=turno.tipo.value,
            hablante=turno.hablante.value,
            idioma=turno.idioma.value,
            texto_original=turno.texto_original,
            texto_traducido=turno.texto_traducido,
            marca_sensor=turno.marca_sensor,
        )
        self._sesion.add(modelo)
        try:
            self._sesion.commit()
        except IntegrityError as exc:
            self._sesion.rollback()
            raise ConflictoError(
                "Ya existe un turno con ese número de orden en la consulta."
            ) from exc

        self._sesion.refresh(modelo)
        return _turno_a_dominio(modelo)


class ValidadorConsultaActivaSQLAlchemy:
    """Verifica en solo lectura que la consulta pertenezca al médico y admita turnos."""

    def __init__(self, sesion: Session) -> None:
        self._sesion = sesion

    def verificar_consulta_activa(
        self,
        medico_id: MedicoId,
        consulta_id: ConsultaId,
    ) -> str:
        fila = (
            self._sesion.execute(
                SQL_CONSULTA_ESTADO,
                {"consulta_id": consulta_id, "medico_id": medico_id},
            )
            .mappings()
            .first()
        )
        if fila is None:
            raise NoEncontradoError("Consulta no encontrada.")
        estado = str(fila["estado"])
        if estado not in ESTADOS_ESCUCHA:
            raise ErrorAplicacion(
                mensaje=(
                    f"No se pueden registrar turnos cuando la consulta está en estado '{estado}'."
                ),
                codigo="consulta_no_activa",
                status_code=409,
            )
        return str(fila["modo"])

    def verificar_pertenencia(
        self,
        medico_id: MedicoId,
        consulta_id: ConsultaId,
    ) -> None:
        fila = (
            self._sesion.execute(
                SQL_CONSULTA_ESTADO,
                {"consulta_id": consulta_id, "medico_id": medico_id},
            )
            .mappings()
            .first()
        )
        if fila is None:
            raise NoEncontradoError("Consulta no encontrada.")


SQL_IDENTIFICADORES_POR_CONSULTA = text(
    """
    SELECT p.nombres, p.cedula, p.telefono_emergencia AS telefono
    FROM public.consultas c
    JOIN public.pacientes p
      ON p.id = c.paciente_id
     AND p.medico_id = c.medico_id
    WHERE c.id = :consulta_id
      AND c.medico_id = :medico_id
    """
)


class LectorIdentificadoresKintiSQLAlchemy:
    """Lee en solo lectura los datos del paciente para anonimización LOPDP antes de IA."""

    def __init__(self, sesion: Session) -> None:
        self._sesion = sesion

    def obtener_identificadores(
        self,
        medico_id: MedicoId,
        consulta_id: ConsultaId,
    ) -> dict[str, str | None] | None:
        fila = (
            self._sesion.execute(
                SQL_IDENTIFICADORES_POR_CONSULTA,
                {"consulta_id": consulta_id, "medico_id": medico_id},
            )
            .mappings()
            .first()
        )
        if fila is None:
            return None
        return {
            "nombres": fila["nombres"],
            "cedula": fila["cedula"],
            "telefono": fila["telefono"],
        }
