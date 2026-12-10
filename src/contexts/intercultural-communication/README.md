# Contexto · Comunicación Intercultural Asistida

**Tipo:** Core · **Carpeta:** `src/contexts/intercultural-communication`

Facilitar la comprensión entre profesional y paciente en contextos multilingües (Kichwa ⇄ Español). Es apoyo contextual, no diagnóstico.

| Capa              | Contenido                                                                     |
| ----------------- | ----------------------------------------------------------------------------- |
| `domain/`         | `TranslationSession`, `LanguagePair`, `TranslatedPhrase`                      |
| `application/`    | Casos de uso: `ExecuteVoiceTranslation`                                       |
| `infrastructure/` | Implementaciones de los puertos del dominio (SQLite, IA, BLE, sincronización) |
| `presentation/`   | Se integra en la pestaña **Kinti** (selector de idioma y transcripción)       |

**Reglas de negocio:** —

Referencias: [ARCHITECTURE.md](../../../ARCHITECTURE.md) · Confluence [2.2 Diseño Táctico y Reglas de Negocio](https://uce-team-moviles.atlassian.net/wiki/spaces/VI/pages/3768782).
