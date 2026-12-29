# Diseño Guiado por el Dominio (DDD) — VITALIA+

Este documento consolida el diseño estratégico y táctico de **VITALIA+** (`services/core-api`) alineado con la arquitectura hexagonal del monorepo, el esquema relacional en Supabase y los ADRs vigentes.

## Referencias relacionadas

- [Arquitectura del monorepo](../../ARCHITECTURE.md)
- [Modelo de datos (DBML)](../modelo-datos/er.dbml)
- [ADR-0002: Límites de arquitectura](../adr/0002-limites-de-arquitectura.md)
- [ADR-0003: Viabilidad Kichwa y Plan B](../adr/0003-viabilidad-kichwa-plan-b.md)
- [Glosario y lenguaje ubicuo](./glosario.md)
- [Reglas invariantes, eventos y puertos hexagonales](./reglas-y-eventos.md)

## Contextos delimitados (Bounded Contexts)

| Contexto               | Tipo      | Responsabilidad                                                                                                                               | Modelo principal                                                            | Tablas en Supabase                                | Dueño                                  |
| ---------------------- | --------- | --------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------- | ------------------------------------------------- | -------------------------------------- |
| **Atención Clínica**   | Principal | Ciclo de vida de consulta, validación médica en 2 pasos, resumen clínico, diagnóstico CIE-10, receta con cruce de alergias y guardado atómico | `Consulta` (raíz), `ResumenClinico`, `LineaReceta`, `ValidacionMedica`      | `consultas`, `resumenes_clinicos`, `receta_items` | Liz                                    |
| **Pacientes y Agenda** | Soporte   | Registro de pacientes (`HC-0001`), antecedentes normalizados, alergias, consentimiento obligatorio de audio (LOPDP) y expediente clínico      | `Paciente` (raíz), `Antecedente`, `ExpedientePaciente`                      | `pacientes`, `antecedentes`                       | Liz                                    |
| **Asistencia Kinti**   | Soporte   | Escucha por turnos, dictado por voz, diálogo de cierre, borrador de resumen, síntesis en Kichwa (Plan B) y audio temporal efímero en Redis    | `Turno`, `ReferenciaAudioTemporal`, `BorradorDeResumen`, `HuellaVocal` (P1) | `turnos`, `huellas_vocales`                       | Alex (IA) y Liz (adaptador `core-api`) |
| **Signos Vitales**     | Genérico  | Recepción de lecturas (simuladas, sensor o manual), validación de rangos físicos, alertas clínicas (NEWS2 / ESH 2023) y validación médica     | `RegistroSignosVitales` (raíz), `Lectura`, `PresionArterial`, `Alerta`      | `signos_vitales`                                  | Alejo                                  |
| **Cuenta y Plan**      | Genérico  | Autenticación (Supabase Auth), perfil profesional del médico, pausa de silencio, plan vigente y control de cuota diaria (10 + 1 premio)       | `Medico` (raíz), `CuotaDiaria`, `PlanTipo`                                  | `medicos`, `cuotas_diarias`                       | Liz                                    |

## Mapa de contexto (relaciones entre contextos)

```mermaid
flowchart LR
  PA[Pacientes y Agenda] -->|Proveedor/Cliente: alergias, idioma, consentimiento| AC[Atención Clínica]
  SV[Signos Vitales] -->|Lenguaje publicado: LecturaRegistrada, AlertaDeSignosEmitida| AC
  AK[Asistencia Kinti] -->|Capa anticorrupción: BorradorDeResumenGenerado| AC
  CP[Cuenta y Plan] -->|Política conformista: PuedeIniciarConsulta| AC
  AC -->|Evento: ConsultaGuardada| CP
  AC -->|Evento: ConsultaGuardada| PA
```
