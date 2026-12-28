"""Adaptadores SQL de solo lectura hacia Pacientes y Cuota sin acoplar contextos."""

from datetime import datetime

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.compartido.errores import NoEncontradoError
from app.compartido.ids import MedicoId, PacienteId
from app.compartido.tiempo import fecha_hoy_ecuador, medianoche_siguiente_ecuador
from app.contextos.atencion_clinica.dominio.puertos import (
    DatosPacienteConsulta,
    EstadoDisponibilidadCuota,
)

LIMITE_BASE_ESENCIAL = 10

SQL_PACIENTE_CONSULTA = text(
    """
    SELECT
        id,
        medico_id,
        nombres,
        idioma::text AS idioma,
        consentimiento_audio,
        consentimiento_audio_en
    FROM public.pacientes
    WHERE id = :paciente_id
      AND medico_id = :medico_id
    """
)

SQL_CUOTA_MEDICO = text(
    """
    SELECT
        m.plan::text AS plan,
        COALESCE(cd.consultas_completadas, 0) AS consultas_completadas,
        COALESCE(cd.premio_otorgado, false) AS premio_otorgado
    FROM public.medicos m
    LEFT JOIN public.cuotas_diarias cd
        ON cd.medico_id = m.id AND cd.fecha = :fecha
    WHERE m.id = :medico_id
    """
)


class LectorPacienteConsultaSQLAlchemy:
    """Lee consentimiento e idioma del paciente perteneciente al médico."""

    def __init__(self, sesion: Session) -> None:
        self._sesion = sesion

    def obtener_datos_paciente(
        self,
        medico_id: MedicoId,
        paciente_id: PacienteId,
    ) -> DatosPacienteConsulta | None:
        fila = (
            self._sesion.execute(
                SQL_PACIENTE_CONSULTA,
                {"medico_id": medico_id, "paciente_id": paciente_id},
            )
            .mappings()
            .first()
        )
        if fila is None:
            return None
        return DatosPacienteConsulta(
            id=PacienteId(fila["id"]),
            medico_id=MedicoId(fila["medico_id"]),
            nombres=str(fila["nombres"]),
            idioma=str(fila["idioma"]),
            consentimiento_audio=bool(fila["consentimiento_audio"]),
            consentimiento_audio_en=fila["consentimiento_audio_en"],
        )


class VerificadorCuotaSQLAlchemy:
    """Evalúa si el médico tiene cuota disponible en zona horaria de Ecuador."""

    def __init__(self, sesion: Session) -> None:
        self._sesion = sesion

    def verificar_disponibilidad(
        self,
        medico_id: MedicoId,
        ahora: datetime,
    ) -> EstadoDisponibilidadCuota:
        fecha_ec = fecha_hoy_ecuador(ahora)
        fila = (
            self._sesion.execute(
                SQL_CUOTA_MEDICO,
                {"medico_id": medico_id, "fecha": fecha_ec},
            )
            .mappings()
            .first()
        )
        if fila is None:
            raise NoEncontradoError(
                "El perfil profesional del médico aún no ha sido registrado."
            )

        plan = str(fila["plan"])
        completadas = int(fila["consultas_completadas"])
        premio = bool(fila["premio_otorgado"])
        reinicio = medianoche_siguiente_ecuador(fecha_ec)

        if plan != "esencial":
            return EstadoDisponibilidadCuota(puede_iniciar=True, se_reinicia_en=reinicio)

        limite = LIMITE_BASE_ESENCIAL + (1 if premio else 0)
        return EstadoDisponibilidadCuota(
            puede_iniciar=completadas < limite,
            se_reinicia_en=reinicio,
        )
