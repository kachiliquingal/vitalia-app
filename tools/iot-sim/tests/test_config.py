import pytest

from iot_sim.config import cargar_configuracion


def test_valores_por_defecto(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("CORE_API_URL", raising=False)
    monkeypatch.delenv("INTERVALO_SEG", raising=False)
    monkeypatch.delenv("ESCENARIO", raising=False)

    configuracion = cargar_configuracion()

    assert configuracion.core_api_url == "http://localhost:8000"
    assert configuracion.intervalo_seg == 2.0
    assert configuracion.escenario == "normal"


def test_lee_variables_de_entorno(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CORE_API_URL", "http://core-api:8000")
    monkeypatch.setenv("INTERVALO_SEG", "0.5")
    monkeypatch.setenv("ESCENARIO", "fiebre")

    configuracion = cargar_configuracion()

    assert configuracion.core_api_url == "http://core-api:8000"
    assert configuracion.intervalo_seg == 0.5
    assert configuracion.escenario == "fiebre"
