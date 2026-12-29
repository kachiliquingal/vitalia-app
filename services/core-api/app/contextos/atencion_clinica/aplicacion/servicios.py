"""Casos de uso de Agenda diaria y ciclo de vida de Consulta."""

from dataclasses import dataclass
from datetime import date, datetime

from app.compartido.errores import (
    ConflictoError,
    ErrorAplicacion,
    NoEncontradoError,
    ReglaNegocioError,
)
from app.compartido.eventos import BusEventos
from app.compartido.ids import ConsultaId, MedicoId, PacienteId
from app.compartido.tiempo import ahora_ecuador, fecha_hoy_ecuador, rango_dia_ecuador
from app.contextos.atencion_clinica.dominio.consulta import Consulta, ModoConsulta
from app.contextos.atencion_clinica.dominio.puertos import (
    DatosPacienteConsulta,
    ElementoAgenda,
    LectorPacienteParaConsulta,
    RepositorioConsultas,
    VerificadorCuotaPort,
)


@dataclass(frozen=True)
class DatosProgramarConsulta:
    """Datos para agendar una consulta futura o del día."""

    paciente_id: PacienteId
    programada_para: datetime
    modo: ModoConsulta | None = None
    nota_clinica: str | None = None


class ServicioAtencionClinica:
    """Orquesta agenda diaria, programación, inicio y transiciones de Consulta."""

    def __init__(
        self,
        repo_consultas: RepositorioConsultas,
        lector_paciente: LectorPacienteParaConsulta,
        verificador_cuota: VerificadorCuotaPort,
        bus_eventos: BusEventos | None = None,
    ) -> None:
        self._consultas = repo_consultas
        self._pacientes = lector_paciente
        self._cuota = verificador_cuota
        self._bus = bus_eventos or BusEventos()

    def listar_agenda(
        self,
        medico_id: MedicoId,
        fecha: date | None = None,
    ) -> list[ElementoAgenda]:
        """Lista las consultas programadas del médico en la fecha de Ecuador indicada."""
        dia = fecha if fecha is not None else fecha_hoy_ecuador()
        inicio, fin = rango_dia_ecuador(dia)
        return self._consultas.listar_agenda(medico_id, inicio, fin)

    def obtener_consulta(self, medico_id: MedicoId, consulta_id: ConsultaId) -> Consulta:
        consulta = self._consultas.obtener_por_id(medico_id, consulta_id)
        if consulta is None:
            raise NoEncontradoError("Consulta no encontrada.")
        return consulta

    def obtener_consulta_activa(self, medico_id: MedicoId) -> Consulta:
        activa = self._consultas.obtener_activa(medico_id)
        if activa is None:
            raise NoEncontradoError("No existe una consulta activa en curso.")
        return activa

    def programar_consulta(
        self,
        medico_id: MedicoId,
        datos: DatosProgramarConsulta,
    ) -> Consulta:
        paciente = self._obtener_paciente_o_fallar(medico_id, datos.paciente_id)
        modo = datos.modo if datos.modo is not None else _modo_por_idioma(paciente.idioma)
        consulta = Consulta.crear_programada(
            medico_id=medico_id,
            paciente_id=paciente.id,
            programada_para=datos.programada_para,
            modo=modo,
            nota_clinica=datos.nota_clinica,
        )
        return self._consultas.guardar(consulta)

    def iniciar_consulta_programada(
        self,
        medico_id: MedicoId,
        consulta_id: ConsultaId,
        modo: ModoConsulta | None = None,
        ahora: datetime | None = None,
    ) -> Consulta:
        """Inicia una consulta existente de la agenda validando activa, consentimiento y cuota."""
        consulta = self.obtener_consulta(medico_id, consulta_id)
        momento = ahora if ahora is not None else ahora_ecuador()
        self._validar_precondiciones_inicio(medico_id, consulta.paciente_id, momento)

        consulta.iniciar(medico_id=medico_id, cuando=momento, modo=modo)
        guardada = self._consultas.guardar(consulta)
        self._despachar_eventos(consulta)
        return guardada

    def iniciar_consulta_directa(
        self,
        medico_id: MedicoId,
        paciente_id: PacienteId,
        modo: ModoConsulta | None = None,
        ahora: datetime | None = None,
    ) -> Consulta:
        """Crea e inicia una consulta al instante desde la ficha del paciente."""
        momento = ahora if ahora is not None else ahora_ecuador()
        paciente = self._validar_precondiciones_inicio(medico_id, paciente_id, momento)
        modo_final = modo if modo is not None else _modo_por_idioma(paciente.idioma)

        consulta = Consulta.crear_programada(
            medico_id=medico_id,
            paciente_id=paciente.id,
            programada_para=momento,
            modo=modo_final,
        )
        consulta.iniciar(medico_id=medico_id, cuando=momento, modo=modo_final)
        guardada = self._consultas.guardar(consulta)
        self._despachar_eventos(consulta)
        return guardada

    def pasar_a_dialogo(self, medico_id: MedicoId, consulta_id: ConsultaId) -> Consulta:
        """Pasa una consulta en_curso a en_dialogo (Diálogo de Cierre)."""
        consulta = self.obtener_consulta(medico_id, consulta_id)
        consulta.pasar_a_dialogo(medico_id=medico_id)
        guardada = self._consultas.guardar(consulta)
        self._despachar_eventos(consulta)
        return guardada

    def cancelar_consulta(self, medico_id: MedicoId, consulta_id: ConsultaId) -> Consulta:
        """Cancela una consulta que aún no ha sido guardada."""
        consulta = self.obtener_consulta(medico_id, consulta_id)
        consulta.cancelar(medico_id=medico_id)
        guardada = self._consultas.guardar(consulta)
        self._despachar_eventos(consulta)
        return guardada

    def _obtener_paciente_o_fallar(
        self,
        medico_id: MedicoId,
        paciente_id: PacienteId,
    ) -> DatosPacienteConsulta:
        paciente = self._pacientes.obtener_datos_paciente(medico_id, paciente_id)
        if paciente is None:
            raise NoEncontradoError("Paciente no encontrado.")
        return paciente

    def _validar_precondiciones_inicio(
        self,
        medico_id: MedicoId,
        paciente_id: PacienteId,
        momento: datetime,
    ) -> DatosPacienteConsulta:
        if self._consultas.obtener_activa(medico_id) is not None:
            raise ConflictoError("El médico ya tiene una consulta activa en curso.")

        paciente = self._obtener_paciente_o_fallar(medico_id, paciente_id)
        if not paciente.consentimiento_audio or paciente.consentimiento_audio_en is None:
            raise ReglaNegocioError(
                "El paciente no cuenta con consentimiento de audio vigente (LOPDP).",
                codigo="consentimiento_audio_requerido",
            )

        estado_cuota = self._cuota.verificar_disponibilidad(medico_id, momento)
        if not estado_cuota.puede_iniciar:
            raise ErrorAplicacion(
                mensaje="Alcanzaste tu cuota diaria de consultas; se reinicia a las 00:00.",
                codigo="cuota_diaria_agotada",
                status_code=422,
                detalle={"se_reinicia_en": estado_cuota.se_reinicia_en.isoformat()},
            )
        return paciente

    def _despachar_eventos(self, consulta: Consulta) -> None:
        for evento in consulta.extraer_eventos():
            self._bus.publicar(evento)


def _modo_por_idioma(idioma: str) -> ModoConsulta:
    if idioma == "espanol":
        return ModoConsulta.MISMO_IDIOMA
    return ModoConsulta.INTERPRETE
