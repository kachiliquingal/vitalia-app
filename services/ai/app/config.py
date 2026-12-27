"""Configuración base del entorno de services/ai (IA-00)."""

from functools import lru_cache
from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class ConfiguracionAI(BaseSettings):
    """Variables de entorno del servicio de IA con valores seguros por defecto."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    gemini_api_key: SecretStr = SecretStr("")
    gemini_model: str = "gemini-3.5-flash-lite"
    redis_url: str = "redis://localhost:6379/0"
    models_dir: Path = Path("/models")
    whisper_model: str = "small"
    mms_tts_model: str = "facebook/mms-tts-quw"


@lru_cache
def obtener_configuracion() -> ConfiguracionAI:
    """Devuelve la configuración cargada del entorno."""
    return ConfiguracionAI()
