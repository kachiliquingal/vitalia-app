from pathlib import Path

import pytest

from app.config import ConfiguracionAI


def test_configuracion_valores_por_defecto_clon_limpio(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    for variable in (
        "GEMINI_API_KEY",
        "GEMINI_MODEL",
        "REDIS_URL",
        "MODELS_DIR",
        "WHISPER_MODEL",
        "MMS_TTS_MODEL",
    ):
        monkeypatch.delenv(variable, raising=False)

    config = ConfiguracionAI(_env_file=None)

    assert config.gemini_api_key.get_secret_value() == ""
    assert config.gemini_model == "gemini-3.5-flash-lite"
    assert config.redis_url == "redis://localhost:6379/0"
    assert config.models_dir == Path("/models")
    assert config.whisper_model == "small"
    assert config.mms_tts_model == "facebook/mms-tts-quw"


def test_configuracion_oculta_clave_gemini_en_texto(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("GEMINI_API_KEY", "clave-prueba-no-real")

    config = ConfiguracionAI(_env_file=None)

    assert "clave-prueba-no-real" not in repr(config)
    assert config.gemini_api_key.get_secret_value() == "clave-prueba-no-real"


def test_configuracion_resuelve_rutas_dentro_del_volumen(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("MODELS_DIR", str(tmp_path))
    monkeypatch.setenv("WHISPER_MODEL", "small")
    monkeypatch.setenv("MMS_TTS_MODEL", "facebook/mms-tts-quw")

    config = ConfiguracionAI(_env_file=None)

    assert config.hf_cache_dir == tmp_path / "hf-cache"
    assert config.whisper_model_dir == tmp_path / "whisper" / "small"
    assert config.mms_tts_model_dir == tmp_path / "mms-tts" / "facebook--mms-tts-quw"
