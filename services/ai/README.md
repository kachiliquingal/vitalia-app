# Servicio de IA

Voz a texto, traducción Kichwa ↔ Español, resumen clínico y voz al paciente, en **Python 3.12 + FastAPI**. Dueño: Alex.

Expone `/health`, `POST /transcribir` y `GET /frases`. Los siguientes puertos (`POST /traducir`, `POST /voz`, `POST /resumen`) se completan en `PF-60`, `PF-57`, `PF-59` y `PF-61`.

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

## Banco Plan B ES–Kichwa y limitaciones dialectales (PF-58, ADR-0003)

- `app/datos/frases_plan_b.json` contiene 50 frases clínicas validadas en las 5 categorías del contrato (`saludo`, `anamnesis`, `examen_fisico`, `indicaciones`, `entrega_hablada`) servidas en memoria RAM por `GET /frases?categoria=...` sin requerir modelos cargados.
- `app/datos/glosario_clinico_kichwa.json` reúne términos clínicos, posologías y ejemplos Few-Shot reutilizados por `POST /traducir` (`PF-57`).
- Se emplea **Kichwa ecuatoriano unificado** (sistema trivocálico `a/i/u` y grafías `k`, `w`, `sh`, `ll`, `ts`); pueden presentarse variaciones léxicas y fonéticas regionales entre Sierra Norte, Sierra Centro y Amazonía. Para la síntesis local con Meta MMS-TTS (`PF-59`), se aplica la normalización `w -> hu` en tiempo de ejecución.

## Reglas que no se negocian

- El audio llega por Redis y se descarta al procesarlo; nunca se guarda en disco ni en Supabase.
- Los logs no llevan contenido clínico.
- El texto se anonimiza antes de enviarlo a Gemini (AJ-04).
