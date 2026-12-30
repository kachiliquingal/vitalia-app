"""Pruebas de endpoints POST/GET /consultas/{id}/signos y POST .../signos/validar."""

from collections.abc import Iterator
from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid4

import jwt
import pytest
from fastapi.testclient import TestClient

from app.compartido.config import Configuracion, obtener_configuracion
from app.compartido.errores import ErrorAplicacion, NoEncontradoError
from app.compartido.ids import ConsultaId, MedicoId
from app.contextos.signos_vitales.api.rutas import obtener_servicio_signos
from app.contextos.signos_vitales.aplicacion.servicios import ServicioSignosVitales
from app.contextos.signos_vitales.dominio.registro import RegistroSignosVitales
from app.main import app

SECRETO_TEST = "secreto-super-seguro-solo-para-tests-vitalia-32b"


class _RepoSignosMemoria:
    def __init__(self) -> None:
        self.items: list[RegistroSignosVitales] = []

    def guardar(self, registro: RegistroSignosVitales) -> RegistroSignosVitales:
        self.items.append(registro)
        return registro

    def listar_por_consulta(
        self,
        medico_id: MedicoId,
        consulta_id: ConsultaId,
        *,
        solo_pendientes: bool = False,
    ) -> list[RegistroSignosVitales]:
        filtrados = [
            r
            for r in self.items
            if r.medico_id == medico_id
            and r.consulta_id == consulta_id
            and (not solo_pendientes or not r.esta_validado)
        ]
        return sorted(filtrados, key=lambda r: r.lectura.medida_en)

    def actualizar_validaciones(
        self,
        registros: list[RegistroSignosVitales],
    ) -> None:
        pass


class _ValidadorConsultaMemoria:
    def __init__(self) -> None:
        self.consultas: dict[UUID, tuple[UUID, str]] = {}

    def registrar(self, consulta_id: UUID, medico_id: UUID, estado: str = "en_curso") -> None:
        self.consultas[consulta_id] = (medico_id, estado)

    def verificar_pertenencia(self, medico_id: MedicoId, consulta_id: ConsultaId) -> None:
        entrada = self.consultas.get(consulta_id)
        if entrada is None or entrada[0] != medico_id:
            raise NoEncontradoError("Consulta no encontrada.")

    def verificar_consulta_activa(self, medico_id: MedicoId, consulta_id: ConsultaId) -> None:
        entrada = self.consultas.get(consulta_id)
        if entrada is None or entrada[0] != medico_id:
            raise NoEncontradoError("Consulta no encontrada.")
        if entrada[1] not in {"en_curso", "en_dialogo"}:
            raise ErrorAplicacion(
                mensaje="La consulta no está activa.",
                codigo="consulta_no_activa",
                status_code=409,
            )


def _jwt_valido(medico_id: UUID) -> str:
    payload = {
        "sub": str(medico_id),
        "email": "maria.quishpe@vitalia.ec",
        "aud": "authenticated",
        "exp": datetime.now(UTC) + timedelta(minutes=30),
    }
    return jwt.encode(payload, SECRETO_TEST, algorithm="HS256")


@pytest.fixture
def entorno_signos(
    monkeypatch: pytest.MonkeyPatch,
) -> Iterator[tuple[TestClient, _ValidadorConsultaMemoria]]:
    obtener_configuracion.cache_clear()
    monkeypatch.setattr(
        "app.compartido.auth.obtener_configuracion",
        lambda: Configuracion(supabase_jwt_secret=SECRETO_TEST),
    )
    repo = _RepoSignosMemoria()
    validador = _ValidadorConsultaMemoria()

    app.dependency_overrides[obtener_servicio_signos] = lambda: ServicioSignosVitales(
        repo_signos=repo,
        validador_consulta=validador,
    )
    try:
        yield TestClient(app), validador
    finally:
        app.dependency_overrides.clear()


def test_post_signos_calcula_alertas_acepta_campos_simulador_y_valida_en_lote(
    entorno_signos: tuple[TestClient, _ValidadorConsultaMemoria],
) -> None:
    client, validador = entorno_signos
    medico_id = uuid4()
    consulta_id = uuid4()
    validador.registrar(consulta_id, medico_id, estado="en_curso")
    headers = {"Authorization": f"Bearer {_jwt_valido(medico_id)}"}

    t1 = (datetime.now(UTC) - timedelta(minutes=2)).isoformat()
    t2 = (datetime.now(UTC) - timedelta(minutes=1)).isoformat()

    resp1 = client.post(
        f"/consultas/{consulta_id}/signos",
        headers=headers,
        json={
            "medida_en": t2,
            "origen": "simulado",
            "temperatura_c": 38.4,
            "spo2_pct": 91,
            "sistolica_mmhg": 122,
            "diastolica_mmhg": 78,
            "frecuencia_cardiaca_lpm": 96,
            "peso_kg": 62.5,
            "escenario": "fiebre",
            "equipos": [{"nombre": "Termómetro", "conectado": True, "bateria_pct": 95}],
        },
    )
    assert resp1.status_code == 201
    cuerpo1 = resp1.json()
    assert set(cuerpo1.keys()) == {
        "id",
        "consulta_id",
        "medida_en",
        "origen",
        "temperatura_c",
        "spo2_pct",
        "sistolica_mmhg",
        "diastolica_mmhg",
        "frecuencia_cardiaca_lpm",
        "peso_kg",
        "alertas",
        "validada_en",
    }
    assert cuerpo1["validada_en"] is None
    assert [a["codigo"] for a in cuerpo1["alertas"]] == ["fiebre", "spo2_baja"]
    assert cuerpo1["alertas"][0]["severidad"] == "moderada"
    assert cuerpo1["alertas"][1]["severidad"] == "grave"

    resp2 = client.post(
        f"/consultas/{consulta_id}/signos",
        headers=headers,
        json={"medida_en": t1, "origen": "manual", "temperatura_c": 36.8},
    )
    assert resp2.status_code == 201

    listado = client.get(f"/consultas/{consulta_id}/signos", headers=headers)
    assert listado.status_code == 200
    assert [r["temperatura_c"] for r in listado.json()] == [36.8, 38.4]

    val1 = client.post(f"/consultas/{consulta_id}/signos/validar", headers=headers)
    assert val1.status_code == 200
    assert val1.json()["validadas"] == 2
    assert all(r["validada_en"] is not None for r in val1.json()["lecturas"])

    pendientes = client.get(
        f"/consultas/{consulta_id}/signos",
        params={"solo_pendientes": "true"},
        headers=headers,
    )
    assert pendientes.status_code == 200
    assert pendientes.json() == []

    val2 = client.post(f"/consultas/{consulta_id}/signos/validar", headers=headers)
    assert val2.status_code == 200
    assert val2.json()["validadas"] == 0


def test_errores_422_lectura_invalida_409_no_activa_y_404_otro_medico(
    entorno_signos: tuple[TestClient, _ValidadorConsultaMemoria],
) -> None:
    client, validador = entorno_signos
    medico_a = uuid4()
    medico_b = uuid4()
    consulta_activa = uuid4()
    consulta_cerrada = uuid4()
    validador.registrar(consulta_activa, medico_a, estado="en_curso")
    validador.registrar(consulta_cerrada, medico_a, estado="guardada")

    headers_a = {"Authorization": f"Bearer {_jwt_valido(medico_a)}"}
    headers_b = {"Authorization": f"Bearer {_jwt_valido(medico_b)}"}
    ahora = datetime.now(UTC).isoformat()

    resp_presion = client.post(
        f"/consultas/{consulta_activa}/signos",
        headers=headers_a,
        json={
            "medida_en": ahora,
            "origen": "manual",
            "sistolica_mmhg": 80,
            "diastolica_mmhg": 90,
        },
    )
    assert resp_presion.status_code == 422
    assert resp_presion.json()["error"]["codigo"] == "lectura_invalida"
    assert resp_presion.json()["error"]["detalle"] == {"campo": "sistolica_mmhg"}

    resp_incompleta = client.post(
        f"/consultas/{consulta_activa}/signos",
        headers=headers_a,
        json={"medida_en": ahora, "origen": "manual", "sistolica_mmhg": 120},
    )
    assert resp_incompleta.status_code == 422
    assert resp_incompleta.json()["error"]["codigo"] == "lectura_invalida"

    resp_409 = client.post(
        f"/consultas/{consulta_cerrada}/signos",
        headers=headers_a,
        json={"medida_en": ahora, "origen": "manual", "temperatura_c": 37.0},
    )
    assert resp_409.status_code == 409
    assert resp_409.json()["error"]["codigo"] == "consulta_no_activa"

    resp_get_cerrada = client.get(f"/consultas/{consulta_cerrada}/signos", headers=headers_a)
    assert resp_get_cerrada.status_code == 200

    resp_404 = client.get(f"/consultas/{consulta_activa}/signos", headers=headers_b)
    assert resp_404.status_code == 404
    assert resp_404.json()["error"]["codigo"] == "no_encontrado"


def test_post_rechaza_lectura_con_fecha_futura_y_no_bloquea_la_validacion(
    entorno_signos: tuple[TestClient, _ValidadorConsultaMemoria],
) -> None:
    client, validador = entorno_signos
    medico_id = uuid4()
    consulta_id = uuid4()
    validador.registrar(consulta_id, medico_id, estado="en_curso")
    headers = {"Authorization": f"Bearer {_jwt_valido(medico_id)}"}

    futura = client.post(
        f"/consultas/{consulta_id}/signos",
        headers=headers,
        json={
            "medida_en": (datetime.now(UTC) + timedelta(days=1)).isoformat(),
            "origen": "manual",
            "spo2_pct": 95,
        },
    )
    assert futura.status_code == 422
    assert futura.json()["error"]["codigo"] == "lectura_invalida"
    assert futura.json()["error"]["detalle"] == {"campo": "medida_en"}

    valida = client.post(
        f"/consultas/{consulta_id}/signos",
        headers=headers,
        json={"medida_en": datetime.now(UTC).isoformat(), "origen": "manual", "spo2_pct": 95},
    )
    assert valida.status_code == 201

    validacion = client.post(f"/consultas/{consulta_id}/signos/validar", headers=headers)
    assert validacion.status_code == 200
    assert validacion.json()["validadas"] == 1


def test_lectura_adelantada_dentro_de_la_tolerancia_se_valida_de_inmediato(
    entorno_signos: tuple[TestClient, _ValidadorConsultaMemoria],
) -> None:
    """El reloj del equipo va 2 min adelantado: se acepta y el médico la valida al instante."""
    client, validador = entorno_signos
    medico_id = uuid4()
    consulta_id = uuid4()
    validador.registrar(consulta_id, medico_id, estado="en_curso")
    headers = {"Authorization": f"Bearer {_jwt_valido(medico_id)}"}

    adelantada = client.post(
        f"/consultas/{consulta_id}/signos",
        headers=headers,
        json={
            "medida_en": (datetime.now(UTC) + timedelta(minutes=2)).isoformat(),
            "origen": "simulado",
            "temperatura_c": 38.4,
        },
    )
    assert adelantada.status_code == 201

    validacion = client.post(f"/consultas/{consulta_id}/signos/validar", headers=headers)
    assert validacion.status_code == 200
    assert validacion.json()["validadas"] == 1
    assert validacion.json()["lecturas"][0]["validada_en"] is not None
