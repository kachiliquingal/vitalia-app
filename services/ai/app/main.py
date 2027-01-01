"""Punto de entrada del servicio de IA (contexto Asistencia Kinti)."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI, Query, Request

from app.audio_temporal import LectorAudioTemporal, crear_lector_audio_temporal
from app.catalogo_frases import (
    cargar_archivo_catalogo,
    listar_frases_plan_b,
    obtener_glosario_clinico,
)
from app.contratos import (
    CategoriaFrasePlanB,
    PeticionTranscribir,
    RespuestaCatalogoFrases,
    RespuestaSalud,
    RespuestaTranscribir,
)
from app.errores import registrar_manejadores_errores
from app.transcripcion import (
    TranscriptorAudio,
    crear_transcriptor_whisper,
    validar_idioma_transcripcion,
)


@asynccontextmanager
async def ciclo_vida_servicio(aplicacion: FastAPI) -> AsyncIterator[None]:
    cargar_archivo_catalogo()
    obtener_glosario_clinico()
    lector = crear_lector_audio_temporal()
    aplicacion.state.lector_audio = lector
    aplicacion.state.transcriptor = crear_transcriptor_whisper()
    try:
        yield
    finally:
        lector.cerrar()
        aplicacion.state.lector_audio = None
        aplicacion.state.transcriptor = None


app = FastAPI(
    title="VITALIA+ · servicio de IA",
    version="0.1.0",
    description="Whisper, Plan B Kichwa, MMS-TTS y Gemini detrás de puertos propios.",
    lifespan=ciclo_vida_servicio,
)
registrar_manejadores_errores(app)


def obtener_lector_audio(request: Request) -> LectorAudioTemporal:
    lector: LectorAudioTemporal | None = getattr(request.app.state, "lector_audio", None)
    if lector is None:
        lector = crear_lector_audio_temporal()
        request.app.state.lector_audio = lector
    return lector


def obtener_transcriptor(request: Request) -> TranscriptorAudio:
    transcriptor: TranscriptorAudio | None = getattr(request.app.state, "transcriptor", None)
    if transcriptor is None:
        transcriptor = crear_transcriptor_whisper()
        request.app.state.transcriptor = transcriptor
    return transcriptor


@app.get("/health", response_model=RespuestaSalud, tags=["plataforma"])
def health() -> RespuestaSalud:
    """Indica que el servicio está arriba. Lo usan Docker Compose y el hito DEV-09."""
    return RespuestaSalud()


@app.post("/transcribir", response_model=RespuestaTranscribir, tags=["asistencia-kinti"])
def transcribir(
    peticion: PeticionTranscribir,
    lector: Annotated[LectorAudioTemporal, Depends(obtener_lector_audio)],
    transcriptor: Annotated[TranscriptorAudio, Depends(obtener_transcriptor)],
) -> RespuestaTranscribir:
    """Transcribe Audio Temporal desde Redis en memoria para Turnos y dictado."""
    validar_idioma_transcripcion(peticion.idioma)
    audio_bytes = lector.leer(peticion.audio_ref)
    return transcriptor.transcribir(audio_bytes, idioma=peticion.idioma)


@app.get("/frases", response_model=RespuestaCatalogoFrases, tags=["asistencia-kinti"])
def listar_frases(
    categoria: Annotated[
        CategoriaFrasePlanB | None,
        Query(description="Filtra las frases por etapa clínica de la Consulta."),
    ] = None,
) -> RespuestaCatalogoFrases:
    """Devuelve el catálogo validado Plan B ES-Kichwa desde memoria sin modelos cargados."""
    return listar_frases_plan_b(categoria)
