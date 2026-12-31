"""Repositorios SQLAlchemy de ResumenClinico, RecetaItem, Alergias y Guardado Atómico."""

from datetime import datetime
from uuid import UUID
from zoneinfo import ZoneInfo

from sqlalchemy import delete, select, text
from sqlalchemy.orm import Session

from app.compartido.errores import ErrorAplicacion, NoEncontradoError
from app.compartido.ids import ConsultaId, MedicoId, PacienteId
from app.contextos.atencion_clinica.dominio.puertos_cierre import ResultadoGuardadoAtomico
from app.contextos.atencion_clinica.dominio.receta import LineaReceta
from app.contextos.atencion_clinica.dominio.resumen_clinico import (
    IdiomaEntrega,
    OrigenDiagnostico,
    ResumenClinico,
)
from app.contextos.atencion_clinica.infraestructura.modelos_cierre import (
    RecetaItemORM,
    ResumenClinicoORM,
)

ZONA_ECUADOR = ZoneInfo("America/Guayaquil")
LIMITE_BASE_ESENCIAL = 10

SQL_ALERGIAS_ACTIVAS = text(
    """
    SELECT descripcion
    FROM public.antecedentes
    WHERE medico_id = :medico_id
      AND paciente_id = :paciente_id
      AND tipo = 'alergia'
      AND activo = true
    ORDER BY creado_en ASC
    """
)

SQL_IDENTIFICADORES_PACIENTE = text(
    """
    SELECT nombres, cedula, telefono_emergencia AS telefono
    FROM public.pacientes
    WHERE id = :paciente_id
      AND medico_id = :medico_id
    """
)

SQL_CONSULTA_PARA_CIERRE = text(
    """
    SELECT id, paciente_id, estado::text AS estado
    FROM public.consultas
    WHERE id = :consulta_id
      AND medico_id = :medico_id
    FOR UPDATE
    """
)

SQL_CERRAR_CONSULTA = text(
    """
    UPDATE public.consultas
    SET estado = 'guardada',
        guardada_en = :guardada_en
    WHERE id = :consulta_id
      AND medico_id = :medico_id
    """
)

SQL_VALIDAR_SIGNOS_PENDIENTES = text(
    """
    UPDATE public.signos_vitales
    SET validada_en = :validada_en
    WHERE consulta_id = :consulta_id
      AND medico_id = :medico_id
      AND validada_en IS NULL
    """
)

SQL_PLAN_MEDICO = text(
    """
    SELECT plan::text AS plan
    FROM public.medicos
    WHERE id = :medico_id
    """
)

SQL_UPSERT_CUOTA = text(
    """
    INSERT INTO public.cuotas_diarias (medico_id, fecha, consultas_completadas, premio_otorgado)
    VALUES (:medico_id, :fecha, 1, false)
    ON CONFLICT (medico_id, fecha)
    DO UPDATE SET
        consultas_completadas = public.cuotas_diarias.consultas_completadas + 1,
        premio_otorgado = CASE
            WHEN :es_esencial
                 AND (public.cuotas_diarias.consultas_completadas + 1) >= :limite_base
            THEN true
            ELSE public.cuotas_diarias.premio_otorgado
        END
    RETURNING consultas_completadas, premio_otorgado
    """
)


def _resumen_a_dominio(modelo: ResumenClinicoORM) -> ResumenClinico:
    return ResumenClinico.reconstruir(
        consulta_id=ConsultaId(modelo.consulta_id),
        medico_id=MedicoId(modelo.medico_id),
        borrador=modelo.borrador,
        motivo_sintomas=modelo.motivo_sintomas,
        diagnostico=modelo.diagnostico,
        diagnostico_cie10=modelo.diagnostico_cie10,
        diagnostico_origen=(
            OrigenDiagnostico(modelo.diagnostico_origen)
            if modelo.diagnostico_origen is not None
            else None
        ),
        indicaciones=modelo.indicaciones,
        idioma_entrega=IdiomaEntrega(modelo.idioma_entrega),
        entrega_texto=modelo.entrega_texto,
        resumen_confirmado_en=modelo.resumen_confirmado_en,
        alergias_confirmadas_en=modelo.alergias_confirmadas_en,
        creado_en=modelo.creado_en,
        actualizado_en=modelo.actualizado_en,
    )


def _receta_a_dominio(modelo: RecetaItemORM) -> LineaReceta:
    return LineaReceta.reconstruir(
        id=modelo.id,
        consulta_id=ConsultaId(modelo.consulta_id),
        medico_id=MedicoId(modelo.medico_id),
        medicamento=modelo.medicamento,
        frecuencia=modelo.frecuencia,
        duracion=modelo.duracion,
        concentracion=modelo.concentracion,
        via=modelo.via,
        indicacion=modelo.indicacion,
        alerta_alergia=modelo.alerta_alergia,
        alerta_aceptada_por_medico=modelo.alerta_aceptada_por_medico,
        creado_en=modelo.creado_en,
    )


def _aplicar_campos_resumen(modelo: ResumenClinicoORM, resumen: ResumenClinico) -> None:
    modelo.borrador = dict(resumen.borrador) if resumen.borrador is not None else None
    modelo.motivo_sintomas = resumen.motivo_sintomas
    modelo.diagnostico = resumen.diagnostico
    modelo.diagnostico_cie10 = resumen.diagnostico_cie10
    modelo.diagnostico_origen = (
        resumen.diagnostico_origen.value if resumen.diagnostico_origen is not None else None
    )
    modelo.indicaciones = resumen.indicaciones
    modelo.idioma_entrega = resumen.idioma_entrega.value
    modelo.entrega_texto = resumen.entrega_texto
    modelo.resumen_confirmado_en = resumen.resumen_confirmado_en
    modelo.alergias_confirmadas_en = resumen.alergias_confirmadas_en


class RepositorioResumenesSQLAlchemy:
    """Implementación de RepositorioResumenes aislada por medico_id."""

    def __init__(self, sesion: Session) -> None:
        self._sesion = sesion

    def obtener_por_consulta(
        self,
        medico_id: MedicoId,
        consulta_id: ConsultaId,
    ) -> ResumenClinico | None:
        stmt = select(ResumenClinicoORM).where(
            ResumenClinicoORM.consulta_id == consulta_id,
            ResumenClinicoORM.medico_id == medico_id,
        )
        modelo = self._sesion.execute(stmt).scalar_one_or_none()
        return _resumen_a_dominio(modelo) if modelo is not None else None

    def guardar(self, resumen: ResumenClinico) -> ResumenClinico:
        stmt = select(ResumenClinicoORM).where(
            ResumenClinicoORM.consulta_id == resumen.consulta_id,
            ResumenClinicoORM.medico_id == resumen.medico_id,
        )
        modelo = self._sesion.execute(stmt).scalar_one_or_none()
        if modelo is None:
            modelo = ResumenClinicoORM(
                consulta_id=resumen.consulta_id,
                medico_id=resumen.medico_id,
            )
            self._sesion.add(modelo)

        _aplicar_campos_resumen(modelo, resumen)
        self._sesion.commit()
        self._sesion.refresh(modelo)
        return _resumen_a_dominio(modelo)


class RepositorioRecetaSQLAlchemy:
    """Implementación de RepositorioReceta aislada por medico_id."""

    def __init__(self, sesion: Session) -> None:
        self._sesion = sesion

    def listar_por_consulta(
        self,
        medico_id: MedicoId,
        consulta_id: ConsultaId,
    ) -> list[LineaReceta]:
        stmt = (
            select(RecetaItemORM)
            .where(
                RecetaItemORM.medico_id == medico_id,
                RecetaItemORM.consulta_id == consulta_id,
            )
            .order_by(RecetaItemORM.creado_en.asc())
        )
        filas = self._sesion.execute(stmt).scalars().all()
        return [_receta_a_dominio(f) for f in filas]

    def obtener_por_id(
        self,
        medico_id: MedicoId,
        consulta_id: ConsultaId,
        item_id: UUID,
    ) -> LineaReceta | None:
        stmt = select(RecetaItemORM).where(
            RecetaItemORM.id == item_id,
            RecetaItemORM.consulta_id == consulta_id,
            RecetaItemORM.medico_id == medico_id,
        )
        modelo = self._sesion.execute(stmt).scalar_one_or_none()
        return _receta_a_dominio(modelo) if modelo is not None else None

    def guardar(self, linea: LineaReceta) -> LineaReceta:
        stmt = select(RecetaItemORM).where(
            RecetaItemORM.id == linea.id,
            RecetaItemORM.consulta_id == linea.consulta_id,
            RecetaItemORM.medico_id == linea.medico_id,
        )
        modelo = self._sesion.execute(stmt).scalar_one_or_none()
        if modelo is None:
            modelo = RecetaItemORM(
                id=linea.id,
                consulta_id=linea.consulta_id,
                medico_id=linea.medico_id,
            )
            self._sesion.add(modelo)

        modelo.medicamento = linea.medicamento
        modelo.concentracion = linea.concentracion
        modelo.via = linea.via
        modelo.frecuencia = linea.frecuencia
        modelo.duracion = linea.duracion
        modelo.indicacion = linea.indicacion
        modelo.alerta_alergia = linea.alerta_alergia
        modelo.alerta_aceptada_por_medico = linea.alerta_aceptada_por_medico
        self._sesion.commit()
        self._sesion.refresh(modelo)
        return _receta_a_dominio(modelo)

    def eliminar(
        self,
        medico_id: MedicoId,
        consulta_id: ConsultaId,
        item_id: UUID,
    ) -> bool:
        stmt = delete(RecetaItemORM).where(
            RecetaItemORM.id == item_id,
            RecetaItemORM.consulta_id == consulta_id,
            RecetaItemORM.medico_id == medico_id,
        )
        resultado = self._sesion.execute(stmt)
        self._sesion.commit()
        return int(resultado.rowcount or 0) > 0


class LectorAlergiasPacienteSQLAlchemy:
    """Lee las alergias activas del paciente sin acoplar el dominio de Pacientes."""

    def __init__(self, sesion: Session) -> None:
        self._sesion = sesion

    def listar_alergias_activas(
        self,
        medico_id: MedicoId,
        paciente_id: PacienteId,
    ) -> list[str]:
        filas = self._sesion.execute(
            SQL_ALERGIAS_ACTIVAS,
            {"medico_id": medico_id, "paciente_id": paciente_id},
        ).scalars()
        return [str(desc) for desc in filas if desc]


class LectorIdentificadoresPacienteSQLAlchemy:
    """Lee en solo lectura los identificadores del paciente para anonimización LOPDP."""

    def __init__(self, sesion: Session) -> None:
        self._sesion = sesion

    def obtener_identificadores(
        self,
        medico_id: MedicoId,
        paciente_id: PacienteId,
    ) -> dict[str, str | None] | None:
        fila = (
            self._sesion.execute(
                SQL_IDENTIFICADORES_PACIENTE,
                {"paciente_id": paciente_id, "medico_id": medico_id},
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


class UnidadGuardadoConsultaSQLAlchemy:
    """Ejecuta el cierre completo de la consulta en una sola transacción (rollback total)."""

    def __init__(self, sesion: Session) -> None:
        self._sesion = sesion

    def guardar_en_transaccion(
        self,
        *,
        medico_id: MedicoId,
        consulta_id: ConsultaId,
        resumen: ResumenClinico,
        cuando: datetime,
    ) -> ResultadoGuardadoAtomico:
        try:
            fila_consulta = (
                self._sesion.execute(
                    SQL_CONSULTA_PARA_CIERRE,
                    {"consulta_id": consulta_id, "medico_id": medico_id},
                )
                .mappings()
                .first()
            )
            if fila_consulta is None:
                raise NoEncontradoError("Consulta no encontrada.")

            estado = str(fila_consulta["estado"])
            if estado not in {"en_dialogo", "validada"}:
                raise ErrorAplicacion(
                    mensaje=(
                        "Solo se puede guardar una consulta que está en diálogo o validada "
                        f"(estado actual: '{estado}')."
                    ),
                    codigo="consulta_estado_invalido",
                    status_code=409,
                )

            # 1. Persistir resumen validado dentro de la misma transacción
            stmt_resumen = select(ResumenClinicoORM).where(
                ResumenClinicoORM.consulta_id == consulta_id,
                ResumenClinicoORM.medico_id == medico_id,
            )
            modelo_resumen = self._sesion.execute(stmt_resumen).scalar_one_or_none()
            if modelo_resumen is None:
                modelo_resumen = ResumenClinicoORM(
                    consulta_id=consulta_id,
                    medico_id=medico_id,
                )
                self._sesion.add(modelo_resumen)
            _aplicar_campos_resumen(modelo_resumen, resumen)

            # 2. Validar signos vitales pendientes de la consulta
            res_signos = self._sesion.execute(
                SQL_VALIDAR_SIGNOS_PENDIENTES,
                {
                    "consulta_id": consulta_id,
                    "medico_id": medico_id,
                    "validada_en": cuando,
                },
            )
            signos_validados = int(res_signos.rowcount or 0)

            # 3. Pasar la consulta a guardada
            self._sesion.execute(
                SQL_CERRAR_CONSULTA,
                {
                    "consulta_id": consulta_id,
                    "medico_id": medico_id,
                    "guardada_en": cuando,
                },
            )

            # 4. Actualizar cuotas_diarias en hora de Ecuador (premio +1 al completar 10)
            plan = self._sesion.execute(
                SQL_PLAN_MEDICO,
                {"medico_id": medico_id},
            ).scalar_one_or_none()
            es_esencial = str(plan or "esencial") == "esencial"
            fecha_ec = cuando.astimezone(ZONA_ECUADOR).date()

            fila_cuota = (
                self._sesion.execute(
                    SQL_UPSERT_CUOTA,
                    {
                        "medico_id": medico_id,
                        "fecha": fecha_ec,
                        "es_esencial": es_esencial,
                        "limite_base": LIMITE_BASE_ESENCIAL,
                    },
                )
                .mappings()
                .one()
            )

            self._sesion.commit()
        except Exception:
            self._sesion.rollback()
            raise

        return ResultadoGuardadoAtomico(
            consulta_id=consulta_id,
            guardada_en=cuando,
            signos_validados=signos_validados,
            consultas_completadas_hoy=int(fila_cuota["consultas_completadas"]),
            premio_otorgado=bool(fila_cuota["premio_otorgado"]),
            audio_purgado=0,
        )
