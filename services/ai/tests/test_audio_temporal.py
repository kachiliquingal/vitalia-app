import logging
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from redis import exceptions as redis_exc

from app.audio_temporal import (
    LectorAudioTemporalRedis,
    crear_cliente_redis_bytes,
    crear_lector_audio_temporal,
)
from app.config import ConfiguracionAI
from app.contratos import PeticionTranscribir, RespuestaError
from app.errores import (
    ErrorAlmacenAudioNoDisponible,
    ErrorAudioTemporalInvalido,
    ErrorAudioTemporalNoEncontrado,
    ErrorReferenciaAudioInvalida,
    registrar_manejadores_errores,
)

REF_TURNO = "audio:turno:7c9e6679-7425-40de-944b-e07fc1f90ae7:3fa85f64-5717-4562-b3fc-2c963f66afa6"
REF_DICTADO = (
    "audio:dictado:9b1deb4d-3b7d-4bad-9bdd-2b0d7b3dcb6d:1b9d6bcd-bbfd-4b2d-9b5d-ab8dfbbd4bed"
)
WAV_SIMULADO = b"RIFF$\x00\x00\x00WAVEfmt \x10\x00\x00\x00voz_paciente_confidencial_lopdp"


class RedisAudioSimulado:
    def __init__(self, *, caido: bool = False, detalle_fallo: str = "") -> None:
        self._almacen: dict[str, bytes] = {}
        self._claves_tipo_invalido: set[str] = set()
        self._caido = caido
        self._detalle_fallo = detalle_fallo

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
        if self._caido:
            raise redis_exc.ConnectionError(self._detalle_fallo or "Redis no disponible")
        if name in self._claves_tipo_invalido:
            msg = "WRONGTYPE Operation against a key holding the wrong kind of value"
            raise redis_exc.ResponseError(msg)
        return self._almacen.get(name)


def test_lee_audio_temporal_en_memoria_sin_escribir_en_disco(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.chdir(tmp_path)
    redis_simulado = RedisAudioSimulado()
    redis_simulado.guardar(REF_TURNO, WAV_SIMULADO)
    redis_simulado.guardar(REF_DICTADO, WAV_SIMULADO)
    lector = LectorAudioTemporalRedis(redis_simulado)

    assert lector.leer(REF_TURNO) == WAV_SIMULADO
    assert lector.leer(REF_DICTADO) == WAV_SIMULADO
    assert list(tmp_path.iterdir()) == []


def test_lanza_404_cuando_clave_no_existe_o_expiro_ttl() -> None:
    redis_simulado = RedisAudioSimulado()
    lector = LectorAudioTemporalRedis(redis_simulado)

    with pytest.raises(ErrorAudioTemporalNoEncontrado) as exc_inexistente:
        lector.leer(REF_TURNO)

    assert exc_inexistente.value.status_code == 404
    assert exc_inexistente.value.codigo == "audio_temporal_no_encontrado"

    redis_simulado.guardar(REF_TURNO, WAV_SIMULADO)
    assert lector.leer(REF_TURNO) == WAV_SIMULADO

    redis_simulado.expirar(REF_TURNO)
    with pytest.raises(ErrorAudioTemporalNoEncontrado):
        lector.leer(REF_TURNO)


def test_lanza_422_cuando_audio_temporal_esta_vacio_o_tiene_tipo_invalido() -> None:
    redis_simulado = RedisAudioSimulado()
    redis_simulado.guardar(REF_TURNO, b"")
    lector = LectorAudioTemporalRedis(redis_simulado)

    with pytest.raises(ErrorAudioTemporalInvalido) as exc:
        lector.leer(REF_TURNO)

    assert exc.value.status_code == 422
    assert exc.value.codigo == "audio_temporal_invalido"

    redis_simulado.guardar_tipo_invalido(REF_DICTADO)
    with pytest.raises(ErrorAudioTemporalInvalido) as exc_tipo:
        lector.leer(REF_DICTADO)

    assert exc_tipo.value.status_code == 422
    assert exc_tipo.value.codigo == "audio_temporal_invalido"


def test_rechaza_referencias_mal_formadas() -> None:
    lector = LectorAudioTemporalRedis(RedisAudioSimulado())

    for ref_invalida in (
        "audio:paciente:maria-quishpe:1712345678",
        "grabacion.wav",
        f"{REF_TURNO}\n",
        "",
    ):
        with pytest.raises(ErrorReferenciaAudioInvalida) as exc:
            lector.leer(ref_invalida)
        assert exc.value.status_code == 422
        assert exc.value.codigo == "validacion_invalida"


def test_logs_no_contienen_audio_datos_clinicos_ni_credenciales(
    caplog: pytest.LogCaptureFixture,
) -> None:
    caplog.set_level(logging.DEBUG)

    redis_ok = RedisAudioSimulado()
    redis_ok.guardar(REF_TURNO, WAV_SIMULADO)
    lector_ok = LectorAudioTemporalRedis(redis_ok)
    lector_ok.leer(REF_TURNO)

    with pytest.raises(ErrorReferenciaAudioInvalida):
        lector_ok.leer("audio:paciente:maria-quishpe:1712345678")

    lector_caido = LectorAudioTemporalRedis(
        RedisAudioSimulado(
            caido=True,
            detalle_fallo="redis://:clave_secreta_redis@localhost:6379/0",
        )
    )
    with pytest.raises(ErrorAlmacenAudioNoDisponible) as exc_redis:
        lector_caido.leer(REF_TURNO)

    assert exc_redis.value.status_code == 503
    assert exc_redis.value.codigo == "servicio_no_disponible"

    for dato_prohibido in (
        "voz_paciente_confidencial_lopdp",
        "maria-quishpe",
        "1712345678",
        "clave_secreta_redis",
    ):
        assert dato_prohibido not in caplog.text


def test_fabrica_redis_configura_lectura_binaria_sin_decodificar_texto() -> None:
    config = ConfiguracionAI(_env_file=None, redis_url="redis://localhost:6379/2")
    cliente = crear_cliente_redis_bytes(config)
    lector = crear_lector_audio_temporal(config)

    opciones = cliente.connection_pool.connection_kwargs
    assert opciones.get("decode_responses", False) is False
    assert opciones["db"] == 2
    assert isinstance(lector, LectorAudioTemporalRedis)


def test_manejadores_http_responden_con_sobre_de_error_del_contrato() -> None:
    redis_simulado = RedisAudioSimulado()
    redis_simulado.guardar(REF_DICTADO, b"")
    lector = LectorAudioTemporalRedis(redis_simulado)

    app_prueba = FastAPI()
    registrar_manejadores_errores(app_prueba)

    @app_prueba.post("/prueba-lectura")
    def leer_fragmento(peticion: PeticionTranscribir) -> dict[str, int]:
        contenido = lector.leer(peticion.audio_ref)
        return {"bytes": len(contenido)}

    cliente = TestClient(app_prueba)

    resp_404 = cliente.post("/prueba-lectura", json={"audio_ref": REF_TURNO})
    assert resp_404.status_code == 404
    error_404 = RespuestaError.model_validate(resp_404.json())
    assert error_404.error.codigo == "audio_temporal_no_encontrado"

    resp_vacio = cliente.post(
        "/prueba-lectura",
        json={"audio_ref": REF_DICTADO, "contexto": "dictado"},
    )
    assert resp_vacio.status_code == 422
    error_vacio = RespuestaError.model_validate(resp_vacio.json())
    assert error_vacio.error.codigo == "audio_temporal_invalido"

    resp_invalido = cliente.post(
        "/prueba-lectura",
        json={"audio_ref": "audio:paciente:maria-quishpe:1712345678"},
    )
    assert resp_invalido.status_code == 422
    error_invalido = RespuestaError.model_validate(resp_invalido.json())
    assert error_invalido.error.codigo == "validacion_invalida"
    assert "maria-quishpe" not in resp_invalido.text
    assert "1712345678" not in resp_invalido.text
