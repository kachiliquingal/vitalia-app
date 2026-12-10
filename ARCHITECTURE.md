# Arquitectura de VITALIA+

Este documento describe cómo está organizado el código de la app y por qué. Es la versión técnica de la documentación de Confluence:

- [2.1 Diseño Estratégico y Lenguaje Ubicuo](https://uce-team-moviles.atlassian.net/wiki/spaces/VI/pages/3801421)
- [2.2 Diseño Táctico y Reglas de Negocio](https://uce-team-moviles.atlassian.net/wiki/spaces/VI/pages/3768782)
- [4.1 Arquitectura del sistema](https://uce-team-moviles.atlassian.net/wiki/spaces/VI/pages/3833896)

Si algo cambia en el modelo de dominio, se actualiza primero en Confluence y luego aquí.

---

## 1. Visión general

VITALIA+ es una app **offline-first**: la consulta, la traducción y el monitoreo de la cadena de frío funcionan **sin internet**. Los datos se guardan en el dispositivo y se sincronizan cuando hay señal. Los sensores ESP32 se comunican con la app por **BLE o Wi-Fi local**.

<p align="center">
  <img src="docs/images/arquitectura-sistema.png" width="900" alt="Diagrama de arquitectura de VITALIA+" />
</p>

---

## 2. Dominio y subdominios

**Dominio principal:** gestión digital de atención médica rural con soporte operativo offline, asistencia clínica y resguardo de cadena de frío.

| Subdominio                               | Tipo       | Valor estratégico                                              |
| ---------------------------------------- | ---------- | -------------------------------------------------------------- |
| Atención clínica rural                   | **Core**   | Centro funcional del producto                                  |
| Comunicación clínica intercultural       | **Core**   | Diferencia la solución en contextos con diversidad lingüística |
| Monitoreo de cadena de frío              | **Core**   | Prevención operativa y menos pérdidas evitables                |
| Sincronización y operación offline-first | Supporting | Continuidad del servicio en terreno                            |
| Gestión institucional y trazabilidad     | Supporting | Adopción por entidades públicas de salud                       |
| Infraestructura IoT y mensajería técnica | Generic    | Necesaria, pero no define la singularidad del negocio          |

---

## 3. Contextos delimitados

Cada contexto delimitado es un módulo en `src/contexts/`:

| Contexto                             | Carpeta                       | Elementos tácticos principales                                                                                                          |
| ------------------------------------ | ----------------------------- | --------------------------------------------------------------------------------------------------------------------------------------- |
| Atención Clínica Rural               | `clinical-care`               | `Consultation` (aggregate root), `Patient`, `SymptomTag`, `AllergyVerification`, `IConsultationRepository`, `ClinicalEvaluationService` |
| Comunicación Intercultural Asistida  | `intercultural-communication` | `TranslationSession`, `LanguagePair`                                                                                                    |
| Monitoreo de Cadena de Frío          | `cold-chain`                  | `ThermalSensor`, `TemperatureReading`, `ColdChainRuleService`, `IThermalTelemetryRepository`                                            |
| Sincronización Offline-First         | `offline-sync`                | `SyncOperation`, `IOfflineSyncRepository`                                                                                               |
| Gestión Institucional y Trazabilidad | `institutional-traceability`  | Reservado para una fase posterior                                                                                                       |

### Relaciones entre contextos

```mermaid
flowchart LR
    CC["Atención Clínica Rural<br/>(eje funcional)"]
    IC["Comunicación Intercultural"]
    CF["Cadena de Frío"]
    OS["Sincronización Offline-First"]
    IT["Trazabilidad Institucional"]

    IC -- apoya a --> CC
    CC -- registros pendientes --> OS
    CF -- lecturas y alertas --> OS
    CC -- eventos clínicos --> IT
    CF -- eventos térmicos --> IT
```

- **Comunicación Intercultural** apoya a Atención Clínica, pero **no sustituye el criterio médico**.
- **Cadena de Frío** comparte alertas sin invadir el modelo clínico.
- **Sincronización** es transversal: no define reglas clínicas ni térmicas.
- **Trazabilidad** consume eventos consolidados de los demás contextos.

Regla práctica: un contexto **no importa** código interno de otro. Si necesitan comunicarse, lo hacen mediante la capa `application` o eventos.

---

## 4. Capas dentro de cada contexto

```
src/contexts/<contexto>/
├── domain/           Entidades, value objects, servicios de dominio, reglas y puertos (interfaces)
├── application/      Casos de uso que coordinan el dominio (p. ej. ValidateAndPersistConsultation)
├── infrastructure/   Implementaciones de los puertos: SQLite, cliente de IA, BLE, sincronización
└── presentation/     Pantallas y componentes propios del contexto
```

**Regla de dependencias**

```
presentation ──▶ application ──▶ domain ◀── infrastructure
```

- `domain` no depende de React Native, Expo ni de ninguna librería externa.
- `infrastructure` implementa las interfaces que define `domain` (inversión de dependencias).
- Los componentes visuales reutilizables viven en `src/shared/ui` (Atomic Design), no dentro de un contexto.

---

## 5. Reglas de negocio

| Código    | Invariante                                                                                        | Contexto         |
| --------- | ------------------------------------------------------------------------------------------------- | ---------------- |
| **RN-01** | Ninguna consulta estructurada por la IA se guarda sin confirmación explícita del médico           | Atención Clínica |
| **RN-02** | Fuera del rango 2,0–8,0 °C hay alerta crítica y se bloquea el uso de biológicos del compartimento | Cadena de Frío   |
| **RN-03** | El guardado se bloquea si las alergias no se verificaron de forma explícita                       | Atención Clínica |
| **RN-04** | Ningún flujo crítico depende de una respuesta HTTP para ejecutarse                                | Transversal      |
| **RN-05** | Entre 7,0 y 7,9 °C se activa un estado preventivo de revisión inmediata                           | Cadena de Frío   |
| **RN-06** | Con batería del sensor menor al 20 % se muestra una advertencia persistente                       | Cadena de Frío   |

Los umbrales están en `src/contexts/cold-chain/domain/index.ts` (`COLD_CHAIN_THRESHOLDS`). Cuando una regla no se cumple, el dominio lanza `DomainError` (`src/shared/kernel`) con el código de la regla.

---

## 6. Navegación

Implementada con **React Navigation 7** en `src/app/navigation/`:

```
Stack raíz
├── Splash
├── Login
├── Main  (pestañas inferiores)
│   ├── Kinti      → clinical-care/presentation/KintiScreen
│   ├── Resumen    → clinical-care/presentation/SummaryScreen
│   └── Frío       → cold-chain/presentation/ColdChainScreen
└── Configuración (⚙️ desde la cabecera)
```

Las pantallas viven dentro de su contexto. La navegación solo las conecta, así la organización por contextos se mantiene.

---

## 7. Decisiones de arquitectura (ADR)

| ADR        | Decisión                                                                  | Estado          |
| ---------- | ------------------------------------------------------------------------- | --------------- |
| ADR-01     | Manejo de estado global (Zustand · Redux Toolkit · React Context)         | ⏳ Pendiente    |
| **ADR-02** | **Navegación con React Navigation** (en lugar de Expo Router)             | ✅ **Decidido** |
| ADR-03     | Estrategia de mocks / APIs (adaptadores mock que implementan los puertos) | ⏳ Pendiente    |
| ADR-04     | Persistencia offline-first: SQLite local + cola de sincronización         | 🔵 Propuesto    |
| ADR-05     | Modo de ejecución de Gemini: nube con cola · en el dispositivo · híbrido  | ⏳ Pendiente    |

### ADR-02 · React Navigation

- **Contexto:** la app tiene 3 pestañas, una pantalla de configuración y hojas modales (validación, alerta térmica). El código se organiza por contextos delimitados.
- **Decisión:** usar **React Navigation** (`bottom-tabs` + `native-stack`).
- **Motivos:**
  1. Las pantallas pueden vivir dentro de su contexto (`presentation/`). Expo Router obligaría a ubicarlas en `app/`, lo que rompe la organización DDD.
  2. Es la librería que el equipo usa en la asignatura.
  3. Cubre pestañas, stack y modales sin configuración extra.
- **Consecuencias:** las rutas se tipan a mano en `src/app/navigation/types.ts` y los enlaces profundos (_deep links_) se configuran manualmente si se necesitan.

---

## 8. Sistema de diseño en código

- **Tokens** (`src/shared/theme`): paleta v4 (Verde Bosque `#0B4C3E`, Verde VITALIA `#00A878`, Azul selección `#1565C0`, Rojo crítico `#D92D20`, Bosque Nocturno `#071A16`…), tipografía y espaciados. `useAppTheme()` entrega el tema claro u oscuro según el sistema.
- **Componentes** (`src/shared/ui`): Atomic Design en `atoms`, `molecules`, `organisms` y `templates`.
- **Regla de color:** el rojo se usa solo para Stop (■) y alertas críticas; el tricolor de Ecuador solo como acento del borde inferior.

Referencia visual: [sistema de diseño en FigJam](https://www.figma.com/board/lALszGYg20pGfiIRWjwbRl/VITALIA-%E2%80%93-Sistema-de-Dise%C3%B1o-y-Prototipo--Light---Dark-Mode-?node-id=82-2).
