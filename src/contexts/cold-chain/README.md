# Contexto · Monitoreo de Cadena de Frío

**Tipo:** Core · **Carpeta:** `src/contexts/cold-chain`

Vigilar las condiciones térmicas de vacunas, insulina y medicamentos, y emitir alertas.

| Capa              | Contenido                                                                                                                              |
| ----------------- | -------------------------------------------------------------------------------------------------------------------------------------- |
| `domain/`         | `ThermalSensor`, `TemperatureReading`, `ThermalStatus`, `COLD_CHAIN_THRESHOLDS`, `ColdChainRuleService`, `IThermalTelemetryRepository` |
| `application/`    | Casos de uso: `ProcessThermalTelemetry`                                                                                                |
| `infrastructure/` | Implementaciones de los puertos del dominio (SQLite, IA, BLE, sincronización)                                                          |
| `presentation/`   | Pestaña **Frío** (`ColdChainScreen`): preparar y monitoreo activo                                                                      |

**Reglas de negocio:** RN-02 (rango 2,0–8,0 °C) · RN-05 (preventivo 7,0–7,9 °C) · RN-06 (batería < 20 %)

Referencias: [ARCHITECTURE.md](../../../ARCHITECTURE.md) · Confluence [2.2 Diseño Táctico y Reglas de Negocio](https://uce-team-moviles.atlassian.net/wiki/spaces/VI/pages/3768782).
