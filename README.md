<p align="center">
  <img src="docs/images/logo-vitalia.png" width="360" alt="Logotipo de VITALIA+: cruz médica con pulso cardíaco y colibrí" />
</p>

<h1 align="center">VITALIA+ · App móvil</h1>

<p align="center">
  <strong>Asistente clínico rural offline-first para brigadas de salud del Ecuador:<br/>
  escucha activa de la consulta con Kinti, interpretación Kichwa ⇄ Español y monitoreo de cadena de frío con sensores ESP32.</strong>
</p>

<p align="center">
  <a href="https://expo.dev"><img src="https://img.shields.io/badge/Expo-SDK_58-000020?style=for-the-badge&logo=expo&logoColor=white" alt="Expo SDK 58" /></a>
  <a href="https://reactnative.dev"><img src="https://img.shields.io/badge/React_Native-0.88-61DAFB?style=for-the-badge&logo=react&logoColor=black" alt="React Native 0.88" /></a>
  <a href="https://www.typescriptlang.org"><img src="https://img.shields.io/badge/TypeScript-6.0-3178C6?style=for-the-badge&logo=typescript&logoColor=white" alt="TypeScript 6.0" /></a>
  <a href="https://reactnavigation.org"><img src="https://img.shields.io/badge/React_Navigation-7-6B52AE?style=for-the-badge&logo=react&logoColor=white" alt="React Navigation 7" /></a>
  <a href="https://ai.google.dev"><img src="https://img.shields.io/badge/IA-Gemini_(planificado)-4E80EE?style=for-the-badge&logo=google&logoColor=white" alt="Gemini (planificado)" /></a>
</p>
<p align="center">
  <a href="https://www.conventionalcommits.org/es/v1.0.0/"><img src="https://img.shields.io/badge/Conventional_Commits-1.0.0-FE5196?style=for-the-badge&logo=conventionalcommits&logoColor=white" alt="Conventional Commits" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/Licencia-MIT-0ea5e9?style=for-the-badge" alt="Licencia MIT" /></a>
</p>

---

> [!NOTE]
> **Alcance del repositorio.** Este repositorio contiene la **aplicación móvil** de VITALIA+, desarrollada con **React Native, Expo y TypeScript**. Su estado actual es la **estructura base** (versión `0.1.0`): navegación completa entre pantallas, sistema de temas claro/oscuro y el modelo de dominio organizado por contextos delimitados (DDD). Las funcionalidades se implementan en las siguientes tareas del proyecto en Jira.

## Contenido

1. [Problema y propuesta de valor](#1-problema-y-propuesta-de-valor)
2. [Funcionalidades](#2-funcionalidades)
3. [Equipo](#3-equipo)
4. [Stack tecnológico](#4-stack-tecnológico)
5. [Arquitectura y metodología DDD](#5-arquitectura-y-metodología-ddd)
6. [Diseño UI/UX](#6-diseño-uiux)
7. [Herramientas colaborativas](#7-herramientas-colaborativas)
8. [Estructura del repositorio](#8-estructura-del-repositorio)
9. [Guía de desarrollo local](#9-guía-de-desarrollo-local)
10. [Flujo de trabajo con Git](#10-flujo-de-trabajo-con-git)
11. [Licencia](#11-licencia)

---

## 1. Problema y propuesta de valor

### El problema

La atención primaria rural en el Ecuador opera en comunidades dispersas, **sin conectividad o con conexión inestable**. Las brigadas médicas enfrentan:

- **Registros clínicos manuales** que retrasan la consulta y se pierden o duplican.
- **Barreras lingüísticas y culturales** entre el personal de salud y pacientes que hablan Kichwa u otras lenguas originarias, o que no saben leer ni escribir.
- **Pérdida de vacunas y medicamentos** por fallas en la cadena de frío durante los traslados.

### La propuesta

**VITALIA+** acompaña a la brigada durante la atención, incluso sin internet:

| Capacidad                              | Cómo ayuda                                                                                                                                                                                                  |
| -------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 🐦 **Kinti, asistente de consulta**    | Escucha la conversación médico–paciente y estructura motivo, síntomas, alergias y posible diagnóstico, para que el profesional atienda sin distraerse anotando. **La IA asiste; el médico siempre valida.** |
| 🗣️ **Interpretación clínica asistida** | Traducción por voz Kichwa ⇄ Español durante la consulta.                                                                                                                                                    |
| ❄️ **Cadena de frío**                  | Monitoreo de temperatura con sensores ESP32 por BLE / Wi-Fi local y alertas antes de que un insumo se deteriore.                                                                                            |
| 📴 **Offline-first**                   | Todo funciona sin conexión; los datos se sincronizan cuando hay señal.                                                                                                                                      |

La documentación completa del negocio está en Confluence: [1. Contexto, Problema y Negocio](https://uce-team-moviles.atlassian.net/wiki/spaces/VI/pages/3833858).

---

## 2. Funcionalidades

Arquitectura de información **v4**: Splash → Login → **3 pestañas** + Configuración.

| Pantalla      | Descripción                                                                            | Contexto (DDD)                                | Estado                                       |
| ------------- | -------------------------------------------------------------------------------------- | --------------------------------------------- | -------------------------------------------- |
| Splash        | Bienvenida de Kinti y carga inicial                                                    | Aplicación                                    | ✅ Base                                      |
| Login         | Usuario, contraseña y acceso con Google                                                | Aplicación                                    | 🚧 Navegación lista, autenticación pendiente |
| **Kinti**     | Escucha + Kichwa: Kinti en reposo / escuchando, transcripción y chat de validación     | Atención Clínica + Comunicación Intercultural | 🚧 En construcción                           |
| **Resumen**   | 4 tarjetas: motivo, síntomas, alergias y posible diagnóstico; confirmar y guardar      | Atención Clínica                              | 🚧 En construcción                           |
| **Frío**      | Preparar cadena de frío (selección de insumos) y monitoreo térmico en vivo con alertas | Cadena de Frío                                | 🚧 En construcción                           |
| Configuración | Perfil, apariencia (claro / oscuro), idioma y cierre de sesión                         | Aplicación                                    | 🚧 En construcción                           |

---

## 3. Equipo

**Grupo 9** · Programación para Dispositivos Móviles · Paralelo SI10-001 · Universidad Central del Ecuador.

| Integrante             | GitHub                                               | Responsabilidad principal                                      |
| ---------------------- | ---------------------------------------------------- | -------------------------------------------------------------- |
| **Jessiel Chasiguano** | [@JessielCH](https://github.com/JessielCH)           | Gestión del backlog · Diseño UI/UX y prototipo en Figma        |
| **Kleber Chiliquinga** | [@kachiliquingal](https://github.com/kachiliquingal) | DevOps y repositorio · Documentación de diseño y arquitectura  |
| **Liz Pillajo**        | [@LizPillajo](https://github.com/LizPillajo)         | Dominio y metodología DDD · Documentación del negocio          |
| **Alex Tituaña**       | [@aatituanau](https://github.com/aatituanau)         | Identidad visual (logo y avatares de Kinti) · Actas del equipo |

El detalle de tareas y responsables está en el [tablero de Jira](https://uce-team-moviles.atlassian.net/jira/software/projects/PF/boards).

---

## 4. Stack tecnológico

| Capa                      | Tecnología                                                                                                        | Estado         |
| ------------------------- | ----------------------------------------------------------------------------------------------------------------- | -------------- |
| Framework móvil           | React Native 0.88 · **Expo SDK 58**                                                                               | ✅ Configurado |
| Lenguaje                  | **TypeScript 6** (modo estricto)                                                                                  | ✅ Configurado |
| Navegación                | **React Navigation 7** (pestañas inferiores + stack) · [ADR-02](ARCHITECTURE.md#7-decisiones-de-arquitectura-adr) | ✅ Configurado |
| Íconos                    | Lucide (`lucide-react-native`) + `react-native-svg`                                                               | ✅ Configurado |
| Tema                      | Tokens claro / oscuro del sistema de diseño v4                                                                    | ✅ Configurado |
| Calidad de código         | ESLint (`eslint-config-expo`) · Prettier · commitlint + husky                                                     | ✅ Configurado |
| Persistencia local        | SQLite + cola de sincronización (ADR-04)                                                                          | 🔵 Propuesto   |
| Inteligencia artificial   | Google Gemini (modo de ejecución en ADR-05)                                                                       | 🔵 Planificado |
| IoT                       | Sensores ESP32 por BLE / Wi-Fi local                                                                              | 🔵 Planificado |
| Backend de sincronización | Por definir                                                                                                       | ⏳ Pendiente   |

---

## 5. Arquitectura y metodología DDD

El proyecto se diseña con **Domain-Driven Design (DDD)**: el código se organiza por **contextos delimitados** (_bounded contexts_) y usa el **lenguaje ubicuo** del equipo. Cada contexto separa sus capas `domain`, `application`, `infrastructure` y `presentation`.

<p align="center">
  <img src="docs/images/arquitectura-sistema.png" width="900" alt="Diagrama de arquitectura offline-first de VITALIA+: capa de presentación, contextos delimitados, adaptadores de infraestructura y servicios externos" />
</p>

### Contextos delimitados

| Contexto                             | Tipo       | Responsabilidad                                                    | Carpeta                                    |
| ------------------------------------ | ---------- | ------------------------------------------------------------------ | ------------------------------------------ |
| Atención Clínica Rural               | Core       | Interacción asistencial y registro clínico local                   | `src/contexts/clinical-care`               |
| Comunicación Intercultural Asistida  | Core       | Comprensión entre profesional y paciente en contextos multilingües | `src/contexts/intercultural-communication` |
| Monitoreo de Cadena de Frío          | Core       | Vigilancia térmica de biológicos y alertas                         | `src/contexts/cold-chain`                  |
| Sincronización Offline-First         | Supporting | Persistencia local y sincronización diferida                       | `src/contexts/offline-sync`                |
| Gestión Institucional y Trazabilidad | Supporting | Visibilidad agregada para supervisión                              | `src/contexts/institutional-traceability`  |

### Lenguaje ubicuo (extracto)

| Término                             | Significado                                                             |
| ----------------------------------- | ----------------------------------------------------------------------- |
| **Brigada médica**                  | Jornada itinerante de atención en territorio rural                      |
| **Paciente comunitario**            | Persona atendida por la brigada en su comunidad                         |
| **Atención**                        | Interacción clínica registrada entre profesional y paciente             |
| **Consulta offline**                | Registro o revisión que no depende de internet                          |
| **Interpretación clínica asistida** | Apoyo digital para comprender otra lengua; no es diagnóstico automático |
| **Alerta térmica**                  | Notificación cuando una lectura supera un umbral de riesgo              |
| **Sincronización**                  | Envío posterior de datos locales; nunca un requisito para operar        |

> El modelo completo (subdominios, reglas de negocio RN-01 a RN-06, agregados y decisiones de arquitectura) está en **[ARCHITECTURE.md](ARCHITECTURE.md)** y en Confluence: [2. Metodología DDD](https://uce-team-moviles.atlassian.net/wiki/spaces/VI/pages/3801090) · [4.1 Arquitectura del sistema](https://uce-team-moviles.atlassian.net/wiki/spaces/VI/pages/3833896).

---

## 6. Diseño UI/UX

Sistema de diseño **v4 · Kinti · Ecuador**: paleta Blanco · Verde · Azul (rojo solo para alertas), acento tricolor de Ecuador en el borde inferior, iconografía Lucide y Atomic Design en modo claro y oscuro.

**Modo claro**
<p align="center">
  <img src="docs/images/pantallas-modo-claro.jpg" width="900" alt="Las 9 pantallas de VITALIA+ en modo claro: splash, login, Kinti en reposo, Kinti escuchando, chat de validación, resumen, preparar cadena de frío, monitoreo térmico y configuración" />
</p>

**Modo oscuro**
<p align="center">
  <img src="docs/images/pantallas-modo-oscuro.jpg" width="900" alt="Las 9 pantallas de VITALIA+ en modo oscuro" />
</p>

<details>
<summary><strong>Arquitectura de información y flujos de navegación v4</strong></summary>
<br/>
<p align="center">
  <img src="docs/images/arquitectura-informacion.png" width="900" alt="Arquitectura de información v4: Splash, Login, app principal con 3 pestañas (Kinti, Resumen, Cadena de frío) y Configuración" />
</p>
<p align="center">
  <img src="docs/images/flujos-navegacion.png" width="900" alt="Flujo A: consulta con Kinti y chat de validación. Flujo B: preparación y monitoreo de la cadena de frío" />
</p>
</details>

- **Prototipo interactivo:** [Figma Design](https://www.figma.com/design/NyAOBh4OKp3TFtsRziM0rb/VITALIA-%E2%80%93-App-Prototipo-Interactivo--Light---Dark-?node-id=0-1)
- **Sistema de diseño (Atomic Design):** [FigJam Board](https://www.figma.com/board/lALszGYg20pGfiIRWjwbRl/VITALIA-%E2%80%93-Sistema-de-Dise%C3%B1o-y-Prototipo--Light---Dark-Mode-?node-id=82-2)

---

## 7. Herramientas colaborativas

| Herramienta                                                                           | Uso en el proyecto                                              | Enlace                                                                                                                                              |
| ------------------------------------------------------------------------------------- | --------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------- |
| <img src="https://cdn.simpleicons.org/jira/0052CC" width="16" /> **Jira**             | Backlog, tareas y seguimiento del proyecto **VITAL IA (PF)**    | [Tablero](https://uce-team-moviles.atlassian.net/jira/software/projects/PF/boards)                                                                  |
| <img src="https://cdn.simpleicons.org/confluence/172B4D" width="16" /> **Confluence** | Documentación: negocio, DDD, diseño y arquitectura              | [Espacio Vital IA](https://uce-team-moviles.atlassian.net/wiki/spaces/VI/overview)                                                                  |
| <img src="https://cdn.simpleicons.org/figma" width="16" /> **Figma**                  | Prototipo interactivo de la app (claro / oscuro)                | [Prototipo](https://www.figma.com/design/NyAOBh4OKp3TFtsRziM0rb/VITALIA-%E2%80%93-App-Prototipo-Interactivo--Light---Dark-?node-id=0-1)             |
| <img src="https://cdn.simpleicons.org/figma" width="16" /> **FigJam**                 | Sistema de diseño atómico, arquitectura de información y flujos | [Tablero](https://www.figma.com/board/lALszGYg20pGfiIRWjwbRl/VITALIA-%E2%80%93-Sistema-de-Dise%C3%B1o-y-Prototipo--Light---Dark-Mode-?node-id=82-2) |
| <img src="https://cdn.simpleicons.org/github/181717" width="16" /> **GitHub**         | Código fuente, ramas y pull requests                            | [Repositorio](https://github.com/kachiliquingal/vitalia-app)                                                                                        |

> Jira y Confluence requieren acceso del equipo. Los commits y ramas que incluyen la clave de la tarea (por ejemplo `PF-14`) aparecen automáticamente en Jira.

---

## 8. Estructura del repositorio

```text
vitalia-app/
├── .github/                        Plantilla de pull request
├── .husky/                         Ganchos de Git (validación de commits)
├── assets/                         Íconos y splash de la app
├── docs/images/                    Diseño, diagramas y logotipo
├── src/
│   ├── app/                        Aplicación: navegación y pantallas transversales
│   │   ├── navigation/             RootNavigator (stack) · MainTabs (3 pestañas)
│   │   └── screens/                Splash · Login · Configuración
│   ├── contexts/                   Un módulo por contexto delimitado (DDD)
│   │   ├── clinical-care/          Atención Clínica Rural (Core)
│   │   ├── intercultural-communication/  Comunicación Intercultural (Core)
│   │   ├── cold-chain/             Cadena de Frío (Core)
│   │   ├── offline-sync/           Sincronización Offline-First (Supporting)
│   │   └── institutional-traceability/   Trazabilidad (Supporting)
│   │       ├── domain/             Entidades, value objects, reglas y puertos
│   │       ├── application/        Casos de uso
│   │       ├── infrastructure/     Adaptadores: SQLite, IA, BLE, sincronización
│   │       └── presentation/       Pantallas y componentes del contexto
│   └── shared/
│       ├── kernel/                 Tipos comunes entre contextos
│       ├── theme/                  Tokens de color, tipografía y espaciado (claro / oscuro)
│       └── ui/                     Atomic Design: atoms · molecules · organisms · templates
├── App.tsx                         Punto de entrada de la app
├── ARCHITECTURE.md                 Arquitectura, DDD y decisiones (ADR)
├── CONTRIBUTING.md                 Guía de contribución: ramas, commits y PR
├── CODE_OF_CONDUCT.md · SECURITY.md · LICENSE
└── package.json                    Dependencias y scripts
```

Alias de importación disponibles: `@app/*`, `@contexts/*` y `@shared/*`.

---

## 9. Guía de desarrollo local

### Requisitos previos

| Herramienta                   | Versión                   | Notas                                                                                                                                        |
| ----------------------------- | ------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------- |
| [Node.js](https://nodejs.org) | **22 LTS** (ver `.nvmrc`) | Incluye npm                                                                                                                                  |
| [Git](https://git-scm.com)    | Reciente                  |                                                                                                                                              |
| **Expo Go**                   | Compatible con **SDK 58** | [Google Play](https://play.google.com/store/apps/details?id=host.exp.exponent) · [App Store](https://apps.apple.com/app/expo-go/id982107779) |
| Emulador (opcional)           | Android Studio o Xcode    | Solo si no usas un celular físico                                                                                                            |

### Instalación

```bash
# 1. Clonar el repositorio
git clone https://github.com/kachiliquingal/vitalia-app.git
cd vitalia-app

# 2. Instalar dependencias (también activa la validación de commits)
npm install

# 3. Iniciar el servidor de desarrollo
npx expo start
```

- **Android:** escanea el código QR desde la app **Expo Go**.
- **iOS:** escanea el código QR con la cámara y ábrelo en **Expo Go**.
- **Emulador:** presiona `a` (Android) o `i` (iOS) en la terminal.

> [!TIP]
> El celular y la computadora deben estar en la **misma red Wi-Fi**. Si no es posible, usa `npx expo start --tunnel`.

### Scripts disponibles

| Comando                           | Qué hace                                              |
| --------------------------------- | ----------------------------------------------------- |
| `npm start`                       | Inicia el servidor de desarrollo de Expo              |
| `npm run android` / `npm run ios` | Abre la app en el emulador correspondiente            |
| `npm run typecheck`               | Verifica los tipos de TypeScript                      |
| `npm run lint`                    | Revisa el código con ESLint                           |
| `npm run format`                  | Formatea el código con Prettier                       |
| `npm run check`                   | Ejecuta typecheck + lint + formato (antes de cada PR) |

### Agregar dependencias

Usa siempre `npx expo install <paquete>` en lugar de `npm install <paquete>`: instala la versión compatible con Expo SDK 58.

### Problemas frecuentes

| Problema                                               | Solución                                    |
| ------------------------------------------------------ | ------------------------------------------- |
| Expo Go dice que el proyecto es incompatible           | Actualiza Expo Go a la versión para SDK 58  |
| Cambios que no se reflejan o errores extraños de caché | `npx expo start -c` (limpia la caché)       |
| El celular no encuentra el servidor                    | Misma red Wi-Fi o `npx expo start --tunnel` |

---

## 10. Flujo de trabajo con Git

Usamos **Conventional Commits en español**: el tipo va en inglés y todo lo demás en español. Cada commit y cada rama incluyen la clave de la tarea de Jira.

```bash
# Rama
git checkout -b feat/PF-21-alerta-preventiva-cadena-frio

# Commit
git commit -m "feat(cold-chain): agregar alerta preventiva entre 7,0 y 7,9 °C (PF-21)"
```

- `main` es la rama principal; el trabajo se integra mediante **pull requests**.
- Los mensajes de commit se validan automáticamente con **commitlint**.

Guía completa de ramas, commits y pull requests: **[CONTRIBUTING.md](CONTRIBUTING.md)**.

---

## 11. Licencia

Distribuido bajo la licencia **[MIT](LICENSE)** © 2026 Grupo 9 · VITALIA+.

Consulta también el [Código de conducta](CODE_OF_CONDUCT.md) y la [Política de seguridad](SECURITY.md).
