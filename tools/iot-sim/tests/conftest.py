from pathlib import Path

import pytest


@pytest.fixture(autouse=True)
def sin_archivo_env(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """Las pruebas no leen el .env real de quien las ejecuta."""
    monkeypatch.setattr("iot_sim.config.RUTA_ENV", tmp_path / "no-existe.env")
