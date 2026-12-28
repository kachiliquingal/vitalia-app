# @vitalia/contracts

Contratos OpenAPI del monorepo VITALIA+.

- `openapi.yaml`: rutas, payloads y errores entre `apps/mobile` y `services/core-api` (**GEN-02**).
- Tipos TypeScript para la app, **generados** desde `openapi.yaml` con `openapi-typescript` (no se escriben a mano).
- `ai-openapi.yaml`: contrato JSON interno entre `services/core-api` y `services/ai` (**PF-46**), incluyendo el formato de referencia al `Audio Temporal` en Redis (`ADR-0002` y `ADR-0003`). La app móvil nunca consume `services/ai` directamente.

Regla del equipo (GEN-08): el contrato no se cambia sin acuerdo de todos.

## Qué hay hoy

| Esquema                                            | Qué describe                                                              | Tarea |
| -------------------------------------------------- | ------------------------------------------------------------------------- | ----- |
| `LecturaSignosVitales`                             | Una medición de signos vitales (simulador IoT, sensores o ingreso manual) | PF-41 |
| `EstadoEquipo`                                     | Batería y conexión de cada equipo en la lectura                           | PF-41 |
| `OrigenLectura`, `CodigoAlerta`, `SeveridadAlerta` | Valores permitidos, iguales a los enums de Supabase y del dominio         | PF-41 |

Las rutas y el resto de los esquemas se agregan en PF-31.

## Quién usa cada esquema

- **Simulador IoT** (`tools/iot-sim`): emite `LecturaSignosVitales`. Su prueba de contrato (`tests/test_contrato.py`) valida las lecturas contra este archivo, así que cambiar el esquema sin ajustar el simulador hace fallar el CI.
- **core-api** (`signos_vitales`): el dominio valida los mismos límites y decimales (PF-40).

## Validar el archivo

```bash
uvx openapi-spec-validator packages/contracts/openapi.yaml
```
