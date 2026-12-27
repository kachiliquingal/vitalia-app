# Servicio de IA

Voz a texto, traducción Kichwa ↔ Español, resumen clínico y voz al paciente, en **Python 3.12 + FastAPI**. Dueño: Alex.

Por ahora solo expone `/health`. Los puertos y endpoints (`/transcribir`, `/traducir`, `/resumir`, `/sintetizar`) se agregan en las tareas IA-01 y siguientes.

## Comandos

Requiere [uv](https://docs.astral.sh/uv/getting-started/installation/).

```bash
uv sync              # instala dependencias en .venv
npm run dev          # servidor en http://localhost:8001 (docs en /docs)
npm run lint         # ruff + formato
npm test             # pytest
npm run models:download  # precarga modelos locales en MODELS_DIR
```

## Volumen de modelos en Docker (AJ-06)

Para precargar Faster-Whisper (`small`) y Meta MMS-TTS (`facebook/mms-tts-quw`) una sola vez en el volumen `modelos-ia` desde la raíz del monorepo:

```bash
docker compose run --rm ai uv run --no-dev python scripts/descargar_modelos.py
```

Si los modelos ya existen en `/models`, el script no vuelve a descargar nada.

## Reglas que no se negocian

- El audio llega por Redis y se descarta al procesarlo; nunca se guarda en disco ni en Supabase.
- Los logs no llevan contenido clínico.
- El texto se anonimiza antes de enviarlo a Gemini (AJ-04).
