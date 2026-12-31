"""Endpoints FastAPI de Asistencia Kinti: /dictado y turnos de consulta."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, File, Form, UploadFile, status
from sqlalchemy.orm import Session

from app.compartido.auth import MedicoAutenticado, obtener_medico_actual
from app.compartido.bd import obtener_sesion
from app.compartido.config import obtener_configuracion
from app.compartido.ids import ConsultaId, MedicoId
from app.contextos.asistencia_kinti.api.esquemas import (
    AudioDescartadoResponse,
    CrearTurnoTextoRequest,
    DictadoResponse,
    TurnoResponse,
)
from app.contextos.asistencia_kinti.aplicacion.servicios import (
    DatosTurnoAudio,
    DatosTurnoTexto,
    ServicioAsistenciaKinti,
)
from app.contextos.asistencia_kinti.dominio.audio_temporal import FormatoAudio
from app.contextos.asistencia_kinti.dominio.turno import HablanteTurno, IdiomaTurno, TipoTurno
from app.contextos.asistencia_kinti.infraestructura.almacen_redis import (
    AlmacenAudioTemporalRedis,
)
from app.contextos.asistencia_kinti.infraestructura.cliente_ia_http import ClienteIAHTTP
from app.contextos.asistencia_kinti.infraestructura.repositorio_turnos import (
    LectorIdentificadoresKintiSQLAlchemy,
    RepositorioTurnosSQLAlchemy,
    ValidadorConsultaActivaSQLAlchemy,
)

router_dictado = APIRouter(prefix="/dictado", tags=["asistencia-kinti"])
router_turnos = APIRouter(prefix="/consultas", tags=["asistencia-kinti"])


def obtener_servicio_kinti(
    sesion: Annotated[Session, Depends(obtener_sesion)],
) -> ServicioAsistenciaKinti:
    """Construye ServicioAsistenciaKinti con Redis, ClienteIAHTTP y SQLAlchemy."""
    config = obtener_configuracion()
    cliente_ia = ClienteIAHTTP.desde_configuracion(config)
    return ServicioAsistenciaKinti(
        almacen_audio=AlmacenAudioTemporalRedis.desde_configuracion(config),
        transcriptor=cliente_ia,
        traductor=cliente_ia,
        repo_turnos=RepositorioTurnosSQLAlchemy(sesion),
        validador_consulta=ValidadorConsultaActivaSQLAlchemy(sesion),
        lector_identificadores=LectorIdentificadoresKintiSQLAlchemy(sesion),
    )


@router_dictado.post("", response_model=DictadoResponse)
def transcribir_dictado(
    medico_auth: Annotated[MedicoAutenticado, Depends(obtener_medico_actual)],
    servicio: Annotated[ServicioAsistenciaKinti, Depends(obtener_servicio_kinti)],
    audio: Annotated[UploadFile, File(description="Fragmento de audio en español")],
    formato_audio: Annotated[FormatoAudio, Form()] = FormatoAudio.WAV,
) -> DictadoResponse:
    """Transcribe un dictado clínico en español sin guardar audio permanente."""
    contenido = audio.file.read()
    resultado = servicio.dictar_texto(
        medico_id=MedicoId(medico_auth.id),
        contenido_audio=contenido,
        formato_audio=formato_audio,
    )
    return DictadoResponse(texto=resultado.texto, idioma=resultado.idioma)


@router_turnos.get("/{consulta_id}/turnos", response_model=list[TurnoResponse])
def listar_turnos_consulta(
    consulta_id: UUID,
    medico_auth: Annotated[MedicoAutenticado, Depends(obtener_medico_actual)],
    servicio: Annotated[ServicioAsistenciaKinti, Depends(obtener_servicio_kinti)],
) -> list[TurnoResponse]:
    """Lista los turnos registrados en la consulta ordenados secuencialmente."""
    turnos = servicio.listar_turnos(MedicoId(medico_auth.id), ConsultaId(consulta_id))
    return [TurnoResponse.desde_dominio(t) for t in turnos]


@router_turnos.post(
    "/{consulta_id}/turnos/audio",
    response_model=TurnoResponse,
    status_code=status.HTTP_201_CREATED,
)
def registrar_turno_audio(
    consulta_id: UUID,
    medico_auth: Annotated[MedicoAutenticado, Depends(obtener_medico_actual)],
    servicio: Annotated[ServicioAsistenciaKinti, Depends(obtener_servicio_kinti)],
    audio: Annotated[UploadFile, File(description="Fragmento de voz del turno")],
    hablante: Annotated[HablanteTurno, Form()],
    tipo: Annotated[TipoTurno, Form()] = TipoTurno.TRANSCRIPCION,
    idioma: Annotated[IdiomaTurno, Form()] = IdiomaTurno.ESPANOL,
    formato_audio: Annotated[FormatoAudio, Form()] = FormatoAudio.WAV,
    traducir_a: Annotated[IdiomaTurno | None, Form()] = None,
    marca_sensor: Annotated[str | None, Form()] = None,
) -> TurnoResponse:
    """Procesa un fragmento de audio vía Redis + IA y persiste solo el texto del turno."""
    contenido = audio.file.read()
    datos = DatosTurnoAudio(
        contenido_audio=contenido,
        formato_audio=formato_audio,
        hablante=hablante,
        tipo=tipo,
        idioma=idioma,
        traducir_a=traducir_a,
        marca_sensor=marca_sensor,
    )
    turno = servicio.registrar_turno_desde_audio(
        medico_id=MedicoId(medico_auth.id),
        consulta_id=ConsultaId(consulta_id),
        datos=datos,
    )
    return TurnoResponse.desde_dominio(turno)


@router_turnos.post(
    "/{consulta_id}/turnos",
    response_model=TurnoResponse,
    status_code=status.HTTP_201_CREATED,
)
def registrar_turno_texto(
    consulta_id: UUID,
    cuerpo: CrearTurnoTextoRequest,
    medico_auth: Annotated[MedicoAutenticado, Depends(obtener_medico_actual)],
    servicio: Annotated[ServicioAsistenciaKinti, Depends(obtener_servicio_kinti)],
) -> TurnoResponse:
    """Registra un turno de texto (diálogo o frase Plan B) con traducción opcional."""
    datos = DatosTurnoTexto(
        hablante=cuerpo.hablante,
        tipo=cuerpo.tipo,
        idioma=cuerpo.idioma,
        texto_original=cuerpo.texto_original,
        texto_traducido=cuerpo.texto_traducido,
        traducir_a=cuerpo.traducir_a,
        marca_sensor=cuerpo.marca_sensor,
    )
    turno = servicio.registrar_turno_texto(
        medico_id=MedicoId(medico_auth.id),
        consulta_id=ConsultaId(consulta_id),
        datos=datos,
    )
    return TurnoResponse.desde_dominio(turno)


@router_turnos.delete(
    "/{consulta_id}/audio-temporal",
    response_model=AudioDescartadoResponse,
)
def purgar_audio_temporal(
    consulta_id: UUID,
    medico_auth: Annotated[MedicoAutenticado, Depends(obtener_medico_actual)],
    servicio: Annotated[ServicioAsistenciaKinti, Depends(obtener_servicio_kinti)],
) -> AudioDescartadoResponse:
    """Elimina cualquier fragmento de audio temporal remanente de la consulta en Redis."""
    eliminados = servicio.descartar_audio_consulta(
        medico_id=MedicoId(medico_auth.id),
        consulta_id=ConsultaId(consulta_id),
    )
    return AudioDescartadoResponse(eliminados=eliminados)
