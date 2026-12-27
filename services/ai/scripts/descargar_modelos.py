"""Precarga los modelos locales en el volumen configurado en MODELS_DIR."""

import sys
from pathlib import Path

RAIZ_SERVICIO = Path(__file__).resolve().parents[1]
if str(RAIZ_SERVICIO) not in sys.path:
    sys.path.insert(0, str(RAIZ_SERVICIO))


def main() -> int:
    from app.config import obtener_configuracion
    from app.modelos import precargar_modelos, resolver_repo_whisper

    config = obtener_configuracion()
    resultado = precargar_modelos(config=config)

    print(f"[modelos] directorio base: {config.models_dir}")
    print(
        f"[modelos] whisper ({resolver_repo_whisper(config.whisper_model)}): "
        f"{resultado['whisper']} -> {config.whisper_model_dir}"
    )
    print(
        f"[modelos] mms_tts ({config.mms_tts_model}): "
        f"{resultado['mms_tts']} -> {config.mms_tts_model_dir}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
