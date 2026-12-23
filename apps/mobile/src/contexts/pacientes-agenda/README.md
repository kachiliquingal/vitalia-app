# Contexto · Pacientes y Agenda

**Tipo:** Soporte · **Carpeta:** `src/contexts/pacientes-agenda`

Administra al Paciente, su Expediente (HC), antecedentes, alergias, el Consentimiento de Audio obligatorio (LOPDP) y la agenda del día.

| Capa              | Contenido                                                                                                    |
| ----------------- | ------------------------------------------------------------------------------------------------------------ |
| `domain/`         | Entidades y reglas de `Paciente`, `Expediente (HC)`, alergias y `Consentimiento de Audio`                    |
| `application/`    | Casos de uso de agenda del día, registro de Paciente y consulta de Expediente                                |
| `infrastructure/` | Repositorios y mocks iniciales (PF-31) / integración con `core-api`                                          |
| `presentation/`   | Pantallas `06`–`09` (`AgendaDia`, `NuevoPacienteDatos`, `NuevoPacienteConsentimiento`, `ExpedientePaciente`) |

**Reglas clave:** Consentimiento de Audio obligatorio (`true`) para guardar Paciente o iniciar Consulta.
