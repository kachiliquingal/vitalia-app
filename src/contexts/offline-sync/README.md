# Contexto · Sincronización Offline-First

**Tipo:** Supporting · **Carpeta:** `src/contexts/offline-sync`

Permitir la persistencia local y la sincronización diferida. Es transversal: no define reglas clínicas ni térmicas.

| Capa              | Contenido                                                                     |
| ----------------- | ----------------------------------------------------------------------------- |
| `domain/`         | `SyncOperation`, `SyncStatus`, `IOfflineSyncRepository`                       |
| `application/`    | Casos de uso: Envío de la cola al recuperar conectividad                      |
| `infrastructure/` | Implementaciones de los puertos del dominio (SQLite, IA, BLE, sincronización) |
| `presentation/`   | Indicador «Offline OK» en las cabeceras                                       |

**Reglas de negocio:** RN-04 (ningún flujo crítico depende de HTTP)

Referencias: [ARCHITECTURE.md](../../../ARCHITECTURE.md) · Confluence [2.2 Diseño Táctico y Reglas de Negocio](https://uce-team-moviles.atlassian.net/wiki/spaces/VI/pages/3768782).
