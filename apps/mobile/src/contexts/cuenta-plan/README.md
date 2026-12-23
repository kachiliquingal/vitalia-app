# Contexto · Cuenta y Plan

**Tipo:** Genérico · **Carpeta:** `src/contexts/cuenta-plan`

Administra el perfil profesional del Médico (cédula, registro MSP, Pausa de Silencio y Huella Vocal P1), el acceso, la Cuota Diaria, la Consulta Extra, el Bloqueo y los Planes (`esencial`, `ilimitado`, `pro`).

| Capa              | Contenido                                                                                                 |
| ----------------- | --------------------------------------------------------------------------------------------------------- |
| `domain/`         | Entidades y reglas de `Médico`, `Cuota Diaria`, `Consulta Extra`, `Bloqueo`, `Plan` y `Pausa de Silencio` |
| `application/`    | Casos de uso de acceso, configuración del Médico y evaluación de Cuota Diaria                             |
| `infrastructure/` | Adaptadores de sesión y mock de `GET /cuota` (PF-31) / integración con `core-api`                         |
| `presentation/`   | Pantallas `01`–`05`, `21` y `Modal A` (`PlanYBloqueoModal`)                                               |

**Reglas clave:** Plan Esencial con 10 consultas/día + 1 Consulta Extra · Bloqueo hasta las 00:00 EC · Planes Ilimitado `$3,99` y PRO `$4,99`.
