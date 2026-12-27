from datetime import UTC, datetime

import pytest

from app.compartido.errores import ReglaNegocioError
from app.contextos.signos_vitales.dominio.errores import LecturaInvalidaError
from app.contextos.signos_vitales.dominio.lectura import Lectura, Origen, PresionArterial

AHORA = datetime(2026, 12, 27, 15, 0, tzinfo=UTC)


def lectura(**valores: object) -> Lectura:
    return Lectura(medida_en=AHORA, origen=Origen.SIMULADO, **valores)  # type: ignore[arg-type]


def test_lectura_completa_valida() -> None:
    nueva = lectura(
        temperatura_c=38.4,
        spo2_pct=96,
        presion=PresionArterial(118, 76),
        frecuencia_cardiaca_lpm=92,
        peso_kg=62.5,
    )

    assert nueva.temperatura_c == 38.4
    assert str(nueva.presion) == "118/76 mmHg"
    assert not nueva.esta_vacia


def test_lectura_parcial_valida_cuando_un_equipo_esta_desconectado() -> None:
    nueva = lectura(temperatura_c=36.8, presion=PresionArterial(116, 71))

    assert nueva.spo2_pct is None
    assert nueva.frecuencia_cardiaca_lpm is None


def test_los_origenes_coinciden_con_la_base_de_datos() -> None:
    assert [origen.value for origen in Origen] == ["simulado", "sensor", "manual"]


def test_rechaza_una_lectura_sin_ningun_signo() -> None:
    with pytest.raises(LecturaInvalidaError, match="al menos un signo vital"):
        lectura()


def test_rechaza_fecha_sin_zona_horaria() -> None:
    with pytest.raises(LecturaInvalidaError) as error:
        Lectura(medida_en=datetime(2026, 12, 27, 15, 0), origen=Origen.MANUAL, spo2_pct=97)

    assert error.value.campo == "medida_en"


@pytest.mark.parametrize(
    ("campo", "valor"),
    [
        ("temperatura_c", 29.9),
        ("temperatura_c", 45.1),
        ("temperatura_c", 384.0),  # error típico de digitación: 38,4 sin coma
        ("spo2_pct", 101),
        ("spo2_pct", -1),
        ("frecuencia_cardiaca_lpm", 19),
        ("frecuencia_cardiaca_lpm", 251),
        ("peso_kg", 0),
        ("peso_kg", 500),
    ],
)
def test_rechaza_valores_imposibles_del_ingreso_manual(campo: str, valor: float) -> None:
    with pytest.raises(LecturaInvalidaError) as error:
        lectura(**{campo: valor})

    assert error.value.campo == campo
    assert error.value.codigo == "lectura_invalida"
    assert error.value.status_code == 422


@pytest.mark.parametrize(
    ("campo", "valor"),
    [
        ("temperatura_c", 30.0),
        ("temperatura_c", 45.0),
        ("spo2_pct", 0),
        ("spo2_pct", 100),
        ("frecuencia_cardiaca_lpm", 20),
        ("frecuencia_cardiaca_lpm", 250),
    ],
)
def test_acepta_los_limites_exactos(campo: str, valor: float) -> None:
    assert getattr(lectura(**{campo: valor}), campo) == valor


@pytest.mark.parametrize(
    ("sistolica", "diastolica", "campo"),
    [
        (39, 20, "sistolica_mmhg"),
        (301, 90, "sistolica_mmhg"),
        (120, 19, "diastolica_mmhg"),
        (250, 201, "diastolica_mmhg"),
        (80, 80, "sistolica_mmhg"),
        (70, 90, "sistolica_mmhg"),
    ],
)
def test_rechaza_presion_imposible_o_invertida(sistolica: int, diastolica: int, campo: str) -> None:
    with pytest.raises(LecturaInvalidaError) as error:
        PresionArterial(sistolica, diastolica)

    assert error.value.campo == campo


def test_el_error_es_una_regla_de_negocio_con_detalle_del_campo() -> None:
    with pytest.raises(ReglaNegocioError) as error:
        lectura(spo2_pct=120)

    assert error.value.detalle == {"campo": "spo2_pct"}
