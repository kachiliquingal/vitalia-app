"""Verificación y precarga de modelos locales en /models (AJ-06)."""

from collections.abc import Callable
from pathlib import Path

from huggingface_hub import snapshot_download

from app.config import ConfiguracionAI, obtener_configuracion

MODELOS_DESCARTADOS_ADR0003 = frozenset({"facebook/mms-1b-all", "mms-1b-all"})


def resolver_repo_whisper(identificador: str) -> str:
    """Convierte un tamaño corto ('small') en su repositorio CTranslate2 de Hugging Face."""
    limpio = identificador.strip().strip("/")
    if "/" in limpio:
        return limpio
    return f"Systran/faster-whisper-{limpio}"


def validar_modelos_permitidos(config: ConfiguracionAI) -> None:
    """Impide precargar modelos descartados en ADR-0003 (como mms-1b-all)."""
    for valor in (config.whisper_model, config.mms_tts_model):
        limpio = valor.strip().strip("/").lower()
        if limpio in MODELOS_DESCARTADOS_ADR0003 or limpio.endswith("/mms-1b-all"):
            msg = "El modelo mms-1b-all (~3.8 GB) fue descartado en Sprint 1."
            raise ValueError(msg)


def _archivo_con_contenido(ruta: Path) -> bool:
    return ruta.is_file() and ruta.stat().st_size > 0


def whisper_esta_descargado(directorio: Path) -> bool:
    """Comprueba si el directorio local de Faster-Whisper ya contiene sus archivos clave."""
    return _archivo_con_contenido(directorio / "config.json") and _archivo_con_contenido(
        directorio / "model.bin"
    )


def mms_tts_esta_descargado(directorio: Path) -> bool:
    """Comprueba si el directorio local de MMS-TTS ya contiene configuración y pesos."""
    tiene_config = _archivo_con_contenido(directorio / "config.json")
    tiene_pesos = _archivo_con_contenido(
        directorio / "model.safetensors"
    ) or _archivo_con_contenido(directorio / "pytorch_model.bin")
    return tiene_config and tiene_pesos


def estado_modelos_locales(config: ConfiguracionAI) -> dict[str, bool]:
    """Indica qué modelos locales ya están listos en el volumen configurado."""
    return {
        "whisper": whisper_esta_descargado(config.whisper_model_dir),
        "mms_tts": mms_tts_esta_descargado(config.mms_tts_model_dir),
    }


def precargar_modelos(
    config: ConfiguracionAI | None = None,
    descargador: Callable[..., str] = snapshot_download,
) -> dict[str, str]:
    """Descarga en el volumen solo los modelos que aún no existan localmente."""
    cfg = config or obtener_configuracion()
    validar_modelos_permitidos(cfg)

    cfg.models_dir.mkdir(parents=True, exist_ok=True)
    cfg.hf_cache_dir.mkdir(parents=True, exist_ok=True)

    objetivos = (
        (
            "whisper",
            resolver_repo_whisper(cfg.whisper_model),
            cfg.whisper_model_dir,
            whisper_esta_descargado,
        ),
        (
            "mms_tts",
            cfg.mms_tts_model.strip().strip("/"),
            cfg.mms_tts_model_dir,
            mms_tts_esta_descargado,
        ),
    )

    resultado: dict[str, str] = {}
    for clave, repo_id, destino, verificador in objetivos:
        if verificador(destino):
            resultado[clave] = "ya_descargado"
            continue

        destino.mkdir(parents=True, exist_ok=True)
        descargador(
            repo_id=repo_id,
            local_dir=str(destino),
            cache_dir=str(cfg.hf_cache_dir),
        )
        resultado[clave] = "descargado"

    return resultado
