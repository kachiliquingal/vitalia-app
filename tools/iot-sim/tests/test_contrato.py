"""Prueba de contrato: el simulador emite exactamente el formato de packages/contracts.

Si alguien cambia el esquema LecturaSignosVitales del openapi.yaml o el JSON del
simulador sin cambiar el otro, esta prueba falla en el CI.
"""

import json
import re
from pathlib import Path
from typing import Any

import pytest
import yaml
from jsonschema import Draft202012Validator

from iot_sim.equipos import TipoEquipo
from iot_sim.escenarios import Escenario
from iot_sim.generador import GeneradorLecturas

CONTRATO = Path(__file__).resolve().parents[3] / "packages" / "contracts" / "openapi.yaml"
UTC_ISO_8601 = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")


@pytest.fixture(scope="module")
def esquemas() -> dict[str, Any]:
    contrato = yaml.safe_load(CONTRATO.read_text(encoding="utf-8"))
    return contrato["components"]["schemas"]


@pytest.fixture(scope="module")
def validador(esquemas: dict[str, Any]) -> Draft202012Validator:
    raiz = {
        "$ref": "#/components/schemas/LecturaSignosVitales",
        "components": {"schemas": esquemas},
    }
    Draft202012Validator.check_schema(raiz)
    return Draft202012Validator(raiz)


def errores(validador: Draft202012Validator, lectura: dict[str, Any]) -> list[str]:
    return [error.message for error in validador.iter_errors(lectura)]


@pytest.mark.parametrize("escenario", list(Escenario))
def test_las_lecturas_de_cada_escenario_cumplen_el_contrato(
    validador: Draft202012Validator, escenario: Escenario
) -> None:
    generador = GeneradorLecturas(escenario, semilla=11)

    for _ in range(100):
        lectura = json.loads(generador.siguiente().a_json())
        assert errores(validador, lectura) == []
        assert UTC_ISO_8601.match(lectura["medida_en"])


def test_los_ejemplos_del_contrato_son_validos(
    validador: Draft202012Validator, esquemas: dict[str, Any]
) -> None:
    for ejemplo in esquemas["LecturaSignosVitales"]["examples"]:
        assert errores(validador, ejemplo) == []


def test_los_valores_del_simulador_coinciden_con_los_enums_del_contrato(
    esquemas: dict[str, Any],
) -> None:
    propiedades = esquemas["LecturaSignosVitales"]["properties"]

    assert propiedades["escenario"]["enum"] == [e.value for e in Escenario]
    assert esquemas["EstadoEquipo"]["properties"]["tipo"]["enum"] == [t.value for t in TipoEquipo]
    assert "simulado" in esquemas["OrigenLectura"]["enum"]


def test_el_contrato_rechaza_campos_desconocidos_y_valores_imposibles(
    validador: Draft202012Validator,
) -> None:
    base = {"medida_en": "2026-12-23T19:30:00Z", "origen": "simulado", "spo2_pct": 96}

    assert errores(validador, base) == []
    assert errores(validador, {**base, "alertas": ["fiebre"]})  # las alertas no viajan aquí
    assert errores(validador, {**base, "spo2_pct": 101})
    assert errores(validador, {**base, "temperatura_c": 384.0})
    assert errores(validador, {**base, "origen": "bluetooth"})
    assert errores(validador, {"origen": "simulado", "spo2_pct": 96})  # falta medida_en


RUTA_SIGNOS = "/consultas/{consulta_id}/signos"


@pytest.fixture(scope="module")
def contrato() -> dict[str, Any]:
    return yaml.safe_load(CONTRATO.read_text(encoding="utf-8"))


def test_el_post_de_signos_recibe_la_lectura_del_simulador_con_token(
    contrato: dict[str, Any],
) -> None:
    post = contrato["paths"][RUTA_SIGNOS]["post"]
    cuerpo = post["requestBody"]["content"]["application/json"]["schema"]

    assert cuerpo == {"$ref": "#/components/schemas/LecturaSignosVitales"}
    assert contrato["security"] == [{"bearerAuth": []}]
    assert "security" not in post  # hereda el Bearer JWT global
    assert {"201", "401", "404", "409", "422"} <= set(post["responses"])


def test_los_ejemplos_de_la_lectura_registrada_son_validos(esquemas: dict[str, Any]) -> None:
    raiz = {
        "$ref": "#/components/schemas/LecturaSignosRegistrada",
        "components": {"schemas": esquemas},
    }
    validador_respuesta = Draft202012Validator(raiz)

    for ejemplo in esquemas["LecturaSignosRegistrada"]["examples"]:
        assert errores(validador_respuesta, ejemplo) == []
