import pytest

from iot_sim import demo
from iot_sim.cliente_core_api import ClienteCoreApi
from iot_sim.config import Configuracion
from tests.servidor_falso import AGENDADA, EMAIL, PASSWORD, CoreApiFalso, crear_cliente_http


@pytest.fixture
def servidor(monkeypatch: pytest.MonkeyPatch) -> CoreApiFalso:
    monkeypatch.setenv("CORE_API_EMAIL", EMAIL)
    monkeypatch.setenv("CORE_API_PASSWORD", PASSWORD)
    falso = CoreApiFalso(consulta_activa=None)

    def crear_cliente(configuracion: Configuracion) -> ClienteCoreApi:
        assert configuracion.email and configuracion.password
        return ClienteCoreApi(
            configuracion.core_api_url,
            configuracion.email,
            configuracion.password,
            cliente=crear_cliente_http(falso),
        )

    monkeypatch.setattr("iot_sim.demo.crear_cliente", crear_cliente)
    return falso


def _cita(consulta_id: str, estado: str) -> dict[str, object]:
    return {
        "consulta_id": consulta_id,
        "paciente_nombres": "Juan Carlos Quilumba",
        "estado": estado,
        "programada_para": "2026-12-30T16:00:00Z",
    }


def _lectura(temperatura: float, validada_en: str | None = None) -> dict[str, object]:
    alertas = [{"codigo": "fiebre", "severidad": "moderada", "mensaje": "Fiebre"}]
    return {
        "id": "l1",
        "medida_en": "2026-12-30T15:00:00Z",
        "origen": "simulado",
        "temperatura_c": temperatura,
        "spo2_pct": 96,
        "sistolica_mmhg": 118,
        "diastolica_mmhg": 76,
        "frecuencia_cardiaca_lpm": 92,
        "alertas": alertas if temperatura >= 38.1 else [],
        "validada_en": validada_en,
    }


def test_iniciar_inicia_la_primera_consulta_programada_de_la_agenda(
    servidor: CoreApiFalso, capsys: pytest.CaptureFixture[str]
) -> None:
    servidor.agenda = [_cita("ya-guardada", "guardada"), _cita(AGENDADA, "programada")]

    codigo = demo.main(["iniciar"])

    assert codigo == 0
    assert servidor.consulta_activa == AGENDADA
    assert f"POST /consultas/{AGENDADA}/iniciar" in servidor.rutas
    assert "Consulta iniciada" in capsys.readouterr().out


def test_iniciar_reutiliza_la_consulta_activa(
    servidor: CoreApiFalso, capsys: pytest.CaptureFixture[str]
) -> None:
    servidor.consulta_activa = "consulta-en-curso"
    servidor.agenda = [_cita(AGENDADA, "programada")]

    codigo = demo.main(["iniciar"])

    assert codigo == 0
    assert not any(ruta.endswith("/iniciar") for ruta in servidor.rutas)
    salida = capsys.readouterr().out
    assert "Ya hay una consulta activa: consulta-en-curso" in salida
    assert "Juan Carlos Quilumba" in salida


def test_iniciar_sin_consultas_programadas_explica_como_recrear_los_datos(
    servidor: CoreApiFalso, capsys: pytest.CaptureFixture[str]
) -> None:
    servidor.agenda = [_cita("ya-guardada", "guardada")]

    assert demo.main(["iniciar"]) == 1
    assert "npx supabase db reset" in capsys.readouterr().err


def test_signos_muestra_alertas_y_estado_de_cada_lectura(
    servidor: CoreApiFalso, capsys: pytest.CaptureFixture[str]
) -> None:
    servidor.consulta_activa = AGENDADA
    servidor.guardadas = [_lectura(38.4), _lectura(36.8, "2026-12-30T15:05:00Z")]

    assert demo.main(["signos"]) == 0

    salida = capsys.readouterr().out
    assert "T 38.4 °C" in salida
    assert "fiebre (moderada) · pendiente" in salida
    assert "sin alertas · validada" in salida
    assert "2 lecturas · 1 pendientes · 1 validadas" in salida


def test_validar_marca_las_lecturas_pendientes(
    servidor: CoreApiFalso, capsys: pytest.CaptureFixture[str]
) -> None:
    servidor.consulta_activa = AGENDADA
    servidor.guardadas = [_lectura(38.4), _lectura(38.4)]

    assert demo.main(["validar"]) == 0

    salida = capsys.readouterr().out
    assert "Lecturas validadas ahora: 2" in salida
    assert "2 lecturas · 0 pendientes · 2 validadas" in salida
    assert all(lectura["validada_en"] for lectura in servidor.guardadas)


@pytest.mark.parametrize("comando", ["signos", "validar"])
def test_sin_consulta_activa_indica_como_iniciarla(
    servidor: CoreApiFalso, capsys: pytest.CaptureFixture[str], comando: str
) -> None:
    assert demo.main([comando]) == 1
    assert "npm run demo -- iniciar" in capsys.readouterr().err


def test_credenciales_incorrectas_terminan_con_codigo_2(
    servidor: CoreApiFalso, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("CORE_API_PASSWORD", "otra-clave")

    assert demo.main(["signos"]) == 2
    assert "Revisa CORE_API_EMAIL y CORE_API_PASSWORD" in capsys.readouterr().err


def test_sin_credenciales_se_detiene_antes_de_conectar(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.delenv("CORE_API_EMAIL", raising=False)
    monkeypatch.delenv("CORE_API_PASSWORD", raising=False)

    with pytest.raises(SystemExit) as salida:
        demo.main(["signos"])

    assert salida.value.code == 2
    assert "CORE_API_EMAIL" in capsys.readouterr().err
