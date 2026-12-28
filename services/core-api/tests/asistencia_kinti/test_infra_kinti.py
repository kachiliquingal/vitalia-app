"""Pruebas de AlmacenAudioTemporalRedis y ClienteIAHTTP (timeouts, reintentos y errores)."""

from uuid import uuid4

import httpx
import pytest

from app.compartido.errores import ErrorAplicacion
from app.compartido.ids import ConsultaId
from app.contextos.asistencia_kinti.dominio.audio_temporal import (
    ContextoAudio,
    FormatoAudio,
    ReferenciaAudioTemporal,
)
from app.contextos.asistencia_kinti.infraestructura.almacen_redis import (
    AlmacenAudioTemporalRedis,
)
from app.contextos.asistencia_kinti.infraestructura.cliente_ia_http import ClienteIAHTTP


class _RedisFalso:
    def __init__(self) -> None:
        self.datos: dict[str, bytes] = {}
        self.ttls: dict[str, int | None] = {}

    def set(self, clave: str, valor: bytes, ex: int | None = None) -> bool:
        self.datos[clave] = valor
        self.ttls[clave] = ex
        return True

    def delete(self, *claves: str) -> int:
        eliminadas = 0
        for clave in claves:
            if clave in self.datos:
                del self.datos[clave]
                eliminadas += 1
        return eliminadas

    def scan_iter(self, match: str = "*") -> list[str]:
        prefijo = match.removesuffix("*")
        return [k for k in self.datos if k.startswith(prefijo)]


def test_almacen_redis_guarda_con_ttl_y_purga_por_consulta() -> None:
    redis_falso = _RedisFalso()
    almacen = AlmacenAudioTemporalRedis(redis_falso, ttl_default_seg=120)  # type: ignore[arg-type]
    consulta_id = ConsultaId(uuid4())

    ref1 = ReferenciaAudioTemporal.crear(contexto=ContextoAudio.TURNO, origen_id=consulta_id)
    ref2 = ReferenciaAudioTemporal.crear(contexto=ContextoAudio.TURNO, origen_id=consulta_id)

    clave1 = almacen.guardar(ref1, b"RIFF-audio-1")
    clave2 = almacen.guardar(ref2, b"RIFF-audio-2")

    assert clave1.startswith(f"audio:turno:{consulta_id}:")
    assert redis_falso.ttls[clave1] == 120
    assert almacen.eliminar(clave1) is True
    assert clave1 not in redis_falso.datos

    purgados = almacen.eliminar_por_consulta(consulta_id)
    assert purgados == 1
    assert clave2 not in redis_falso.datos
    assert redis_falso.datos == {}


def test_cliente_ia_reintenta_503_y_devuelve_transcripcion() -> None:
    intentos = 0

    def _handler(request: httpx.Request) -> httpx.Response:
        nonlocal intentos
        intentos += 1
        if intentos == 1:
            return httpx.Response(503, json={"error": {"codigo": "modelo", "mensaje": "ocupado"}})
        return httpx.Response(
            200,
            json={
                "texto": "Paracetamol 500 mg cada 8 horas",
                "idioma": "espanol",
                "duracion_ms": 410,
                "modelo": "faster-whisper-small",
            },
        )

    cliente_http = httpx.Client(transport=httpx.MockTransport(_handler))
    cliente = ClienteIAHTTP(
        base_url="http://ai:8001",
        max_reintentos=2,
        espera_reintento_seg=0.0,
        cliente=cliente_http,
    )

    resultado = cliente.transcribir(
        audio_ref=f"audio:dictado:{uuid4()}:{uuid4()}",
        contexto=ContextoAudio.DICTADO,
        formato=FormatoAudio.WAV,
    )
    assert intentos == 2
    assert resultado.texto == "Paracetamol 500 mg cada 8 horas"


def test_cliente_ia_timeout_devuelve_504_controlado() -> None:
    def _handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ReadTimeout("timeout simulado")

    cliente_http = httpx.Client(transport=httpx.MockTransport(_handler))
    cliente = ClienteIAHTTP(
        base_url="http://ai:8001",
        max_reintentos=1,
        espera_reintento_seg=0.0,
        cliente=cliente_http,
    )

    with pytest.raises(ErrorAplicacion) as exc_info:
        cliente.traducir(
            texto="Buenos días",
            idioma_origen="espanol",
            idioma_destino="kichwa",
        )
    assert exc_info.value.status_code == 504
    assert exc_info.value.codigo == "ia_timeout"


def test_cliente_ia_propaga_501_sin_reintentar() -> None:
    intentos = 0

    def _handler(request: httpx.Request) -> httpx.Response:
        nonlocal intentos
        intentos += 1
        return httpx.Response(
            501,
            json={
                "error": {
                    "codigo": "asr_kichwa_bloqueado_sprint1",
                    "mensaje": "ASR Kichwa pendiente de PF-56.",
                }
            },
        )

    cliente_http = httpx.Client(transport=httpx.MockTransport(_handler))
    cliente = ClienteIAHTTP(
        base_url="http://ai:8001",
        max_reintentos=2,
        espera_reintento_seg=0.0,
        cliente=cliente_http,
    )

    with pytest.raises(ErrorAplicacion) as exc_info:
        cliente.transcribir(
            audio_ref=f"audio:turno:{uuid4()}:{uuid4()}",
            contexto=ContextoAudio.TURNO,
            formato=FormatoAudio.WAV,
            idioma="kichwa",
        )
    assert intentos == 1
    assert exc_info.value.status_code == 501
    assert exc_info.value.codigo == "asr_kichwa_bloqueado_sprint1"
