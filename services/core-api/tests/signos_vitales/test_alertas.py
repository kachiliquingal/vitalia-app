from datetime import UTC, datetime

import pytest

from app.contextos.signos_vitales.dominio.alertas import Severidad, TipoAlerta, evaluar_alertas
from app.contextos.signos_vitales.dominio.lectura import Lectura, Origen, PresionArterial

AHORA = datetime(2026, 12, 27, 15, 0, tzinfo=UTC)


def lectura(**valores: object) -> Lectura:
    return Lectura(medida_en=AHORA, origen=Origen.SENSOR, **valores)  # type: ignore[arg-type]


def test_lectura_normal_no_genera_alertas() -> None:
    normal = lectura(
        temperatura_c=36.8,
        spo2_pct=97,
        presion=PresionArterial(118, 76),
        frecuencia_cardiaca_lpm=72,
    )

    assert evaluar_alertas(normal) == ()


@pytest.mark.parametrize(
    ("temperatura", "severidad"),
    [
        (38.0, None),
        (38.1, Severidad.MODERADA),
        (38.4, Severidad.MODERADA),  # el caso de Rosa en el Figma y el seed
        (39.0, Severidad.MODERADA),
        (39.1, Severidad.GRAVE),
        (41.0, Severidad.GRAVE),
    ],
)
def test_fiebre_segun_news2(temperatura: float, severidad: Severidad | None) -> None:
    alertas = evaluar_alertas(lectura(temperatura_c=temperatura))

    if severidad is None:
        assert alertas == ()
    else:
        assert [(a.tipo, a.severidad) for a in alertas] == [(TipoAlerta.FIEBRE, severidad)]


@pytest.mark.parametrize(
    ("spo2", "severidad"),
    [
        (96, None),
        (94, None),
        (93, Severidad.MODERADA),
        (92, Severidad.MODERADA),
        (91, Severidad.GRAVE),
        (88, Severidad.GRAVE),
    ],
)
def test_spo2_baja_segun_news2(spo2: int, severidad: Severidad | None) -> None:
    alertas = evaluar_alertas(lectura(spo2_pct=spo2))

    if severidad is None:
        assert alertas == ()
    else:
        assert [(a.tipo, a.severidad) for a in alertas] == [(TipoAlerta.SPO2_BAJA, severidad)]


@pytest.mark.parametrize(
    ("sistolica", "diastolica", "severidad"),
    [
        (139, 89, None),
        (140, 80, Severidad.MODERADA),
        (130, 90, Severidad.MODERADA),
        (179, 109, Severidad.MODERADA),
        (180, 100, Severidad.GRAVE),
        (160, 110, Severidad.GRAVE),
    ],
)
def test_presion_alta_segun_esh_2023(
    sistolica: int, diastolica: int, severidad: Severidad | None
) -> None:
    alertas = evaluar_alertas(lectura(presion=PresionArterial(sistolica, diastolica)))

    if severidad is None:
        assert alertas == ()
    else:
        assert [(a.tipo, a.severidad) for a in alertas] == [(TipoAlerta.PRESION_ALTA, severidad)]


def test_varias_alertas_salen_en_orden_fijo() -> None:
    grave = lectura(temperatura_c=39.5, spo2_pct=89, presion=PresionArterial(185, 115))

    assert [a.tipo for a in evaluar_alertas(grave)] == [
        TipoAlerta.FIEBRE,
        TipoAlerta.SPO2_BAJA,
        TipoAlerta.PRESION_ALTA,
    ]


def test_los_valores_ausentes_no_generan_alertas() -> None:
    desconectado = lectura(temperatura_c=36.5, presion=PresionArterial(116, 82))

    assert evaluar_alertas(desconectado) == ()


def test_el_mensaje_muestra_el_valor_medido() -> None:
    (alerta,) = evaluar_alertas(lectura(temperatura_c=38.4))

    assert alerta.mensaje == "Fiebre: 38.4 °C"


def test_los_codigos_coinciden_con_el_seed_y_la_base_de_datos() -> None:
    assert TipoAlerta.FIEBRE == "fiebre"  # ARRAY['fiebre'] en seed.sql
    assert {s.value for s in Severidad} <= {"leve", "moderada", "grave"}


@pytest.mark.parametrize(
    ("temperatura", "severidad", "mensaje"),
    [
        (39.06, Severidad.GRAVE, "Fiebre: 39.1 °C"),  # se guarda 39.1 → grave
        (38.06, Severidad.MODERADA, "Fiebre: 38.1 °C"),  # se guarda 38.1 → alerta
    ],
)
def test_la_alerta_usa_el_valor_redondeado_que_guarda_postgres(
    temperatura: float, severidad: Severidad, mensaje: str
) -> None:
    (alerta,) = evaluar_alertas(lectura(temperatura_c=temperatura))

    assert alerta.severidad is severidad
    assert alerta.mensaje == mensaje


def test_38_04_se_guarda_como_38_0_y_no_es_fiebre() -> None:
    assert evaluar_alertas(lectura(temperatura_c=38.04)) == ()
