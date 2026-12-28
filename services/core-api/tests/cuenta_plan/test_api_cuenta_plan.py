"""Pruebas de endpoints de Auth (/auth/*) y perfil profesional (/medicos/me)."""

from collections.abc import Iterator
from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid4

import jwt
import pytest
from fastapi.testclient import TestClient

from app.compartido.config import Configuracion, obtener_configuracion
from app.compartido.ids import MedicoId
from app.contextos.cuenta_plan.api.rutas import (
    obtener_servicio_auth,
    obtener_servicio_perfil,
)
from app.contextos.cuenta_plan.aplicacion.servicios import (
    ServicioAuth,
    ServicioPerfilMedico,
)
from app.contextos.cuenta_plan.dominio.medico import Medico
from app.contextos.cuenta_plan.dominio.puertos import SesionAuth
from app.main import app

SECRETO_TEST = "secreto-super-seguro-solo-para-tests-vitalia-32b"


class _RepoMedicosMemoria:
    def __init__(self) -> None:
        self._items: dict[UUID, Medico] = {}

    def obtener_por_id(self, medico_id: MedicoId) -> Medico | None:
        return self._items.get(medico_id)

    def existe_cedula(self, cedula: str, excluir_medico_id: MedicoId | None = None) -> bool:
        return any(
            m.cedula == cedula and m.id != excluir_medico_id for m in self._items.values()
        )

    def existe_registro_msp(
        self,
        registro_msp: str,
        excluir_medico_id: MedicoId | None = None,
    ) -> bool:
        return any(
            m.registro_msp == registro_msp and m.id != excluir_medico_id
            for m in self._items.values()
        )

    def guardar(self, medico: Medico) -> Medico:
        self._items[medico.id] = medico
        return medico


class _ProveedorAuthFalso:
    def __init__(self) -> None:
        self.recuperaciones: list[str] = []

    def registrar(self, email: str, password: str) -> SesionAuth:
        return SesionAuth(
            medico_id=MedicoId(uuid4()),
            email=email,
            access_token="token-registro",
            refresh_token="refresh-registro",
            expires_in=3600,
        )

    def iniciar_sesion(self, email: str, password: str) -> SesionAuth:
        return SesionAuth(
            medico_id=MedicoId(uuid4()),
            email=email,
            access_token="token-login",
            refresh_token="refresh-login",
            expires_in=3600,
        )

    def recuperar_contrasena(self, email: str) -> None:
        self.recuperaciones.append(email)


def _jwt_valido(medico_id: UUID) -> str:
    payload = {
        "sub": str(medico_id),
        "email": "maria.quishpe@vitalia.ec",
        "aud": "authenticated",
        "exp": datetime.now(UTC) + timedelta(minutes=30),
    }
    return jwt.encode(payload, SECRETO_TEST, algorithm="HS256")


@pytest.fixture
def entorno_api(
    monkeypatch: pytest.MonkeyPatch,
) -> Iterator[tuple[TestClient, _RepoMedicosMemoria, _ProveedorAuthFalso]]:
    obtener_configuracion.cache_clear()
    monkeypatch.setattr(
        "app.compartido.auth.obtener_configuracion",
        lambda: Configuracion(supabase_jwt_secret=SECRETO_TEST),
    )
    repo = _RepoMedicosMemoria()
    auth_falso = _ProveedorAuthFalso()

    app.dependency_overrides[obtener_servicio_perfil] = lambda: ServicioPerfilMedico(repo)
    app.dependency_overrides[obtener_servicio_auth] = lambda: ServicioAuth(auth_falso)
    try:
        yield TestClient(app), repo, auth_falso
    finally:
        app.dependency_overrides.clear()


def test_rutas_publicas_de_auth_funcionan_sin_jwt(
    entorno_api: tuple[TestClient, _RepoMedicosMemoria, _ProveedorAuthFalso],
) -> None:
    client, _, auth_falso = entorno_api

    reg = client.post(
        "/auth/registro",
        json={"email": "maria.quishpe@vitalia.ec", "password": "VitaliaLocal2026!"},
    )
    assert reg.status_code == 201
    assert reg.json()["access_token"] == "token-registro"

    login = client.post(
        "/auth/login",
        json={"email": "maria.quishpe@vitalia.ec", "password": "VitaliaLocal2026!"},
    )
    assert login.status_code == 200
    assert login.json()["access_token"] == "token-login"

    rec = client.post("/auth/recuperar", json={"email": "MARIA.QUISHPE@vitalia.ec"})
    assert rec.status_code == 200
    assert auth_falso.recuperaciones == ["maria.quishpe@vitalia.ec"]


def test_perfil_medico_requiere_jwt_y_permite_crear_consultar_y_actualizar(
    entorno_api: tuple[TestClient, _RepoMedicosMemoria, _ProveedorAuthFalso],
) -> None:
    client, _, _ = entorno_api
    assert client.get("/medicos/me").status_code == 401

    medico_id = uuid4()
    headers = {"Authorization": f"Bearer {_jwt_valido(medico_id)}"}

    assert client.get("/medicos/me", headers=headers).status_code == 404

    payload = {
        "nombres": "Dra. María Elena Quishpe",
        "cedula": "1710034065",
        "registro_msp": "MSP-2026-001",
        "especialidad": "Medicina Familiar",
        "centro_salud": "Centro de Salud Cayambe",
        "pausa_silencio_seg": 5,
        "onboarding_completo": True,
    }
    creado = client.put("/medicos/me", headers=headers, json=payload)
    assert creado.status_code == 200
    assert creado.json()["pausa_silencio_seg"] == 5
    assert creado.json()["plan"] == "esencial"

    consultado = client.get("/medicos/me", headers=headers)
    assert consultado.status_code == 200
    assert consultado.json()["cedula"] == "1710034065"


def test_perfil_medico_rechaza_pausa_invalida_y_duplicados(
    entorno_api: tuple[TestClient, _RepoMedicosMemoria, _ProveedorAuthFalso],
) -> None:
    client, _, _ = entorno_api
    headers_a = {"Authorization": f"Bearer {_jwt_valido(uuid4())}"}
    headers_b = {"Authorization": f"Bearer {_jwt_valido(uuid4())}"}

    base = {
        "nombres": "Dra. María Elena Quishpe",
        "cedula": "1710034065",
        "registro_msp": "MSP-2026-001",
        "especialidad": "Medicina Familiar",
        "centro_salud": "Centro de Salud Cayambe",
        "pausa_silencio_seg": 3,
        "onboarding_completo": False,
    }
    assert client.put("/medicos/me", headers=headers_a, json=base).status_code == 200

    pausa_mala = client.put("/medicos/me", headers=headers_a, json={**base, "pausa_silencio_seg": 4})
    assert pausa_mala.status_code == 422
    assert pausa_mala.json()["error"]["codigo"] == "pausa_silencio_invalida"

    duplicado = client.put("/medicos/me", headers=headers_b, json=base)
    assert duplicado.status_code == 409
    assert duplicado.json()["error"]["codigo"] == "conflicto"
