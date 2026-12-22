# ADR-0001 · Monorepo con Turborepo

- **Estado:** Aceptada
- **Fecha:** 2026-12-22
- **Responsable:** Kléber Chiliquinga
- **Tarea de Jira:** PF-20

## Contexto

VITALIA+ tiene cuatro piezas que cambian juntas: la app móvil (TypeScript), core-api y el servicio de IA (Python) y el simulador IoT (Python). El equipo decidió en clase trabajar en un solo repositorio y ejecutar todo en local con Docker (Plan de Backend v2, decisiones 1 y 2).

## Decisión

Un monorepo orquestado con **Turborepo**, con workspaces de npm:

- `apps/mobile`, `services/core-api`, `services/ai`, `tools/iot-sim`, `packages/contracts`, `supabase/` y `docs/`.
- Cada servicio Python tiene un `package.json` mínimo que llama a `uv`, `ruff` y `pytest`, y así entra al mismo pipeline (`turbo run lint test`) sin cambiar de lenguaje.
- Docker Compose levanta Redis y los servicios; Supabase lo levanta su CLI.

## Consecuencias

- Un solo `npm install` y un solo CI para todo el equipo.
- Los cambios que tocan varias piezas (por ejemplo, el contrato de la API) van en un solo pull request.
- Quien trabaje en Python necesita `uv` además de Node.
