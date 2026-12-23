# Contexto · Asistencia Kinti

**Tipo:** Soporte · **Carpeta:** `src/contexts/asistencia-kinti`

Gestiona la Sesión de Escucha, los Turnos en Modo de Consulta (`mismo_idioma` o `interprete`), el dictado por voz, el Diálogo de Cierre y el Borrador de Resumen.

| Capa              | Contenido                                                                                                                       |
| ----------------- | ------------------------------------------------------------------------------------------------------------------------------- |
| `domain/`         | Entidades y reglas de `Sesión de Escucha`, `Turno`, `Modo de Consulta`, `Borrador de Resumen` y dictado                         |
| `application/`    | Casos de uso de escucha por turnos, cambio manual de turno, dictado y Diálogo de Cierre                                         |
| `infrastructure/` | Adaptadores de simulación / integración con `core-api` y `expo-speech`                                                          |
| `presentation/`   | Pantallas `11`–`14` y `16` (`KintiReposo`, `ConsultaMismoIdioma`, `ConsultaInterprete`, `TranscripcionRapida`, `DialogoCierre`) |

**Reglas clave:** Kinti solo genera borradores; el Audio Temporal nunca se persiste en base de datos ni en logs.
