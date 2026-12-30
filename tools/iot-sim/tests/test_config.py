import os
from pathlib import Path

import pytest

from iot_sim.config import cargar_archivo_env, cargar_configuracion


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


def test_lee_las_credenciales_del_simulador(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CORE_API_EMAIL", "maria.quishpe@vitalia.ec")
    monkeypatch.setenv("CORE_API_PASSWORD", "clave")
    monkeypatch.setenv("ESPERA_REINTENTO_SEG", "1.5")

    configuracion = cargar_configuracion()

    assert configuracion.email == "maria.quishpe@vitalia.ec"
    assert configuracion.password == "clave"
    assert configuracion.espera_reintento_seg == 1.5


def test_credenciales_vacias_cuentan_como_no_definidas(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CORE_API_EMAIL", "  ")
    monkeypatch.delenv("CORE_API_PASSWORD", raising=False)

    configuracion = cargar_configuracion()

    assert configuracion.email is None
    assert configuracion.password is None


def test_el_archivo_env_no_reemplaza_variables_ya_definidas(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    archivo = tmp_path / ".env"
    archivo.write_text(
        "# comentario\nESCENARIO=fiebre\nCORE_API_EMAIL='demo@vitalia.ec'\nLINEA_INVALIDA\n",
        encoding="utf-8",
    )
    monkeypatch.setenv("ESCENARIO", "normal")
    monkeypatch.delenv("CORE_API_EMAIL", raising=False)

    cargar_archivo_env(archivo)

    assert os.environ["ESCENARIO"] == "normal"
    assert os.environ["CORE_API_EMAIL"] == "demo@vitalia.ec"
    monkeypatch.delenv("CORE_API_EMAIL")
