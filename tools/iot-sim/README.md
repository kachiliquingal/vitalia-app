# Simulador IoT

Simula los sensores médicos de VITALIA+ (termómetro, oxímetro y tensiómetro) y envía las lecturas a core-api. Dueño: Alejo.

Para la demo del 4 de enero los sensores son **simulados**, detrás del mismo puerto (`SensorPort`) que usarían los equipos Bluetooth reales más adelante. Por ahora el simulador solo arranca y muestra su configuración; las lecturas y los escenarios de demo llegan en IOT-00 a IOT-05.

## Comandos

Requiere [uv](https://docs.astral.sh/uv/getting-started/installation/).

```bash
uv sync          # instala dependencias en .venv
npm start        # ejecuta el simulador
npm run lint     # ruff + formato
npm test         # pytest
```
