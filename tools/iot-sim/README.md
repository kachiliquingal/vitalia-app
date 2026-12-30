# Simulador IoT

Simula los equipos médicos de VITALIA+ (termómetro, oxímetro y tensiómetro) y emite lecturas de signos vitales en JSON. Dueño: Alejo.

Para la demo del 4 de enero los sensores son **simulados**, detrás del mismo puerto (`SensorPort`) que usarían los equipos Bluetooth reales más adelante. El simulador escribe las lecturas en la terminal y, con `--enviar`, también las envía a core-api (PF-94).

## Comandos

Requiere [uv](https://docs.astral.sh/uv/getting-started/installation/).

```bash
uv sync          # instala dependencias en .venv
npm start        # escenario normal, una lectura cada 2 s hasta Ctrl+C
npm run lint     # ruff + formato
npm test         # pytest
```

Para pasar opciones con npm, van después de `--`:

```bash
npm start -- --escenario fiebre
npm start -- --escenario spo2-baja --intervalo 1 --cantidad 5
npm start -- --help
```

| Opción        | Qué hace                                              | Por defecto          |
| ------------- | ----------------------------------------------------- | -------------------- |
| `--escenario` | `normal`, `fiebre`, `spo2-baja` o `desconectado`      | `ESCENARIO` o normal |
| `--intervalo` | Segundos entre lecturas                               | `INTERVALO_SEG` o 2  |
| `--cantidad`  | Número de lecturas; `0` = sin fin hasta Ctrl+C        | 0                    |
| `--semilla`   | Repite exactamente las mismas lecturas (para pruebas) | aleatorio            |
| `--enviar`    | Envía cada lectura a core-api (ver abajo)             | `ENVIAR` o no        |

Las lecturas salen por la salida estándar, una por línea; los mensajes de inicio y cierre van a la salida de errores. Así se pueden guardar en un archivo: `npm start -- --cantidad 10 > lecturas.jsonl`.

## Enviar las lecturas a core-api

Con `--enviar`, cada lectura se envía a la consulta activa del médico demo, según el contrato de [`openapi.yaml`](../../packages/contracts/openapi.yaml) (PF-93):

1. Inicia sesión con `POST /auth/login` y guarda el token.
2. Busca la consulta activa con `GET /consultas/activa`.
3. Envía la lectura con `POST /consultas/{consulta_id}/signos` y muestra las alertas que calculó core-api.

**Configuración.** Copia `.env.example` como `.env` en esta carpeta y completa la contraseña del usuario demo. El `.env` no se sube al repositorio.

```bash
CORE_API_URL=http://localhost:8000
CORE_API_EMAIL=maria.quishpe@vitalia.ec
CORE_API_PASSWORD=   # contraseña del usuario demo del seed local
```

**Prueba local** (con Supabase y core-api levantados):

1. Inicia una consulta con el médico demo, por ejemplo desde `http://localhost:8000/docs`: `POST /auth/login`, luego `POST /consultas/iniciar` con el token.
2. Arranca el simulador:

```bash
npm start -- --escenario fiebre --enviar
```

En la terminal verás, por cada lectura, algo como `Enviada a la consulta 6320e8f6-… · fiebre (moderada)`.

| Situación                                | Qué hace el simulador                               |
| ---------------------------------------- | --------------------------------------------------- |
| No hay consulta activa (404)             | Avisa y reintenta cada `ESPERA_REINTENTO_SEG` (5 s) |
| La consulta terminó o cambió (404 o 409) | Busca la nueva consulta activa                      |
| El token venció (401)                    | Vuelve a iniciar sesión                             |
| core-api rechazó la lectura (422)        | Muestra el motivo y sigue con la siguiente          |
| core-api no responde o falla (5xx)       | Avisa y reintenta cada `ESPERA_REINTENTO_SEG`       |
| Usuario o contraseña incorrectos         | Se detiene con código 2: reintentar no serviría     |

## Escenarios de demo

| Escenario      | Temperatura  | SpO₂    | Presión       | Pulso      | Para mostrar                        |
| -------------- | ------------ | ------- | ------------- | ---------- | ----------------------------------- |
| `normal`       | 36,2–37,2 °C | 96–99 % | 110–125/70–82 | 65–85 lpm  | Consulta sin alertas                |
| `fiebre`       | 38,4 °C      | 95–98 % | 112–126/72–82 | 90–105 lpm | El caso de Rosa del Figma y el seed |
| `spo2-baja`    | 36,4–37,2 °C | 88–91 % | 110–128/70–84 | 95–110 lpm | Saturación baja                     |
| `desconectado` | 36,2–37,2 °C | null    | 110–125/70–82 | null       | El oxímetro se desconecta           |

El simulador solo produce lecturas. Decidir si una lectura es una alerta le toca al dominio de Signos Vitales en core-api (PF-40).

## Formato de una lectura

El formato está definido en el contrato del equipo: esquema `LecturaSignosVitales` de [`packages/contracts/openapi.yaml`](../../packages/contracts/openapi.yaml). Los nombres de los signos vitales son los de la tabla `signos_vitales` de Supabase. Una prueba de contrato (`tests/test_contrato.py`) valida las lecturas de los cuatro escenarios contra ese esquema, así el simulador y el contrato no se pueden separar sin que falle el CI.

```json
{
  "medida_en": "2026-12-23T19:30:00Z",
  "temperatura_c": 38.4,
  "spo2_pct": 96,
  "sistolica_mmhg": 118,
  "diastolica_mmhg": 76,
  "frecuencia_cardiaca_lpm": 92,
  "origen": "simulado",
  "escenario": "fiebre",
  "equipos": [
    {
      "id": "sim-termometro-01",
      "tipo": "termometro",
      "nombre": "Termómetro",
      "bateria_pct": 100,
      "conectado": true
    },
    {
      "id": "sim-oximetro-01",
      "tipo": "oximetro",
      "nombre": "Oxímetro",
      "bateria_pct": 100,
      "conectado": true
    },
    {
      "id": "sim-tensiometro-01",
      "tipo": "tensiometro",
      "nombre": "Tensiómetro",
      "bateria_pct": 100,
      "conectado": true
    }
  ]
}
```

- `medida_en` está en UTC (ISO 8601).
- Si un equipo está desconectado, sus valores van en `null` y su `conectado` en `false`.
- La batería baja 0,05 % por lectura en cada equipo conectado.
- `escenario` y `equipos` sirven para la demo y la app; no se guardan en `signos_vitales`.
- Las alertas no viajan en la lectura: las calcula core-api al registrarla (PF-40).
