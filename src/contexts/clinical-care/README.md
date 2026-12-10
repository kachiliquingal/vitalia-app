# Contexto · Atención Clínica Rural

**Tipo:** Core · **Carpeta:** `src/contexts/clinical-care`

Administrar la interacción asistencial con el paciente y su registro clínico local.

| Capa              | Contenido                                                                                                                                                                            |
| ----------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `domain/`         | `Consultation` (aggregate root), `Patient`, `SymptomTag`, `DiagnosticHypothesis`, `AllergyVerification`, `MedicalValidation`, `IConsultationRepository`, `ClinicalEvaluationService` |
| `application/`    | Casos de uso: `StartActiveListening`, `StructureConsultationCards`, `ValidateAndPersistConsultation`                                                                                 |
| `infrastructure/` | Implementaciones de los puertos del dominio (SQLite, IA, BLE, sincronización)                                                                                                        |
| `presentation/`   | Pestaña **Kinti** (`KintiScreen`) y pestaña **Resumen** (`SummaryScreen`)                                                                                                            |

**Reglas de negocio:** RN-01 (validación médica obligatoria) · RN-03 (alergias verificadas)

Referencias: [ARCHITECTURE.md](../../../ARCHITECTURE.md) · Confluence [2.2 Diseño Táctico y Reglas de Negocio](https://uce-team-moviles.atlassian.net/wiki/spaces/VI/pages/3768782).
