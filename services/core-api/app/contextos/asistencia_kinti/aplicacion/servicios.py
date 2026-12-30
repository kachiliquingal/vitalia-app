"""Casos de uso de Asistencia Kinti: dictado, turnos por voz/texto y limpieza Redis."""

from dataclasses import dataclass

from app.compartido.errores import ReglaNegocioError
from app.compartido.eventos import BusEventos
from app.compartido.ids import ConsultaId, MedicoId, nuevo_uuid
from app.contextos.asistencia_kinti.dominio.audio_temporal import (
    ContextoAudio,
    FormatoAudio,
    ReferenciaAudioTemporal,
    validar_contenido_audio,
)
from app.contextos.asistencia_kinti.dominio.eventos import AudioDescartado, TurnoRegistrado
from app.contextos.asistencia_kinti.dominio.puertos import (
    AlmacenAudioTemporalPort,
    RepositorioTurnos,
    ResultadoTranscripcion,
    TraductorPort,
    TranscriptorPort,
    ValidadorConsultaActivaPort,
)
from app.contextos.asistencia_kinti.dominio.puertos_ia import LectorIdentificadoresKintiPort
from app.contextos.asistencia_kinti.dominio.turno import (
    HablanteTurno,
    IdiomaTurno,
    TipoTurno,
    Turno,
)

IDIOMAS_SOPORTADOS_IA_P0 = frozenset({IdiomaTurno.ESPANOL, IdiomaTurno.KICHWA})


@dataclass(frozen=True)
class DatosTurnoAudio:
    """Entrada para procesar un fragmento de voz turno a turno."""

    contenido_audio: bytes
    formato_audio: FormatoAudio
    hablante: HablanteTurno
    tipo: TipoTurno = TipoTurno.TRANSCRIPCION
    idioma: IdiomaTurno = IdiomaTurno.ESPANOL
    traducir_a: IdiomaTurno | None = None
    marca_sensor: str | None = None


@dataclass(frozen=True)
class DatosTurnoTexto:
    """Entrada para registrar un turno ya transcrito o de diálogo/Plan B."""

    hablante: HablanteTurno
    tipo: TipoTurno
    idioma: IdiomaTurno
    texto_original: str
    texto_traducido: str | None = None
    traducir_a: IdiomaTurno | None = None
    marca_sensor: str | None = None


class ServicioAsistenciaKinti:
    """Orquesta Audio Temporal en Redis, llamadas a services/ai y persistencia en turnos."""

    def __init__(
        self,
        almacen_audio: AlmacenAudioTemporalPort,
        transcriptor: TranscriptorPort,
        traductor: TraductorPort,
        repo_turnos: RepositorioTurnos,
        validador_consulta: ValidadorConsultaActivaPort,
        bus_eventos: BusEventos | None = None,
        lector_identificadores: LectorIdentificadoresKintiPort | None = None,
    ) -> None:
        self._audio = almacen_audio
        self._transcriptor = transcriptor
        self._traductor = traductor
        self._turnos = repo_turnos
        self._validador = validador_consulta
        self._bus = bus_eventos or BusEventos()
        self._lector_identificadores = lector_identificadores

    def dictar_texto(
        self,
        *,
        medico_id: MedicoId,
        contenido_audio: bytes,
        formato_audio: FormatoAudio = FormatoAudio.WAV,
    ) -> ResultadoTranscripcion:
        """Transcribe dictado en español usando Redis temporal y borra el audio al terminar."""
        datos = validar_contenido_audio(contenido_audio)
        referencia = ReferenciaAudioTemporal.crear(
            contexto=ContextoAudio.DICTADO,
            origen_id=medico_id,
        )
        clave = self._audio.guardar(referencia, datos)
        try:
            resultado = self._transcriptor.transcribir(
                audio_ref=clave,
                contexto=ContextoAudio.DICTADO,
                formato=formato_audio,
                idioma=IdiomaTurno.ESPANOL.value,
            )
        finally:
            self._eliminar_clave_seguro(clave)
        return resultado

    def listar_turnos(
        self,
        medico_id: MedicoId,
        consulta_id: ConsultaId,
    ) -> list[Turno]:
        """Devuelve los turnos de una consulta del médico ordenados por orden."""
        self._validador.verificar_pertenencia(medico_id, consulta_id)
        return self._turnos.listar_por_consulta(medico_id, consulta_id)

    def registrar_turno_desde_audio(
        self,
        *,
        medico_id: MedicoId,
        consulta_id: ConsultaId,
        datos: DatosTurnoAudio,
    ) -> Turno:
        """Guarda audio temporal en Redis, transcribe/traduce en IA, guarda texto y borra audio."""
        self._validador.verificar_consulta_activa(medico_id, consulta_id)
        _validar_idioma_p0(datos.idioma)
        if datos.traducir_a is not None:
            _validar_idioma_p0(datos.traducir_a)

        audio_bytes = validar_contenido_audio(datos.contenido_audio)
        referencia = ReferenciaAudioTemporal.crear(
            contexto=ContextoAudio.TURNO,
            origen_id=consulta_id,
        )
        clave = self._audio.guardar(referencia, audio_bytes)
        try:
            transcripcion = self._transcriptor.transcribir(
                audio_ref=clave,
                contexto=ContextoAudio.TURNO,
                formato=datos.formato_audio,
                idioma=datos.idioma.value,
            )
        finally:
            self._eliminar_clave_seguro(clave)

        texto_original = transcripcion.texto.strip()
        if not texto_original:
            raise ReglaNegocioError(
                "No se detectó voz entendible en el fragmento de audio.",
                codigo="transcripcion_vacia",
            )

        texto_traducido: str | None = None
        if datos.traducir_a is not None and datos.traducir_a != datos.idioma:
            texto_traducido = self._traducir_con_lopdp(
                medico_id=medico_id,
                consulta_id=consulta_id,
                texto=texto_original,
                idioma_origen=datos.idioma.value,
                idioma_destino=datos.traducir_a.value,
            )

        return self._persistir_turno(
            medico_id=medico_id,
            consulta_id=consulta_id,
            tipo=datos.tipo,
            hablante=datos.hablante,
            idioma=datos.idioma,
            texto_original=texto_original,
            texto_traducido=texto_traducido,
            marca_sensor=datos.marca_sensor,
        )

    def registrar_turno_texto(
        self,
        *,
        medico_id: MedicoId,
        consulta_id: ConsultaId,
        datos: DatosTurnoTexto,
    ) -> Turno:
        """Registra un turno de texto (diálogo o Plan B) y traduce opcionalmente vía IA."""
        self._validador.verificar_consulta_activa(medico_id, consulta_id)
        texto_traducido = datos.texto_traducido
        if (
            texto_traducido is None
            and datos.traducir_a is not None
            and datos.traducir_a != datos.idioma
        ):
            _validar_idioma_p0(datos.idioma)
            _validar_idioma_p0(datos.traducir_a)
            texto_traducido = self._traducir_con_lopdp(
                medico_id=medico_id,
                consulta_id=consulta_id,
                texto=datos.texto_original.strip(),
                idioma_origen=datos.idioma.value,
                idioma_destino=datos.traducir_a.value,
            )

        return self._persistir_turno(
            medico_id=medico_id,
            consulta_id=consulta_id,
            tipo=datos.tipo,
            hablante=datos.hablante,
            idioma=datos.idioma,
            texto_original=datos.texto_original,
            texto_traducido=texto_traducido,
            marca_sensor=datos.marca_sensor,
        )

    def descartar_audio_consulta(
        self,
        *,
        medico_id: MedicoId,
        consulta_id: ConsultaId,
    ) -> int:
        """Purga cualquier fragmento temporal pendiente de la consulta en Redis."""
        self._validador.verificar_pertenencia(medico_id, consulta_id)
        eliminadas = self._audio.eliminar_por_consulta(consulta_id)
        self._bus.publicar(
            AudioDescartado(
                referencia=ReferenciaAudioTemporal.prefijo_consulta(consulta_id),
                cantidad_eliminada=eliminadas,
            )
        )
        return eliminadas

    def _traducir_con_lopdp(
        self,
        *,
        medico_id: MedicoId,
        consulta_id: ConsultaId,
        texto: str,
        idioma_origen: str,
        idioma_destino: str,
    ) -> str:
        identificadores = (
            self._lector_identificadores.obtener_identificadores(medico_id, consulta_id)
            if self._lector_identificadores is not None
            else None
        )
        if identificadores is not None:
            traduccion = self._traductor.traducir(
                texto=texto,
                idioma_origen=idioma_origen,
                idioma_destino=idioma_destino,
                identificadores_paciente=identificadores,
            )
        else:
            traduccion = self._traductor.traducir(
                texto=texto,
                idioma_origen=idioma_origen,
                idioma_destino=idioma_destino,
            )
        return traduccion.texto_traducido

    def _persistir_turno(
        self,
        *,
        medico_id: MedicoId,
        consulta_id: ConsultaId,
        tipo: TipoTurno,
        hablante: HablanteTurno,
        idioma: IdiomaTurno,
        texto_original: str,
        texto_traducido: str | None,
        marca_sensor: str | None,
    ) -> Turno:
        siguiente_orden = self._turnos.obtener_siguiente_orden(medico_id, consulta_id)
        turno = Turno(
            id=nuevo_uuid(),
            consulta_id=consulta_id,
            medico_id=medico_id,
            orden=siguiente_orden,
            tipo=tipo,
            hablante=hablante,
            idioma=idioma,
            texto_original=texto_original,
            texto_traducido=texto_traducido,
            marca_sensor=marca_sensor,
        )
        guardado = self._turnos.guardar(turno)
        self._bus.publicar(
            TurnoRegistrado(
                turno_id=guardado.id,
                consulta_id=consulta_id,
                medico_id=medico_id,
                orden=guardado.orden,
            )
        )
        return guardado

    def _eliminar_clave_seguro(self, clave: str) -> None:
        eliminada = self._audio.eliminar(clave)
        self._bus.publicar(
            AudioDescartado(
                referencia=clave,
                cantidad_eliminada=1 if eliminada else 0,
            )
        )


def _validar_idioma_p0(idioma: IdiomaTurno) -> None:
    if idioma not in IDIOMAS_SOPORTADOS_IA_P0:
        raise ReglaNegocioError(
            "El servicio de IA en esta versión solo soporta español y kichwa.",
            codigo="idioma_ia_no_soportado",
        )
