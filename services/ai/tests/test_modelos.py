from pathlib import Path

import pytest

from app.config import ConfiguracionAI
from app.modelos import estado_modelos_locales, precargar_modelos, resolver_repo_whisper


def test_resolver_repo_whisper_acepta_nombre_corto_o_completo() -> None:
    assert resolver_repo_whisper("small") == "Systran/faster-whisper-small"
    assert resolver_repo_whisper("Systran/faster-whisper-base") == "Systran/faster-whisper-base"


def test_precargar_modelos_descarga_cuando_volumen_esta_vacio(tmp_path: Path) -> None:
    config = ConfiguracionAI(_env_file=None, models_dir=tmp_path)
    llamadas: list[tuple[str, str, str]] = []

    def falso_descargador(*, repo_id: str, local_dir: str, cache_dir: str) -> str:
        llamadas.append((repo_id, local_dir, cache_dir))
        destino = Path(local_dir)
        (destino / "config.json").write_text("{}", encoding="utf-8")
        if "whisper" in repo_id:
            (destino / "model.bin").write_bytes(b"whisper")
        else:
            (destino / "model.safetensors").write_bytes(b"mms")
        return local_dir

    resultado = precargar_modelos(config=config, descargador=falso_descargador)

    assert resultado == {"whisper": "descargado", "mms_tts": "descargado"}
    assert len(llamadas) == 2
    assert estado_modelos_locales(config) == {"whisper": True, "mms_tts": True}


def test_precargar_modelos_no_descarga_nada_si_ya_existen(tmp_path: Path) -> None:
    config = ConfiguracionAI(_env_file=None, models_dir=tmp_path)
    config.whisper_model_dir.mkdir(parents=True)
    (config.whisper_model_dir / "config.json").write_text("{}", encoding="utf-8")
    (config.whisper_model_dir / "model.bin").write_bytes(b"whisper")

    config.mms_tts_model_dir.mkdir(parents=True)
    (config.mms_tts_model_dir / "config.json").write_text("{}", encoding="utf-8")
    (config.mms_tts_model_dir / "model.safetensors").write_bytes(b"mms")

    def descargador_prohibido(**_kwargs: str) -> str:
        raise AssertionError("No debe descargar por red si los modelos ya existen")

    resultado = precargar_modelos(config=config, descargador=descargador_prohibido)

    assert resultado == {"whisper": "ya_descargado", "mms_tts": "ya_descargado"}


def test_precargar_modelos_rechaza_mms_1b_all(tmp_path: Path) -> None:
    config = ConfiguracionAI(
        _env_file=None,
        models_dir=tmp_path,
        mms_tts_model="facebook/mms-1b-all",
    )

    with pytest.raises(ValueError, match="mms-1b-all"):
        precargar_modelos(config=config)
