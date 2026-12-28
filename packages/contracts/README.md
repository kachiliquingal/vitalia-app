# @vitalia/contracts

Contratos OpenAPI del monorepo VITALIA+.

- `openapi.yaml`: rutas, payloads y errores entre `apps/mobile` y `services/core-api` (**GEN-02**).
- Tipos TypeScript para la app, **generados** desde `openapi.yaml` con `openapi-typescript` (no se escriben a mano).
- `ai-openapi.yaml`: contrato JSON interno entre `services/core-api` y `services/ai` (**PF-46**), incluyendo el formato de referencia al `Audio Temporal` en Redis (`ADR-0002` y `ADR-0003`). La app móvil nunca consume `services/ai` directamente.

Regla del equipo (GEN-08): el contrato no se cambia sin acuerdo de todos.
