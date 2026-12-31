"""Pruebas de PF-96: normalización psycopg, GET /frases, POST /voz, LOPDP y 409/404."""

from collections.abc import Iterator
from datetime import UTC, datetime, timedelta
from typing import Any
from uuid import UUID, uuid4

import httpx
import jwt
import pytest
from fastapi.testclient import TestClient

from app.compartido.bd import normalizar_database_url
from app.compartido.config import Configuracion, obtener_configuracion
from app.compartido.errores import NoEncontradoError
from app.compartido.ids import ConsultaId, MedicoId
from app.contextos.asistencia_kinti.api.rutas import obtener_servicio_kinti
from app.contextos.asistencia_kinti.api.rutas_puente import obtener_cliente_puente_ia
from app.contextos.asistencia_kinti.aplicacion.servicios import ServicioAsistenciaKinti
from app.contextos.asistencia_kinti.dominio.puertos import (
    ResultadoTraduccion,
    ResultadoTranscripcion,
)
from app.contextos.asistencia_kinti.infraestructura.cliente_ia_http import ClienteIAHTTP
from app.main import app

SECRETO_TEST = "secreto-super-seguro-solo-para-tests-vitalia-32b"


def _jwt_valido(medico_id: UUID) -> str:
    payload = {
        "sub": str(medico_id),
        "email": "maria.quishpe@vitalia.ec",
        "aud": "authenticated",
        "exp": datetime.now(UTC) + timedelta(minutes=30),
    }
    return jwt.encode(payload, SECRETO_TEST, algorithm="HS256")


def test_normalizar_database_url_convierte_a_psycopg_v3() -> None:
    assert (
        normalizar_database_url("postgresql://postgres:postgres@localhost:54322/postgres")
        == "postgresql+psycopg://postgres:postgres@localhost:54322/postgres"
    )
    assert (
        normalizar_database_url("postgres://user:pass@host:5432/db")
        == "postgresql+psycopg://user:pass@host:5432/db"
    )
    assert (
        normalizar_database_url("postgresql+psycopg://user:pass@host:5432/db")
        == "postgresql+psycopg://user:pass@host:5432/db"
    )


def test_cliente_ia_http_frases_voz_y_traducir_con_lopdp() -> None:
    capturas: list[tuple[str, str, Any]] = []

    def handler(request: httpx.Request) -> httpx.Response:
        if request.method == "GET" and request.url.path == "/frases":
            capturas.append(("GET", str(request.url), None))
            return httpx.Response(
                200,
                json={
                    "total": 1,
                    "frases": [
                        {
                            "id": "saludo_01",
                            "categoria": "saludo",
                            "texto_espanol": "Buenos días",
                            "texto_kichwa": "Alli puncha",
                        }
                    ],
                },
            )
        if request.method == "POST" and request.url.path == "/voz":
            capturas.append(("POST", "/voz", request.read().decode()))
            return httpx.Response(
                200,
                json={
                    "audio_base64": "UklGRg==",
                    "formato_audio": "wav",
                    "frecuencia_hz": 16000,
                    "duracion_ms": 420,
                    "idioma": "kichwa",
                    "texto_normalizado": "Alli puncha",
                    "modelo": "facebook/mms-tts-quw",
                },
            )
        if request.method == "POST" and request.url.path == "/traducir":
            capturas.append(("POST", "/traducir", request.read().decode()))
            return httpx.Response(
                200,
                json={
                    "texto_traducido": "Alli puncha",
                    "idioma_origen": "espanol",
                    "idioma_destino": "kichwa",
                    "origen_traduccion": "catalogo_plan_b",
                    "frase_id": "saludo_01",
                    "texto_anonimizado": True,
                },
            )
        return httpx.Response(404)

    cliente_http = httpx.Client(transport=httpx.MockTransport(handler))
    cliente = ClienteIAHTTP(base_url="http://ai.test", cliente=cliente_http, max_reintentos=0)

    frases = cliente.listar_frases(categoria="saludo")
    assert frases["total"] == 1
    assert "categoria=saludo" in capturas[0][1]

    voz = cliente.sintetizar_voz(texto="Alli puncha", idioma="kichwa")
    assert voz["audio_base64"] == "UklGRg=="

    res = cliente.traducir(
        texto="Buenos días Rosa",
        idioma_origen="espanol",
        idioma_destino="kichwa",
        identificadores_paciente={"nombres": "Rosa", "cedula": "1709123457", "telefono": None},
    )
    assert res.texto_traducido == "Alli puncha"
    assert '"identificadores_paciente"' in capturas[2][2]


class _ClientePuenteFalso:
    def listar_frases(self, *, categoria: str | None = None) -> dict[str, Any]:
        return {
            "total": 1,
            "frases": [
                {
                    "id": "saludo_01",
                    "categoria": categoria or "saludo",
                    "texto_espanol": "Buenos días",
                    "texto_kichwa": "Alli puncha",
                }
            ],
        }

    def sintetizar_voz(self, *, texto: str, idioma: str = "kichwa") -> dict[str, Any]:
        return {
            "audio_base64": "UklGRg==",
            "formato_audio": "wav",
            "frecuencia_hz": 16000,
            "duracion_ms": 350,
            "idioma": idioma,
            "texto_normalizado": texto,
            "modelo": "facebook/mms-tts-quw",
        }


@pytest.fixture
def client_puente(monkeypatch: pytest.MonkeyPatch) -> Iterator[TestClient]:
    obtener_configuracion.cache_clear()
    monkeypatch.setattr(
        "app.compartido.auth.obtener_configuracion",
        lambda: Configuracion(supabase_jwt_secret=SECRETO_TEST),
    )
    app.dependency_overrides[obtener_cliente_puente_ia] = lambda: _ClientePuenteFalso()
    try:
        yield TestClient(app)
    finally:
        app.dependency_overrides.clear()


def test_endpoints_frases_y_voz_requieren_jwt_y_devuelven_contrato_exacto(
    client_puente: TestClient,
) -> None:
    assert client_puente.get("/frases").status_code == 401
    assert client_puente.post("/voz", json={"texto": "Alli puncha"}).status_code == 401

    headers = {"Authorization": f"Bearer {_jwt_valido(uuid4())}"}
    r_frases = client_puente.get("/frases", params={"categoria": "saludo"}, headers=headers)
    assert r_frases.status_code == 200
    assert r_frases.json()["total"] == 1
    assert r_frases.json()["frases"][0]["id"] == "saludo_01"

    r_voz = client_puente.post(
        "/voz",
        json={"texto": "Alli puncha", "idioma": "kichwa"},
        headers=headers,
    )
    assert r_voz.status_code == 200
    assert r_voz.json()["audio_base64"] == "UklGRg=="
    assert r_voz.json()["formato_audio"] == "wav"


def test_listar_turnos_rechaza_consulta_ajena_con_404(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    obtener_configuracion.cache_clear()
    monkeypatch.setattr(
        "app.compartido.auth.obtener_configuracion",
        lambda: Configuracion(supabase_jwt_secret=SECRETO_TEST),
    )

    class _ValidadorEstricto:
        def verificar_consulta_activa(self, medico_id: MedicoId, consulta_id: ConsultaId) -> str:
            raise NoEncontradoError("Consulta no encontrada.")

        def verificar_pertenencia(self, medico_id: MedicoId, consulta_id: ConsultaId) -> None:
            raise NoEncontradoError("Consulta no encontrada.")

    class _Dummy:
        def guardar(self, *args: Any, **kwargs: Any) -> str:
            return ""

        def eliminar(self, *args: Any, **kwargs: Any) -> bool:
            return False

        def eliminar_por_consulta(self, *args: Any, **kwargs: Any) -> int:
            return 0

        def transcribir(self, *args: Any, **kwargs: Any) -> ResultadoTranscripcion:
            return ResultadoTranscripcion(texto="", idioma="espanol")

        def traducir(self, *args: Any, **kwargs: Any) -> ResultadoTraduccion:
            return ResultadoTraduccion(texto_traducido="", origen="catalogo_plan_b")

        def listar_por_consulta(self, *args: Any, **kwargs: Any) -> list[Any]:
            return []

        def obtener_siguiente_orden(self, *args: Any, **kwargs: Any) -> int:
            return 1

    dummy = _Dummy()
    app.dependency_overrides[obtener_servicio_kinti] = lambda: ServicioAsistenciaKinti(
        almacen_audio=dummy,
        transcriptor=dummy,
        traductor=dummy,
        repo_turnos=dummy,
        validador_consulta=_ValidadorEstricto(),
    )
    try:
        client = TestClient(app)
        headers = {"Authorization": f"Bearer {_jwt_valido(uuid4())}"}
        resp = client.get(f"/consultas/{uuid4()}/turnos", headers=headers)
        assert resp.status_code == 404
        assert resp.json()["error"]["codigo"] == "no_encontrado"
    finally:
        app.dependency_overrides.clear()
