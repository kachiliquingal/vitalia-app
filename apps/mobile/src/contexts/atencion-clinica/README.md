# Contexto · Atención Clínica

**Tipo:** Principal (Core) · **Carpeta:** `src/contexts/atencion-clinica`

Gestiona la Consulta, el Resumen Clínico (con Receta y Líneas de Receta), el Diagnóstico (CIE-10), la Validación Médica en dos pasos y la Entrega Hablada al Paciente.

| Capa              | Contenido                                                                                                              |
| ----------------- | ---------------------------------------------------------------------------------------------------------------------- |
| `domain/`         | Entidades y reglas de `Consulta`, `Resumen Clínico`, `Receta`, `Línea de Receta` y validaciones                        |
| `application/`    | Casos de uso clínicos (validación de resumen y alergias, armado de receta y guardado)                                  |
| `infrastructure/` | Adaptadores de datos y mocks (PF-31) / integración con `core-api`                                                      |
| `presentation/`   | Pantallas `17`–`20` (`ResumenClinico`, `RecetaIndicaciones`, `EntregaHablada`, `ConsultaGuardada`) y Modales `B` y `C` |

**Reglas clave:** Validación Médica obligatoria en 2 pasos · La IA nunca diagnostica ni guarda · Cruce de alergias · Sin receta en PDF.
