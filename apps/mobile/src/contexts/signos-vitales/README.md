# Contexto · Signos Vitales

**Tipo:** Genérico · **Carpeta:** `src/contexts/signos-vitales`

Administra las Lecturas de Signos (origen `simulado`, `sensor` o `manual`), sus rangos clínicos, las Alertas de Signos y su estado pendiente hasta la Validación de Lectura por el Médico.

| Capa              | Contenido                                                                            |
| ----------------- | ------------------------------------------------------------------------------------ |
| `domain/`         | Objetos de valor `Lectura de Signos`, `Origen`, rangos clínicos y `Alerta de Signos` |
| `application/`    | Casos de uso de registro manual, lectura simulada y preparación para validación      |
| `infrastructure/` | Mocks de sensores (PF-31) / recepción de lecturas vía `core-api`                     |
| `presentation/`   | Pantallas `10` y `15` (`SensoresMedicos`, `SignosVitalesManuales`)                   |

**Reglas clave:** Toda Lectura de Signos queda pendiente hasta que el Médico la valide al confirmar el Resumen Clínico.
