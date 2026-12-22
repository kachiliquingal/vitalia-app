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
```

## Reglas que no se negocian

- El audio llega por Redis y se descarta al procesarlo; nunca se guarda en disco ni en Supabase.
- Los logs no llevan contenido clínico.
- El texto se anonimiza antes de enviarlo a Gemini (AJ-04).
