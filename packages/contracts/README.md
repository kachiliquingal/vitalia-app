# @vitalia/contracts

Contratos OpenAPI del monorepo VITALIA+.

- `openapi.yaml`: rutas, payloads y errores entre `apps/mobile` y `services/core-api` (**GEN-02**).
- Tipos TypeScript para la app, **generados** desde `openapi.yaml` con `openapi-typescript` (no se escriben a mano).
- `ai-openapi.yaml`: contrato JSON interno entre `services/core-api` y `services/ai` (**PF-46**), incluyendo el formato de referencia al `Audio Temporal` en Redis (`ADR-0002` y `ADR-0003`). La app móvil nunca consume `services/ai` directamente.

Regla del equipo (GEN-08): el contrato no se cambia sin acuerdo de todos.

## Qué hay hoy

### Rutas de `openapi.yaml`

Todas exigen `Authorization: Bearer <token>` (JWT de Supabase, obtenido con `POST /auth/login`).

| Ruta                                           | Qué hace                                                         | Tarea |
| ---------------------------------------------- | ---------------------------------------------------------------- | ----- |
| `POST /consultas/{consulta_id}/signos`         | Registra una lectura en la consulta activa y calcula sus alertas | PF-93 |
| `GET /consultas/{consulta_id}/signos`          | Lista las lecturas de la consulta (`?solo_pendientes=true`)      | PF-93 |
| `POST /consultas/{consulta_id}/signos/validar` | El médico valida las lecturas pendientes                         | PF-93 |

### Esquemas

| Esquema                                            | Qué describe                                                              | Tarea |
| -------------------------------------------------- | ------------------------------------------------------------------------- | ----- |
| `LecturaSignosVitales`                             | Una medición de signos vitales (simulador IoT, sensores o ingreso manual) | PF-41 |
| `EstadoEquipo`                                     | Batería y conexión de cada equipo en la lectura                           | PF-41 |
| `OrigenLectura`, `CodigoAlerta`, `SeveridadAlerta` | Valores permitidos, iguales a los enums de Supabase y del dominio         | PF-41 |
| `LecturaSignosRegistrada`                          | La lectura guardada, con sus alertas y `validada_en`                      | PF-93 |
| `AlertaSignos`                                     | Una alerta calculada por el dominio (código, severidad y mensaje)         | PF-93 |
| `ResultadoValidacionSignos`                        | Cuántas lecturas se validaron y cómo quedaron                             | PF-93 |
| `Error`                                            | Formato estándar de error de core-api                                     | PF-93 |

## Quién usa cada esquema

- **Simulador IoT** (`tools/iot-sim`): emite `LecturaSignosVitales` y la envía con `POST /consultas/{consulta_id}/signos` (PF-94). Su prueba de contrato (`tests/test_contrato.py`) valida las lecturas contra este archivo, así que cambiar el esquema sin ajustar el simulador hace fallar el CI.
- **core-api** (`signos_vitales`): el dominio valida los mismos límites y decimales (PF-40) y las rutas de signos vitales implementan este contrato (PF-77 y PF-78).

## Validar el archivo

```bash
uvx openapi-spec-validator packages/contracts/openapi.yaml
```
