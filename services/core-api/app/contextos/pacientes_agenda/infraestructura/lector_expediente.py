"""Lector SQL de historial de consultas guardadas para el expediente clínico."""

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.compartido.ids import ConsultaId, MedicoId, PacienteId
from app.contextos.pacientes_agenda.dominio.expediente import ConsultaExpediente

SQL_CONSULTAS_GUARDADAS = text(
    """
    SELECT
        c.id AS consulta_id,
        c.estado::text AS estado,
        c.modo::text AS modo,
        c.programada_para,
        c.guardada_en,
        r.motivo_sintomas,
        r.diagnostico,
        r.diagnostico_cie10,
        r.indicaciones
    FROM public.consultas c
    LEFT JOIN public.resumenes_clinicos r
        ON r.consulta_id = c.id AND r.medico_id = c.medico_id
    WHERE c.medico_id = :medico_id
      AND c.paciente_id = :paciente_id
      AND c.estado = 'guardada'
    ORDER BY c.guardada_en DESC NULLS LAST, c.creado_en DESC
    """
)


class LectorHistorialConsultasSQLAlchemy:
    """Implementación de LectorHistorialConsultas filtrada por medico_id."""

    def __init__(self, sesion: Session) -> None:
        self._sesion = sesion

    def listar_consultas_guardadas(
        self,
        medico_id: MedicoId,
        paciente_id: PacienteId,
    ) -> list[ConsultaExpediente]:
        filas = self._sesion.execute(
            SQL_CONSULTAS_GUARDADAS,
            {"medico_id": medico_id, "paciente_id": paciente_id},
        ).mappings()
        return [
            ConsultaExpediente(
                consulta_id=ConsultaId(f["consulta_id"]),
                estado=str(f["estado"]),
                modo=str(f["modo"]) if f["modo"] is not None else None,
                programada_para=f["programada_para"],
                guardada_en=f["guardada_en"],
                motivo_sintomas=f["motivo_sintomas"],
                diagnostico=f["diagnostico"],
                diagnostico_cie10=f["diagnostico_cie10"],
                indicaciones=f["indicaciones"],
            )
            for f in filas
        ]
