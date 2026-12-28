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


# --- Decimales iguales a Postgres: numeric(4,1) y numeric(5,2) ---


@pytest.mark.parametrize(
    ("entrada", "guardado"),
    [
        (38.06, 38.1),
        (38.04, 38.0),
        (39.05, 39.1),  # mitad hacia arriba, como Postgres
        (39.06, 39.1),
        (37, 37.0),  # un entero también es válido
    ],
)
def test_la_temperatura_se_redondea_a_un_decimal_como_en_postgres(
    entrada: float, guardado: float
) -> None:
    assert lectura(temperatura_c=entrada).temperatura_c == guardado


@pytest.mark.parametrize(("entrada", "guardado"), [(62.456, 62.46), (62.455, 62.46), (70, 70.0)])
def test_el_peso_se_redondea_a_dos_decimales_como_en_postgres(
    entrada: float, guardado: float
) -> None:
    assert lectura(peso_kg=entrada).peso_kg == guardado


@pytest.mark.parametrize("peso", [0.001, 0.004, 499.995, 499.999])
def test_rechaza_pesos_que_al_redondearse_romperian_el_check(peso: float) -> None:
    with pytest.raises(LecturaInvalidaError) as error:
        lectura(peso_kg=peso)

    assert error.value.campo == "peso_kg"


def test_acepta_el_peso_minimo_que_postgres_puede_guardar() -> None:
    assert lectura(peso_kg=0.005).peso_kg == 0.01


def test_valida_el_rango_despues_de_redondear() -> None:
    # Se valida el valor que Postgres guardaría: 29.95 → 30.0 entra; 45.05 → 45.1 no
    assert lectura(temperatura_c=29.95).temperatura_c == 30.0
    with pytest.raises(LecturaInvalidaError):
        lectura(temperatura_c=45.05)


# --- Tipos en tiempo de ejecución ---


@pytest.mark.parametrize(
    ("campo", "valor"),
    [
        ("spo2_pct", True),
        ("spo2_pct", False),
        ("spo2_pct", 96.5),
        ("spo2_pct", "96"),
        ("frecuencia_cardiaca_lpm", True),
        ("frecuencia_cardiaca_lpm", 72.0),
        ("temperatura_c", True),
        ("temperatura_c", "38.4"),
        ("temperatura_c", float("nan")),
        ("temperatura_c", float("inf")),
        ("peso_kg", True),
        ("peso_kg", "62"),
    ],
)
def test_rechaza_tipos_incorrectos(campo: str, valor: object) -> None:
    with pytest.raises(LecturaInvalidaError) as error:
        lectura(**{campo: valor})

    assert error.value.campo == campo


@pytest.mark.parametrize(
    ("sistolica", "diastolica", "campo"),
    [
        (True, 80, "sistolica_mmhg"),
        (120.5, 80, "sistolica_mmhg"),
        (120, False, "diastolica_mmhg"),
        (120, "80", "diastolica_mmhg"),
    ],
)
def test_la_presion_solo_acepta_enteros(sistolica: object, diastolica: object, campo: str) -> None:
    with pytest.raises(LecturaInvalidaError) as error:
        PresionArterial(sistolica, diastolica)  # type: ignore[arg-type]

    assert error.value.campo == campo


def test_rechaza_una_presion_que_no_es_presion_arterial() -> None:
    with pytest.raises(LecturaInvalidaError) as error:
        lectura(presion=(120, 80))

    assert error.value.campo == "presion"
