"""Configuración base del entorno de services/ai (IA-00)."""

from functools import lru_cache
from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


def _normalizar_subcarpeta_modelo(identificador: str) -> str:
    """Convierte identificadores con '/' en nombres de carpeta seguros."""
    return identificador.strip().strip("/").replace("/", "--")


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

    @property
    def hf_cache_dir(self) -> Path:
        """Ruta de caché de Hugging Face dentro del volumen de modelos (AJ-06)."""
        return self.models_dir / "hf-cache"

    @property
    def whisper_model_dir(self) -> Path:
        """Ruta local donde se almacena el modelo Faster-Whisper."""
        return self.models_dir / "whisper" / _normalizar_subcarpeta_modelo(self.whisper_model)

    @property
    def mms_tts_model_dir(self) -> Path:
        """Ruta local donde se almacena el modelo MMS-TTS de Kichwa."""
        return self.models_dir / "mms-tts" / _normalizar_subcarpeta_modelo(self.mms_tts_model)


@lru_cache
def obtener_configuracion() -> ConfiguracionAI:
    """Devuelve la configuración cargada del entorno."""
    return ConfiguracionAI()
