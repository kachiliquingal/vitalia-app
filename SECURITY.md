# Política de seguridad

VITALIA+ está pensada para manejar **información clínica sensible**. Aunque hoy es un proyecto académico en desarrollo, tomamos en serio cualquier problema de seguridad.

## Versiones con soporte

| Versión                 | Soporte |
| ----------------------- | ------- |
| `main` (última versión) | ✅ Sí   |
| Versiones anteriores    | ❌ No   |

## Cómo reportar una vulnerabilidad

**No abras un issue público** para reportar una vulnerabilidad.

Repórtala de forma privada por uno de estos medios:

1. **GitHub:** pestaña _Security_ → _Report a vulnerability_ (reporte privado).
2. **Correo:** **kachiliquingal@uce.edu.ec**, con el asunto `[Seguridad] VITALIA+`.

Incluye, si es posible:

- Descripción del problema y su posible impacto.
- Pasos para reproducirlo.
- Versión, rama o commit afectado.

## Qué esperar

- Confirmación de recepción en un plazo de **5 días hábiles**.
- Evaluación del problema y, si se confirma, un plan de corrección.
- Aviso cuando la corrección esté integrada en `main`.

## Buenas prácticas del equipo

- Nunca subir credenciales, claves de API ni archivos `.env` (están en `.gitignore`).
- No usar datos reales de pacientes en desarrollo ni en pruebas: solo datos simulados.
- Revisar las dependencias con `npm audit` antes de cada entrega.
