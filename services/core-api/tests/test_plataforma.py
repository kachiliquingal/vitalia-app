"""Pruebas de middleware JWT, formato estándar de errores y bus de eventos."""

import base64
import json
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Any
from uuid import uuid4

import jwt
import pytest
from fastapi.testclient import TestClient

from app.compartido.config import Configuracion, obtener_configuracion
from app.compartido.eventos import BusEventos, EventoDominio
from app.main import app

SECRETO_PRUEBA = "secreto-super-seguro-solo-para-tests-vitalia-32b"


def _crear_token(
    sub: str,
    email: str = "maria.quishpe@vitalia.ec",
    aud: str | None = "authenticated",
    expirado: bool = False,
    incluir_exp: bool = True,
) -> str:
    payload: dict[str, Any] = {"sub": sub, "email": email}
    if aud is not None:
        payload["aud"] = aud
    if incluir_exp:
        delta = timedelta(minutes=-5) if expirado else timedelta(minutes=30)
        payload["exp"] = datetime.now(UTC) + delta
    return jwt.encode(payload, SECRETO_PRUEBA, algorithm="HS256")


@pytest.fixture(autouse=True)
def _configurar_jwt_prueba(monkeypatch: pytest.MonkeyPatch) -> None:
    obtener_configuracion.cache_clear()
    monkeypatch.setattr(
        "app.compartido.auth.obtener_configuracion",
        lambda: Configuracion(supabase_jwt_secret=SECRETO_PRUEBA),
    )


def test_ruta_protegida_sin_token_devuelve_401_estandar() -> None:
    client = TestClient(app)
    respuesta = client.get("/auth/yo")

    assert respuesta.status_code == 401
    cuerpo = respuesta.json()
    assert cuerpo["error"]["codigo"] == "no_autorizado"
    assert "mensaje" in cuerpo["error"]


def test_ruta_protegida_con_token_expirado_devuelve_401() -> None:
    client = TestClient(app)
    token = _crear_token(str(uuid4()), expirado=True)
    respuesta = client.get("/auth/yo", headers={"Authorization": f"Bearer {token}"})

    assert respuesta.status_code == 401
    assert respuesta.json()["error"]["codigo"] == "no_autorizado"


def test_ruta_protegida_con_token_sin_exp_devuelve_401() -> None:
    client = TestClient(app)
    token = _crear_token(str(uuid4()), incluir_exp=False)
    respuesta = client.get("/auth/yo", headers={"Authorization": f"Bearer {token}"})

    assert respuesta.status_code == 401
    assert respuesta.json()["error"]["codigo"] == "no_autorizado"


def test_ruta_protegida_con_audiencia_anon_devuelve_401() -> None:
    client = TestClient(app)
    token = _crear_token(str(uuid4()), aud="anon")
    respuesta = client.get("/auth/yo", headers={"Authorization": f"Bearer {token}"})

    assert respuesta.status_code == 401
    assert respuesta.json()["error"]["codigo"] == "no_autorizado"


def test_ruta_protegida_con_alg_none_devuelve_401() -> None:
    client = TestClient(app)
    encabezado = base64.urlsafe_b64encode(json.dumps({"alg": "none"}).encode()).rstrip(b"=")
    cuerpo = base64.urlsafe_b64encode(
        json.dumps({"sub": str(uuid4()), "aud": "authenticated"}).encode()
    ).rstrip(b"=")
    token = f"{encabezado.decode()}.{cuerpo.decode()}."
    respuesta = client.get("/auth/yo", headers={"Authorization": f"Bearer {token}"})

    assert respuesta.status_code == 401
    assert respuesta.json()["error"]["codigo"] == "no_autorizado"


def test_ruta_protegida_con_jwt_valido_devuelve_medico() -> None:
    client = TestClient(app)
    medico_id = str(uuid4())
    token = _crear_token(medico_id)
    respuesta = client.get("/auth/yo", headers={"Authorization": f"Bearer {token}"})

    assert respuesta.status_code == 200
    assert respuesta.json() == {
        "medico_id": medico_id,
        "email": "maria.quishpe@vitalia.ec",
    }


def test_bus_de_eventos_entrega_evento_a_suscriptores() -> None:
    @dataclass(frozen=True)
    class ConsultaPruebaEvento(EventoDominio):
        consulta_id: str

    bus = BusEventos()
    recibidos: list[str] = []
    bus.suscribir(ConsultaPruebaEvento, lambda e: recibidos.append(e.consulta_id))

    bus.publicar(ConsultaPruebaEvento(consulta_id="c-001"))

    assert recibidos == ["c-001"]
