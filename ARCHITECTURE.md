# Arquitectura de VITALIA+

Este documento describe cómo está organizado el código y por qué. Se basa en el **Documento de Contexto v2** y en el **Plan de Backend v2** acordados por el equipo. El detalle del dominio vive en [`docs/ddd`](docs/ddd/README.md) y el del modelo de datos en [`docs/modelo-datos`](docs/modelo-datos/README.md).

Si algo cambia en el modelo de dominio, se acuerda primero con el equipo y luego se actualiza aquí.

---

## 1. Visión general

VITALIA+ funciona **en línea**: la app móvil habla con core-api, que guarda los datos en **Supabase** y delega la voz, la traducción y el resumen al **servicio de IA**. Los signos vitales llegan desde un **simulador IoT** en esta fase. Todo corre en local con **Docker** para la demo.

```mermaid
flowchart LR
    APP["App móvil<br/>(Expo)"]
    API["core-api<br/>(FastAPI)"]
    AI["Servicio de IA<br/>(FastAPI)"]
    SIM["Simulador IoT"]
    DB[("Supabase<br/>Postgres · Auth · Realtime")]
    R[("Redis<br/>Audio Temporal")]
    G["Gemini"]

    APP -- HTTP + JWT --> API
    APP -. Realtime .-> DB
    SIM -- POST lecturas --> API
    API -- SQL --> DB
    API -- guarda y borra audio --> R
    API -- HTTP --> AI
    AI -- lee audio --> R
    AI -- texto anonimizado --> G
```

---

## 2. Monorepo

| Carpeta              | Lenguaje     | Qué contiene                                       |
| -------------------- | ------------ | -------------------------------------------------- |
| `apps/mobile`        | TypeScript   | App Expo para el médico                            |
| `services/core-api`  | Python 3.12  | Dominio y API, un paquete por contexto delimitado  |
| `services/ai`        | Python 3.12  | Voz a texto, traducción, resumen y voz al paciente |
| `tools/iot-sim`      | Python 3.12  | Simulador de sensores médicos                      |
| `packages/contracts` | OpenAPI / TS | Contrato de la API y tipos generados para la app   |
| `supabase`           | SQL          | Migraciones, políticas RLS y seed                  |

Turborepo orquesta `dev`, `lint`, `typecheck`, `test` y `build` en todos los paquetes. Los servicios Python entran al mismo pipeline con un `package.json` mínimo que llama a `uv`. Ver [ADR-0001](docs/adr/0001-monorepo-con-turborepo.md).

---

## 3. Contextos delimitados

| Contexto               | Tipo      | Modelo principal                                                     | Carpeta en core-api              |
| ---------------------- | --------- | -------------------------------------------------------------------- | -------------------------------- |
| **Atención Clínica**   | Principal | Consulta (raíz), Resumen Clínico con Receta, Validación Médica       | `app/contextos/atencion_clinica` |
| **Pacientes y Agenda** | Soporte   | Paciente (raíz), Antecedentes, Consentimiento de Audio               | `app/contextos/pacientes_agenda` |
| **Asistencia Kinti**   | Soporte   | Sesión de Escucha (raíz), Turno, Borrador de Resumen, Audio Temporal | `app/contextos/asistencia_kinti` |
| **Signos Vitales**     | Genérico  | Lectura (objeto de valor) con Origen, Alerta                         | `app/contextos/signos_vitales`   |
| **Cuenta y Plan**      | Genérico  | Médico (raíz), Cuota Diaria, Plan                                    | `app/contextos/cuenta_plan`      |

### Relaciones entre contextos

```mermaid
flowchart LR
    PA["Pacientes y Agenda"]
    SV["Signos Vitales"]
    AK["Asistencia Kinti"]
    CP["Cuenta y Plan"]
    AC["Atención Clínica"]

    PA -- alergias, idioma y consentimiento --> AC
    SV -- LecturaRegistrada · AlertaDeSignosEmitida --> AC
    AK -- BorradorDeResumenGenerado --> AC
    CP -- PuedeIniciarConsulta --> AC
    AC -- ConsultaGuardada --> CP
    AC -- ConsultaGuardada --> PA
```

- **Asistencia Kinti** solo produce borradores: Atención Clínica decide y la IA nunca guarda.
- Los contextos se comunican por **eventos de dominio** o por interfaces de lectura, nunca importando el dominio de otro.

---

## 4. Capas dentro de cada contexto (hexagonal)

```
app/contextos/<contexto>/
├── dominio/          Entidades, objetos de valor, eventos y puertos (interfaces)
├── aplicacion/       Casos de uso que orquestan el dominio
├── infraestructura/  Adaptadores que implementan los puertos: Postgres, Redis, servicio de IA
└── api/              Rutas HTTP de FastAPI
```

**Regla de dependencias:** cada capa solo importa las de abajo.

```
api ──▶ infraestructura ──▶ aplicacion ──▶ dominio
```

- El dominio no importa FastAPI, Starlette, Uvicorn ni httpx.
- Los puertos viven en el dominio (`TranscriptorPort`, `SensorPort`, `AlmacenAudioTemporalPort`, `RepositorioConsultas`…) y la infraestructura los implementa.
- `app/compartido` (ids, bus de eventos, errores y auth) no importa ningún contexto.

### Cómo se verifica

| Dónde     | Herramienta                | Qué revisa                                                                    |
| --------- | -------------------------- | ----------------------------------------------------------------------------- |
| core-api  | `import-linter`            | Capas, dominios independientes, dominio sin frameworks y `compartido` aislado |
| App móvil | `eslint-plugin-boundaries` | Un contexto no importa a otro; el dominio no importa capas externas           |

Ambas corren en el CI de cada pull request. Ver [ADR-0002](docs/adr/0002-limites-de-arquitectura.md).

---

## 5. Reglas del dominio

1. No se guarda una Consulta sin **Validación Médica** completa: resumen confirmado (incluye validar las lecturas de signos) y alergias confirmadas.
2. **La IA solo produce borradores.** El diagnóstico y el tratamiento los registra el médico.
3. Cada línea de receta se contrasta con las alergias del paciente; si choca, se alerta y decide el médico.
4. Sin **Consentimiento de Audio** no se inicia una consulta.
5. Un médico tiene como máximo **una consulta activa**.
6. Estados de la consulta: Programada → En curso → En diálogo → Validada → Guardada (o Cancelada).
7. **Cuota Diaria** del Plan Esencial: 10 consultas completadas al día, una extra de premio al completar la décima y bloqueo hasta las 00:00 de Ecuador.
8. Las lecturas de signos, aunque vengan de un sensor, las valida el médico.
9. El **Audio Temporal** vive solo en Redis, sin persistencia y con TTL. Nunca llega a Supabase y los logs no llevan contenido clínico.
10. Los datos se guardan solo en Supabase. Nada se envía al MSP.

---

## 6. Camino del audio (un turno)

1. La app detecta el fin de frase (pausa de silencio) y envía el fragmento a core-api.
2. core-api valida el JWT, el consentimiento y la cuota, y guarda el fragmento en Redis con TTL.
3. core-api llama al servicio de IA, que lee el audio, transcribe y traduce.
4. core-api guarda solo el texto del turno y borra el fragmento de Redis.
5. Al generarse el Borrador de Resumen se borra cualquier audio que quede de esa consulta.

---

## 7. Decisiones de arquitectura

Las decisiones se registran como ADR cortos en [`docs/adr`](docs/adr/README.md).
