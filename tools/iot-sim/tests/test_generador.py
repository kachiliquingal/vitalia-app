import json
from datetime import UTC, datetime

import pytest

from iot_sim.equipos import TipoEquipo
from iot_sim.escenarios import PERFILES, Escenario
from iot_sim.generador import GeneradorLecturas, Lectura

MOMENTO = datetime(2026, 12, 23, 19, 30, tzinfo=UTC)
CANTIDAD = 200  # lecturas por prueba, para cubrir bien los rangos


def generar(escenario: Escenario, cantidad: int = CANTIDAD) -> list[Lectura]:
    generador = GeneradorLecturas(escenario, semilla=7, reloj=lambda: MOMENTO)
    return [generador.siguiente() for _ in range(cantidad)]


def dentro(valor: float | None, rango: tuple[float, float]) -> bool:
    return valor is not None and rango[0] <= valor <= rango[1]


@pytest.mark.parametrize("escenario", list(Escenario))
def test_cada_escenario_respeta_sus_rangos(escenario: Escenario) -> None:
    perfil = PERFILES[escenario]

    for lectura in generar(escenario):
        assert dentro(lectura.temperatura_c, perfil.temperatura_c)
        assert dentro(lectura.sistolica_mmhg, perfil.sistolica_mmhg)
        assert dentro(lectura.diastolica_mmhg, perfil.diastolica_mmhg)
        if perfil.oximetro_conectado:
            assert dentro(lectura.spo2_pct, perfil.spo2_pct)
            assert dentro(lectura.frecuencia_cardiaca_lpm, perfil.frecuencia_cardiaca_lpm)


@pytest.mark.parametrize("escenario", list(Escenario))
def test_las_lecturas_cumplen_las_restricciones_de_supabase(escenario: Escenario) -> None:
    """Los mismos CHECK de la tabla signos_vitales (migración de PF-25)."""
    for lectura in generar(escenario):
        assert 30.0 <= lectura.temperatura_c <= 45.0
        assert 40 <= lectura.sistolica_mmhg <= 300
        assert 20 <= lectura.diastolica_mmhg <= 200
        assert lectura.sistolica_mmhg > lectura.diastolica_mmhg
        if lectura.spo2_pct is not None:
            assert 0 <= lectura.spo2_pct <= 100
            assert 20 <= lectura.frecuencia_cardiaca_lpm <= 250


def test_normal_no_tiene_valores_de_alerta() -> None:
    for lectura in generar(Escenario.NORMAL):
        assert lectura.temperatura_c < 38.0
        assert lectura.spo2_pct >= 95


def test_fiebre_marca_38_4_como_en_el_figma() -> None:
    assert {lectura.temperatura_c for lectura in generar(Escenario.FIEBRE)} == {38.4}


def test_spo2_baja_queda_por_debajo_de_92() -> None:
    assert all(lectura.spo2_pct < 92 for lectura in generar(Escenario.SPO2_BAJA))


def test_desconectado_deja_sin_spo2_ni_pulso_y_el_oximetro_desconectado() -> None:
    for lectura in generar(Escenario.DESCONECTADO):
        assert lectura.spo2_pct is None
        assert lectura.frecuencia_cardiaca_lpm is None
        assert lectura.temperatura_c is not None
        oximetro = next(e for e in lectura.equipos if e["tipo"] == "oximetro")
        assert oximetro["conectado"] is False


def test_solo_gastan_bateria_los_equipos_conectados() -> None:
    generador = GeneradorLecturas(Escenario.DESCONECTADO, semilla=1)
    for _ in range(100):
        generador.siguiente()

    assert generador.equipos[TipoEquipo.TERMOMETRO].bateria_pct == 95.0
    assert generador.equipos[TipoEquipo.OXIMETRO].bateria_pct == 100.0


def test_la_misma_semilla_produce_las_mismas_lecturas() -> None:
    assert generar(Escenario.NORMAL, 10) == generar(Escenario.NORMAL, 10)


def test_el_json_tiene_los_campos_del_contrato_en_orden() -> None:
    lectura = generar(Escenario.FIEBRE, 1)[0]

    datos = json.loads(lectura.a_json())

    assert list(datos) == [
        "medida_en",
        "temperatura_c",
        "spo2_pct",
        "sistolica_mmhg",
        "diastolica_mmhg",
        "frecuencia_cardiaca_lpm",
        "origen",
        "escenario",
        "equipos",
    ]
    assert datos["medida_en"] == "2026-12-23T19:30:00Z"
    assert datos["origen"] == "simulado"
    assert datos["escenario"] == "fiebre"
    assert [e["tipo"] for e in datos["equipos"]] == ["termometro", "oximetro", "tensiometro"]


def test_un_equipo_desconectado_va_en_null_en_el_json() -> None:
    datos = json.loads(generar(Escenario.DESCONECTADO, 1)[0].a_json())

    assert datos["spo2_pct"] is None
    assert datos["frecuencia_cardiaca_lpm"] is None
