import json

import pytest

from iot_sim.__main__ import main
from iot_sim.cliente_core_api import ClienteCoreApi
from iot_sim.config import Configuracion
from tests.servidor_falso import EMAIL, PASSWORD, CoreApiFalso, crear_cliente_http


@pytest.fixture
def servidor(monkeypatch: pytest.MonkeyPatch) -> CoreApiFalso:
    for variable in ("ESCENARIO", "INTERVALO_SEG", "ENVIAR"):
        monkeypatch.delenv(variable, raising=False)
    monkeypatch.setenv("CORE_API_EMAIL", EMAIL)
    monkeypatch.setenv("CORE_API_PASSWORD", PASSWORD)
    monkeypatch.setenv("ESPERA_REINTENTO_SEG", "0")
    falso = CoreApiFalso()

    def crear_cliente(configuracion: Configuracion) -> ClienteCoreApi:
        assert configuracion.email and configuracion.password
        return ClienteCoreApi(
            configuracion.core_api_url,
            configuracion.email,
            configuracion.password,
            cliente=crear_cliente_http(falso),
        )

    monkeypatch.setattr("iot_sim.__main__.crear_cliente", crear_cliente)
    return falso


def test_envia_cada_lectura_e_informa_sus_alertas(
    servidor: CoreApiFalso, capsys: pytest.CaptureFixture[str]
) -> None:
    codigo = main(["--escenario", "fiebre", "--cantidad", "3", "--intervalo", "0", "--enviar"])

    salida = capsys.readouterr()
    assert codigo == 0
    assert len(servidor.lecturas) == 3
    assert len(salida.out.splitlines()) == 3  # el JSON sigue saliendo por la salida estándar
    assert json.loads(salida.out.splitlines()[0])["temperatura_c"] == 38.4
    assert salida.err.count("fiebre (moderada)") == 3
    assert "emitidas: 3 · enviadas: 3" in salida.err


def test_la_variable_enviar_activa_el_envio(
    servidor: CoreApiFalso, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("ENVIAR", "true")

    main(["--cantidad", "1", "--intervalo", "0"])

    assert len(servidor.lecturas) == 1


def test_sin_consulta_activa_espera_y_sigue_cuando_aparece(
    servidor: CoreApiFalso, capsys: pytest.CaptureFixture[str]
) -> None:
    servidor.busquedas_sin_consulta = 1
    main(["--cantidad", "2", "--intervalo", "0", "--enviar"])

    salida = capsys.readouterr()
    assert "Sin consulta activa" in salida.err
    assert "emitidas: 2 · enviadas: 1" in salida.err


def test_core_api_caido_no_detiene_el_simulador(
    servidor: CoreApiFalso, capsys: pytest.CaptureFixture[str]
) -> None:
    servidor.caido = True

    codigo = main(["--cantidad", "2", "--intervalo", "0", "--enviar"])

    salida = capsys.readouterr()
    assert codigo == 0
    assert "No se pudo conectar con core-api" in salida.err
    assert "emitidas: 2 · enviadas: 0" in salida.err


def test_credenciales_incorrectas_terminan_con_codigo_2(
    servidor: CoreApiFalso, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("CORE_API_PASSWORD", "incorrecta")

    codigo = main(["--cantidad", "5", "--intervalo", "0", "--enviar"])

    assert codigo == 2
    assert "Revisa CORE_API_EMAIL y CORE_API_PASSWORD" in capsys.readouterr().err
    assert servidor.lecturas == []


def test_enviar_sin_credenciales_explica_que_falta(
    servidor: CoreApiFalso, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.delenv("CORE_API_PASSWORD")

    with pytest.raises(SystemExit) as salida:
        main(["--enviar"])

    assert salida.value.code == 2
    assert "CORE_API_EMAIL y CORE_API_PASSWORD" in capsys.readouterr().err
