# core-api

Dominio y API de VITALIA+ en **Python 3.12 + FastAPI**, con DDD y arquitectura hexagonal. Dueña: Liz.

## Estructura

```
app/
├── main.py              # arma la aplicación FastAPI y expone /health
├── compartido/          # ids, bus de eventos, errores y auth (no importa contextos)
└── contextos/
    ├── atencion_clinica/    # principal · Liz
    ├── pacientes_agenda/    # soporte · Liz
    ├── asistencia_kinti/    # soporte · Alex y Liz
    ├── signos_vitales/      # genérico · Alejo
    └── cuenta_plan/         # genérico · Liz
        ├── dominio/         # entidades, objetos de valor, eventos y puertos
        ├── aplicacion/      # casos de uso
        ├── infraestructura/ # adaptadores (Postgres, Redis, IA)
        └── api/             # rutas HTTP
```

## Límites de la arquitectura

`lint-imports` revisa en cada pull request estos contratos (definidos en `pyproject.toml`):

1. En cada contexto las capas solo importan hacia abajo: `api` → `infraestructura` → `aplicacion` → `dominio`.
2. Los dominios de los cinco contextos no se importan entre sí. Se comunican por eventos o por `compartido`.
3. El dominio no importa frameworks (FastAPI, Starlette, Uvicorn, httpx).
4. `compartido` no importa ningún contexto.

Si un contrato falla, el mensaje indica el archivo y la línea del import prohibido.

## Comandos

Requiere [uv](https://docs.astral.sh/uv/getting-started/installation/).

```bash
uv sync              # instala dependencias en .venv
npm run dev          # servidor en http://localhost:8000 (docs en /docs)
npm run lint         # ruff + formato + import-linter
npm test             # pytest
```

Desde la raíz del monorepo también funciona `npx turbo run lint test --filter=@vitalia/core-api`.
