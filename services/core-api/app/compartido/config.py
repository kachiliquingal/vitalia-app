"""Configuración del servicio core-api leída desde variables de entorno."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Configuracion(BaseSettings):
    """Variables de entorno de core-api."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    env: str = "development"
    database_url: str = "postgresql+psycopg://postgres:postgres@127.0.0.1:54322/postgres"
    supabase_url: str = "http://127.0.0.1:54321"
    supabase_anon_key: str = ""
    supabase_jwt_secret: str = ""
    cors_origins: str = "*"
    redis_url: str = "redis://127.0.0.1:6379/0"
    redis_audio_ttl_seg: int = 300
    ai_service_url: str = "http://127.0.0.1:8001"
    ai_timeout_seg: float = 15.0

    @property
    def jwks_url(self) -> str:
        """URL del endpoint JWKS de Supabase Auth."""
        return f"{self.supabase_url.rstrip('/')}/auth/v1/.well-known/jwks.json"

    @property
    def lista_cors_origins(self) -> list[str]:
        """Lista de orígenes permitidos para CORS."""
        if self.cors_origins.strip() == "*":
            return ["*"]
        return [origen.strip() for origen in self.cors_origins.split(",") if origen.strip()]


@lru_cache
def obtener_configuracion() -> Configuracion:
    """Devuelve la instancia cacheada de configuración."""
    return Configuracion()
