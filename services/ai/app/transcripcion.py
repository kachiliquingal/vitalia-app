"""Transcripción en memoria de Audio Temporal en español con Faster-Whisper (PF-55)."""

import io
import logging
import math
import threading
from collections.abc import Callable, Iterable
from pathlib import Path
from typing import Any, Protocol

import av

from app.config import ConfiguracionAI, obtener_configuracion
from app.contratos import IdiomaKinti, RespuestaTranscribir
from app.errores import (
    ErrorAsrKichwaBloqueado,
    ErrorAudioTemporalInvalido,
    ErrorModeloNoDisponible,
    ErrorServicioIA,
)
from app.modelos import whisper_esta_descargado

logger = logging.getLogger(__name__)


class MotorWhisper(Protocol):
    def transcribe(
        self,
        audio: io.BytesIO,
        *,
        language: str,
        beam_size: int,
        condition_on_previous_text: bool,
    ) -> tuple[Iterable[Any], Any]: ...


class TranscriptorAudio(Protocol):
    def transcribir(
        self,
        audio_bytes: bytes,
        *,
        idioma: IdiomaKinti = IdiomaKinti.ESPANOL,
    ) -> RespuestaTranscribir: ...


def validar_idioma_transcripcion(idioma: IdiomaKinti) -> None:
    """Rechaza con 501 el ASR en Kichwa bloqueado en Sprint 1 según ADR-0003."""
    if idioma == IdiomaKinti.KICHWA:
        raise ErrorAsrKichwaBloqueado()


def resolver_nombre_modelo_whisper(identificador: str) -> str:
    """Normaliza el nombre público del modelo reportado en RespuestaTranscribir."""
    limpio = identificador.strip().strip("/")
    if "/" in limpio:
        final = limpio.rsplit("/", maxsplit=1)[-1]
        return final if final.startswith("faster-whisper-") else limpio
    if limpio.startswith("faster-whisper-"):
        return limpio
    return f"faster-whisper-{limpio}"


def _crear_motor_whisper_local(directorio_modelo: Path) -> MotorWhisper:
    from faster_whisper import WhisperModel

    return WhisperModel(
        str(directorio_modelo),
        device="cpu",
        compute_type="int8",
        local_files_only=True,
    )


class TranscriptorFasterWhisper:
    """Transcribe bytes de audio en memoria RAM usando únicamente el modelo local en /models."""

    def __init__(
        self,
        config: ConfiguracionAI | None = None,
        fabrica_modelo: Callable[[Path], MotorWhisper] = _crear_motor_whisper_local,
    ) -> None:
        self._config = config or obtener_configuracion()
        self._fabrica_modelo = fabrica_modelo
        self._nombre_modelo = resolver_nombre_modelo_whisper(self._config.whisper_model)
        self._candado = threading.Lock()
        self._motor: MotorWhisper | None = None

    def _obtener_motor(self) -> MotorWhisper:
        if self._motor is not None:
            return self._motor

        with self._candado:
            if self._motor is not None:
                return self._motor

            directorio = self._config.whisper_model_dir
            if not whisper_esta_descargado(directorio):
                raise ErrorModeloNoDisponible()

            try:
                self._motor = self._fabrica_modelo(directorio)
            except ErrorServicioIA:
                raise
            except Exception as exc:
                logger.warning("No se pudo inicializar el modelo local Faster-Whisper.")
                raise ErrorModeloNoDisponible() from exc

            return self._motor

    def transcribir(
        self,
        audio_bytes: bytes,
        *,
        idioma: IdiomaKinti = IdiomaKinti.ESPANOL,
    ) -> RespuestaTranscribir:
        validar_idioma_transcripcion(idioma)

        if not isinstance(audio_bytes, bytes | bytearray) or len(audio_bytes) == 0:
            raise ErrorAudioTemporalInvalido()

        motor = self._obtener_motor()
        flujo_memoria = io.BytesIO(bytes(audio_bytes))

        try:
            segmentos, info = motor.transcribe(
                flujo_memoria,
                language="es",
                beam_size=5,
                condition_on_previous_text=False,
            )
            fragmentos = [
                texto_limpio
                for segmento in segmentos
                if (texto_limpio := str(getattr(segmento, "text", "")).strip())
            ]
            duracion_seg = float(getattr(info, "duration", 0.0) or 0.0)
        except ErrorServicioIA:
            raise
        except (av.FFmpegError, ValueError, EOFError) as exc:
            # Nunca se registran bytes de audio ni transcripciones en logs (LOPDP).
            logger.warning("No se pudo decodificar el Audio Temporal en memoria.")
            raise ErrorAudioTemporalInvalido() from exc
        except Exception as exc:
            logger.warning("Fallo inesperado del motor local Faster-Whisper.")
            raise ErrorModeloNoDisponible() from exc

        duracion_ms = round(duracion_seg * 1000) if math.isfinite(duracion_seg) else 0

        return RespuestaTranscribir(
            texto=" ".join(fragmentos),
            idioma=idioma,
            duracion_ms=max(0, duracion_ms),
            modelo=self._nombre_modelo,
        )


def crear_transcriptor_whisper(
    config: ConfiguracionAI | None = None,
) -> TranscriptorFasterWhisper:
    return TranscriptorFasterWhisper(config=config)
