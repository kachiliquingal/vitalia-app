import io
import logging
import wave
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import av
import pytest
from fastapi.testclient import TestClient
from faster_whisper.audio import decode_audio
from redis import exceptions as redis_exc

from app.audio_temporal import LectorAudioTemporalRedis
from app.config import ConfiguracionAI
from app.contratos import RespuestaError, RespuestaTranscribir
from app.main import app, obtener_lector_audio, obtener_transcriptor
from app.transcripcion import (
    MotorWhisper,
    TranscriptorFasterWhisper,
    resolver_nombre_modelo_whisper,
)

REF_TURNO = "audio:turno:7c9e6679-7425-40de-944b-e07fc1f90ae7:3fa85f64-5717-4562-b3fc-2c963f66afa6"
REF_DICTADO = (
    "audio:dictado:9b1deb4d-3b7d-4bad-9bdd-2b0d7b3dcb6d:1b9d6bcd-bbfd-4b2d-9b5d-ab8dfbbd4bed"
)


def _generar_wav_memoria() -> bytes:
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as archivo_wav:
        archivo_wav.setnchannels(1)
        archivo_wav.setsampwidth(2)
        archivo_wav.setframerate(16000)
        archivo_wav.writeframes(b"\x00\x00" * 1600)
    return buffer.getvalue()


@dataclass
class _SegmentoSimulado:
    text: str


@dataclass
class _InfoTranscripcionSimulada:
    duration: float = 4.12


class _RedisSimulado:
    def __init__(self, *, caido: bool = False, detalle_fallo: str = "") -> None:
        self._almacen: dict[str, bytes] = {}
        self._claves_tipo_invalido: set[str] = set()
        self._caido = caido
        self._detalle_fallo = detalle_fallo
        self.lecturas: list[str] = []
        self.cerrado = False

    def guardar(self, clave: str, contenido: bytes) -> None:
        self._claves_tipo_invalido.discard(clave)
        self._almacen[clave] = contenido

    def guardar_tipo_invalido(self, clave: str) -> None:
        self._almacen.pop(clave, None)
        self._claves_tipo_invalido.add(clave)

    def expirar(self, clave: str) -> None:
        self._almacen.pop(clave, None)
        self._claves_tipo_invalido.discard(clave)

    def get(self, name: str) -> bytes | None:
        self.lecturas.append(name)
        if self._caido:
            raise redis_exc.ConnectionError(self._detalle_fallo or "Redis no disponible")
        if name in self._claves_tipo_invalido:
            msg = "WRONGTYPE Operation against a key holding the wrong kind of value"
            raise redis_exc.ResponseError(msg)
        return self._almacen.get(name)

    def close(self) -> None:
        self.cerrado = True


class _MotorWhisperSimulado:
    def __init__(self, textos: list[str], duracion_seg: float = 4.12) -> None:
        self._textos = textos
        self._duracion_seg = duracion_seg
        self.llamadas: list[tuple[bytes, str]] = []

    def transcribe(
        self,
        audio: io.BytesIO,
        *,
        language: str,
        beam_size: int,
        condition_on_previous_text: bool,
    ) -> tuple[list[_SegmentoSimulado], _InfoTranscripcionSimulada]:
        assert isinstance(audio, io.BytesIO)
        assert beam_size == 5
        assert condition_on_previous_text is False
        contenido = audio.read()
        if contenido.startswith(b"CORRUPTO"):
            msg = "Contenedor de audio inválido o truncado"
            raise ValueError(msg)
        self.llamadas.append((contenido, language))
        segmentos = [_SegmentoSimulado(text=parte) for parte in self._textos]
        return segmentos, _InfoTranscripcionSimulada(duration=self._duracion_seg)


def _preparar_modelo_local(base_dir: Path) -> ConfiguracionAI:
    config = ConfiguracionAI(_env_file=None, models_dir=base_dir / "models")
    config.whisper_model_dir.mkdir(parents=True, exist_ok=True)
    (config.whisper_model_dir / "config.json").write_text("{}", encoding="utf-8")
    (config.whisper_model_dir / "model.bin").write_bytes(b"pesos_whisper_locales")
    return config


@pytest.fixture(autouse=True)
def _limpiar_dependencias() -> Any:
    app.dependency_overrides.clear()
    yield
    app.dependency_overrides.clear()


def test_transcribir_turno_y_dictado_en_espanol_en_memoria_sin_tocar_disco(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    config = _preparar_modelo_local(tmp_path)
    carpeta_trabajo = tmp_path / "trabajo_limpio"
    carpeta_trabajo.mkdir()
    monkeypatch.chdir(carpeta_trabajo)

    wav_bytes = _generar_wav_memoria()
    redis_simulado = _RedisSimulado()
    redis_simulado.guardar(REF_TURNO, wav_bytes)
    redis_simulado.guardar(REF_DICTADO, wav_bytes)

    motor = _MotorWhisperSimulado(
        [" Paciente refiere dolor de cabeza ", "y fiebre desde ayer. "],
        duracion_seg=4.12,
    )
    cargas_modelo: list[Path] = []

    def fabrica_espia(directorio: Path) -> MotorWhisper:
        cargas_modelo.append(directorio)
        return motor

    lector = LectorAudioTemporalRedis(redis_simulado)
    transcriptor = TranscriptorFasterWhisper(config=config, fabrica_modelo=fabrica_espia)
    app.dependency_overrides[obtener_lector_audio] = lambda: lector
    app.dependency_overrides[obtener_transcriptor] = lambda: transcriptor

    cliente = TestClient(app)

    resp_turno = cliente.post(
        "/transcribir",
        json={
            "audio_ref": REF_TURNO,
            "formato_audio": "wav",
            "idioma": "espanol",
            "contexto": "turno",
        },
    )
    assert resp_turno.status_code == 200
    datos_turno = RespuestaTranscribir.model_validate(resp_turno.json())
    assert datos_turno.texto == "Paciente refiere dolor de cabeza y fiebre desde ayer."
    assert datos_turno.idioma == "espanol"
    assert datos_turno.duracion_ms == 4120
    assert datos_turno.modelo == "faster-whisper-small"

    resp_dictado = cliente.post(
        "/transcribir",
        json={
            "audio_ref": REF_DICTADO,
            "formato_audio": "m4a",
            "idioma": "espanol",
            "contexto": "dictado",
        },
    )
    assert resp_dictado.status_code == 200
    datos_dictado = RespuestaTranscribir.model_validate(resp_dictado.json())
    assert datos_dictado.idioma == "espanol"
    assert datos_dictado.modelo == "faster-whisper-small"

    assert cargas_modelo == [config.whisper_model_dir]
    assert motor.llamadas == [(wav_bytes, "es"), (wav_bytes, "es")]
    assert list(carpeta_trabajo.iterdir()) == []


def test_transcribir_responde_404_cuando_referencia_no_existe_o_expiro(tmp_path: Path) -> None:
    config = _preparar_modelo_local(tmp_path)
    redis_simulado = _RedisSimulado()
    redis_simulado.guardar(REF_TURNO, _generar_wav_memoria())
    redis_simulado.expirar(REF_TURNO)

    lector = LectorAudioTemporalRedis(redis_simulado)
    app.dependency_overrides[obtener_lector_audio] = lambda: lector
    app.dependency_overrides[obtener_transcriptor] = lambda: TranscriptorFasterWhisper(
        config=config,
        fabrica_modelo=lambda _: _MotorWhisperSimulado(["Hola"]),
    )

    cliente = TestClient(app)
    respuesta = cliente.post("/transcribir", json={"audio_ref": REF_TURNO})

    assert respuesta.status_code == 404
    error = RespuestaError.model_validate(respuesta.json())
    assert error.error.codigo == "audio_temporal_no_encontrado"


def test_transcribir_responde_422_en_validacion_audio_vacio_y_audio_corrupto(
    tmp_path: Path,
) -> None:
    config = _preparar_modelo_local(tmp_path)
    redis_simulado = _RedisSimulado()
    redis_simulado.guardar(REF_TURNO, b"")
    redis_simulado.guardar(REF_DICTADO, b"CORRUPTO_NO_ES_AUDIO")

    lector = LectorAudioTemporalRedis(redis_simulado)
    app.dependency_overrides[obtener_lector_audio] = lambda: lector
    app.dependency_overrides[obtener_transcriptor] = lambda: TranscriptorFasterWhisper(
        config=config,
        fabrica_modelo=lambda _: _MotorWhisperSimulado(["Texto"]),
    )

    cliente = TestClient(app)

    resp_invalida = cliente.post(
        "/transcribir",
        json={"audio_ref": REF_TURNO, "contexto": "dictado"},
    )
    assert resp_invalida.status_code == 422
    error_invalida = RespuestaError.model_validate(resp_invalida.json())
    assert error_invalida.error.codigo == "validacion_invalida"

    resp_vacio = cliente.post("/transcribir", json={"audio_ref": REF_TURNO, "contexto": "turno"})
    assert resp_vacio.status_code == 422
    error_vacio = RespuestaError.model_validate(resp_vacio.json())
    assert error_vacio.error.codigo == "audio_temporal_invalido"

    resp_corrupto = cliente.post(
        "/transcribir",
        json={"audio_ref": REF_DICTADO, "contexto": "dictado"},
    )
    assert resp_corrupto.status_code == 422
    error_corrupto = RespuestaError.model_validate(resp_corrupto.json())
    assert error_corrupto.error.codigo == "audio_temporal_invalido"

    redis_simulado.guardar_tipo_invalido(REF_TURNO)
    resp_tipo_invalido = cliente.post(
        "/transcribir",
        json={"audio_ref": REF_TURNO, "contexto": "turno"},
    )
    assert resp_tipo_invalido.status_code == 422
    error_tipo = RespuestaError.model_validate(resp_tipo_invalido.json())
    assert error_tipo.error.codigo == "audio_temporal_invalido"


def test_transcribir_responde_501_en_kichwa_sin_consultar_redis_ni_modelo(tmp_path: Path) -> None:
    config = ConfiguracionAI(_env_file=None, models_dir=tmp_path / "models_vacios")
    redis_simulado = _RedisSimulado()

    def fabrica_prohibida(_: Path) -> MotorWhisper:
        raise AssertionError("No debe cargar Whisper cuando el idioma es kichwa")

    lector = LectorAudioTemporalRedis(redis_simulado)
    app.dependency_overrides[obtener_lector_audio] = lambda: lector
    app.dependency_overrides[obtener_transcriptor] = lambda: TranscriptorFasterWhisper(
        config=config,
        fabrica_modelo=fabrica_prohibida,
    )

    cliente = TestClient(app)
    respuesta = cliente.post(
        "/transcribir",
        json={"audio_ref": REF_TURNO, "idioma": "kichwa", "contexto": "turno"},
    )

    assert respuesta.status_code == 501
    error = RespuestaError.model_validate(respuesta.json())
    assert error.error.codigo == "asr_kichwa_bloqueado_sprint1"
    assert redis_simulado.lecturas == []


def test_transcribir_responde_503_cuando_falta_modelo_local_o_cae_redis(tmp_path: Path) -> None:
    config_sin_modelo = ConfiguracionAI(_env_file=None, models_dir=tmp_path / "sin_modelos")
    redis_ok = _RedisSimulado()
    redis_ok.guardar(REF_TURNO, _generar_wav_memoria())

    def fabrica_prohibida(_: Path) -> MotorWhisper:
        raise AssertionError("Nunca debe intentar descargar o inicializar si falta en /models")

    app.dependency_overrides[obtener_lector_audio] = lambda: LectorAudioTemporalRedis(redis_ok)
    app.dependency_overrides[obtener_transcriptor] = lambda: TranscriptorFasterWhisper(
        config=config_sin_modelo,
        fabrica_modelo=fabrica_prohibida,
    )

    cliente = TestClient(app)
    resp_sin_modelo = cliente.post("/transcribir", json={"audio_ref": REF_TURNO})
    assert resp_sin_modelo.status_code == 503
    error_sin_modelo = RespuestaError.model_validate(resp_sin_modelo.json())
    assert error_sin_modelo.error.codigo == "modelo_no_disponible"

    lector_caido = LectorAudioTemporalRedis(_RedisSimulado(caido=True))
    app.dependency_overrides[obtener_lector_audio] = lambda: lector_caido
    resp_sin_redis = cliente.post("/transcribir", json={"audio_ref": REF_TURNO})
    assert resp_sin_redis.status_code == 503
    error_sin_redis = RespuestaError.model_validate(resp_sin_redis.json())
    assert error_sin_redis.error.codigo == "servicio_no_disponible"


def test_logs_no_filtran_transcripciones_audio_ni_credenciales(
    tmp_path: Path,
    caplog: pytest.LogCaptureFixture,
) -> None:
    caplog.set_level(logging.DEBUG)
    config = _preparar_modelo_local(tmp_path)

    redis_simulado = _RedisSimulado()
    redis_simulado.guardar(REF_TURNO, _generar_wav_memoria())
    redis_simulado.guardar(REF_DICTADO, b"CORRUPTO_VOZ_CONFIDENCIAL_PACIENTE")

    texto_sensible = "Señora María Quishpe CI 1712345678 tome paracetamol 500 mg"
    lector = LectorAudioTemporalRedis(redis_simulado)
    app.dependency_overrides[obtener_lector_audio] = lambda: lector
    app.dependency_overrides[obtener_transcriptor] = lambda: TranscriptorFasterWhisper(
        config=config,
        fabrica_modelo=lambda _: _MotorWhisperSimulado([texto_sensible]),
    )

    cliente = TestClient(app)
    assert cliente.post("/transcribir", json={"audio_ref": REF_TURNO}).status_code == 200
    resp_dictado_corrupto = cliente.post(
        "/transcribir",
        json={"audio_ref": REF_DICTADO, "contexto": "dictado"},
    )
    assert resp_dictado_corrupto.status_code == 422

    for secreto in (
        "María Quishpe",
        "1712345678",
        "paracetamol 500 mg",
        "CORRUPTO_VOZ_CONFIDENCIAL_PACIENTE",
    ):
        assert secreto not in caplog.text


def test_lifespan_instancia_lector_redis_una_vez_en_app_state_y_cierra_al_apagar(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    config = _preparar_modelo_local(tmp_path)
    redis_simulado = _RedisSimulado()
    redis_simulado.guardar(REF_TURNO, _generar_wav_memoria())
    redis_simulado.guardar(REF_DICTADO, _generar_wav_memoria())

    lectores_creados: list[LectorAudioTemporalRedis] = []

    def crear_lector_espia() -> LectorAudioTemporalRedis:
        instancia = LectorAudioTemporalRedis(redis_simulado)
        lectores_creados.append(instancia)
        return instancia

    monkeypatch.setattr("app.main.crear_lector_audio_temporal", crear_lector_espia)
    monkeypatch.setattr(
        "app.main.crear_transcriptor_whisper",
        lambda: TranscriptorFasterWhisper(
            config=config,
            fabrica_modelo=lambda _: _MotorWhisperSimulado(["Dictado clínico"]),
        ),
    )

    with TestClient(app) as cliente:
        assert len(lectores_creados) == 1
        assert app.state.lector_audio is lectores_creados[0]
        assert redis_simulado.cerrado is False

        resp_ok_turno = cliente.post("/transcribir", json={"audio_ref": REF_TURNO})
        assert resp_ok_turno.status_code == 200
        resp_ok_dictado = cliente.post(
            "/transcribir",
            json={"audio_ref": REF_DICTADO, "contexto": "dictado"},
        )
        assert resp_ok_dictado.status_code == 200
        assert len(lectores_creados) == 1

    assert redis_simulado.cerrado is True
    assert app.state.lector_audio is None


def test_resolver_nombre_modelo_whisper_normaliza_variantes() -> None:
    assert resolver_nombre_modelo_whisper("small") == "faster-whisper-small"
    assert resolver_nombre_modelo_whisper("Systran/faster-whisper-small") == "faster-whisper-small"
    assert resolver_nombre_modelo_whisper("faster-whisper-base") == "faster-whisper-base"
    assert resolver_nombre_modelo_whisper("org/whisper-clinico") == "org/whisper-clinico"


def test_decode_audio_real_procesa_wav_en_bytesio_y_rechaza_bytes_corruptos() -> None:
    muestras = decode_audio(io.BytesIO(_generar_wav_memoria()))
    assert muestras.ndim == 1
    assert muestras.shape[0] == 1600
    assert str(muestras.dtype) == "float32"

    with pytest.raises((av.FFmpegError, ValueError, EOFError)):
        decode_audio(io.BytesIO(b"CORRUPTO_NO_ES_AUDIO"))


def test_transcribir_responde_503_ante_fallo_interno_inesperado_del_motor(tmp_path: Path) -> None:
    config = _preparar_modelo_local(tmp_path)
    redis_simulado = _RedisSimulado()
    redis_simulado.guardar(REF_TURNO, _generar_wav_memoria())

    class _MotorConFalloRuntime:
        def transcribe(
            self,
            audio: io.BytesIO,
            *,
            language: str,
            beam_size: int,
            condition_on_previous_text: bool,
        ) -> tuple[list[_SegmentoSimulado], _InfoTranscripcionSimulada]:
            _ = (audio, language, beam_size, condition_on_previous_text)
            msg = "Fallo interno inesperado de CTranslate2"
            raise RuntimeError(msg)

    lector = LectorAudioTemporalRedis(redis_simulado)
    app.dependency_overrides[obtener_lector_audio] = lambda: lector
    app.dependency_overrides[obtener_transcriptor] = lambda: TranscriptorFasterWhisper(
        config=config,
        fabrica_modelo=lambda _: _MotorConFalloRuntime(),
    )

    cliente = TestClient(app)
    respuesta = cliente.post("/transcribir", json={"audio_ref": REF_TURNO})

    assert respuesta.status_code == 503
    error = RespuestaError.model_validate(respuesta.json())
    assert error.error.codigo == "modelo_no_disponible"
