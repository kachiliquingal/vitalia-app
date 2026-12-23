import json

import pytest

from iot_sim.__main__ import main


@pytest.fixture(autouse=True)
def sin_variables(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("ESCENARIO", raising=False)
    monkeypatch.delenv("INTERVALO_SEG", raising=False)


def lineas_json(salida: str) -> list[dict[str, object]]:
    return [json.loads(linea) for linea in salida.splitlines()]


def test_emite_la_cantidad_pedida_de_lecturas_en_json(capsys: pytest.CaptureFixture[str]) -> None:
    codigo = main(["--cantidad", "3", "--intervalo", "0"])

    salida = capsys.readouterr()
    assert codigo == 0
    lecturas = lineas_json(salida.out)
    assert len(lecturas) == 3
    assert all(lectura["escenario"] == "normal" for lectura in lecturas)
    assert "lecturas emitidas: 3" in salida.err


def test_se_elige_el_escenario_desde_la_terminal(capsys: pytest.CaptureFixture[str]) -> None:
    main(["--escenario", "fiebre", "--cantidad", "2", "--intervalo", "0"])

    lecturas = lineas_json(capsys.readouterr().out)
    assert [lectura["temperatura_c"] for lectura in lecturas] == [38.4, 38.4]


def test_toma_el_escenario_de_la_variable_de_entorno(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("ESCENARIO", "desconectado")

    main(["--cantidad", "1", "--intervalo", "0"])

    assert lineas_json(capsys.readouterr().out)[0]["spo2_pct"] is None


def test_rechaza_un_escenario_que_no_existe(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as salida:
        main(["--escenario", "taquicardia"])

    assert salida.value.code == 2
    assert "invalid choice" in capsys.readouterr().err


def test_rechaza_un_escenario_invalido_en_la_variable_de_entorno(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("ESCENARIO", "taquicardia")

    with pytest.raises(SystemExit) as salida:
        main(["--cantidad", "1"])

    assert salida.value.code == 2
    assert "ESCENARIO='taquicardia' no existe" in capsys.readouterr().err


def test_rechaza_una_cantidad_negativa() -> None:
    with pytest.raises(SystemExit) as salida:
        main(["--cantidad", "-1"])

    assert salida.value.code == 2


def test_ctrl_c_detiene_el_simulador_sin_error(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    def interrumpir(_segundos: float) -> None:
        raise KeyboardInterrupt

    monkeypatch.setattr("iot_sim.__main__.time.sleep", interrumpir)

    codigo = main([])

    salida = capsys.readouterr()
    assert codigo == 0
    assert len(lineas_json(salida.out)) == 1
    assert "lecturas emitidas: 1" in salida.err
