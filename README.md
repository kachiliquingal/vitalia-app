<p align="center">
  <img src="docs/images/logo-vitalia.png" width="360" alt="Logotipo de VITALIA+: cruz médica con pulso cardíaco y colibrí" />
</p>

<h1 align="center">VITALIA+</h1>

<p align="center">
  <strong>Asistente clínico por voz para la atención rural en el Ecuador:<br/>
  Kinti escucha la consulta, interpreta Kichwa ⇄ Español y prepara el resumen para que el médico lo valide.</strong>
</p>

<p align="center">
  <em>«Tú conecta, Kinti documenta.»</em>
</p>

<p align="center">
  <a href="https://expo.dev"><img src="https://img.shields.io/badge/Expo-SDK_58-000020?style=for-the-badge&logo=expo&logoColor=white" alt="Expo SDK 58" /></a>
  <a href="https://www.typescriptlang.org"><img src="https://img.shields.io/badge/TypeScript-6.0-3178C6?style=for-the-badge&logo=typescript&logoColor=white" alt="TypeScript 6.0" /></a>
  <a href="https://fastapi.tiangolo.com"><img src="https://img.shields.io/badge/FastAPI-Python_3.12-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI con Python 3.12" /></a>
  <a href="https://supabase.com"><img src="https://img.shields.io/badge/Supabase-Postgres-3FCF8E?style=for-the-badge&logo=supabase&logoColor=white" alt="Supabase" /></a>
  <a href="https://turborepo.com"><img src="https://img.shields.io/badge/Turborepo-monorepo-EF4444?style=for-the-badge&logo=turborepo&logoColor=white" alt="Turborepo" /></a>
</p>
<p align="center">
  <a href="https://github.com/kachiliquingal/vitalia-app/actions/workflows/ci.yml"><img src="https://github.com/kachiliquingal/vitalia-app/actions/workflows/ci.yml/badge.svg" alt="Estado del CI" /></a>
  <a href="https://www.conventionalcommits.org/es/v1.0.0/"><img src="https://img.shields.io/badge/Conventional_Commits-1.0.0-FE5196?style=flat&logo=conventionalcommits&logoColor=white" alt="Conventional Commits" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/Licencia-MIT-0ea5e9?style=flat" alt="Licencia MIT" /></a>
</p>

---

> [!NOTE]
> **Estado del repositorio.** Monorepo con la estructura base (versión `0.1.0`): la app móvil, core-api, el servicio de IA y el simulador IoT, cada uno con su carpeta, pruebas y CI. Las funcionalidades se implementan en las tareas de Jira hasta la demo del **4 de enero de 2027**.

## Contenido

1. [Problema y propuesta](#1-problema-y-propuesta)
2. [Equipo](#2-equipo)
3. [Stack tecnológico](#3-stack-tecnológico)
4. [Estructura del monorepo](#4-estructura-del-monorepo)
5. [Arquitectura y DDD](#5-arquitectura-y-ddd)
6. [Desarrollo local](#6-desarrollo-local)
7. [Flujo de trabajo](#7-flujo-de-trabajo)
8. [Herramientas del equipo](#8-herramientas-del-equipo)
9. [Licencia](#9-licencia)

---

## 1. Problema y propuesta

### El problema

En la atención primaria rural, el médico dedica **8 a 10 minutos** de cada consulta a registrar datos a mano, y muchas veces atiende a pacientes que hablan Kichwa sin un intérprete.

### La propuesta

**VITALIA+** acompaña al médico durante la consulta:

| Capacidad                        | Cómo ayuda                                                                                                                       |
| -------------------------------- | -------------------------------------------------------------------------------------------------------------------------------- |
| 🐦 **Kinti, intérprete por voz** | Interpreta Kichwa ⇄ Español en ambos sentidos, de forma gratuita, tras una pausa de silencio configurable (2, 3 o 5 s).          |
| 📝 **Resumen clínico 80/20**     | Al terminar, conversa con el médico por voz y prepara un borrador. **La IA nunca diagnostica ni receta sola: el médico valida.** |
| 💊 **Receta por voz**            | Escrita o dictada. Al guardarla, Kinti la explica en voz alta en el idioma del paciente.                                         |
| 🌡️ **Signos vitales**            | Lecturas de temperatura, SpO₂ y presión desde sensores **simulados** en esta fase, con ingreso manual de respaldo.               |
| 🔒 **Datos protegidos**          | Consentimiento de audio obligatorio (LOPDP); el audio no se guarda, solo el texto validado.                                      |

La meta es reducir **hasta un 60 %** el tiempo de registro. La app funciona **en línea** con Supabase; un respaldo local y los sensores Bluetooth reales quedan para una etapa siguiente.

---

## 2. Equipo

**Grupo 9** · Programación para Dispositivos Móviles · Paralelo SI10-001 · Universidad Central del Ecuador.

| Integrante             | GitHub                                               | Responsabilidad principal                         |
| ---------------------- | ---------------------------------------------------- | ------------------------------------------------- |
| **Jessiel Chasiguano** | [@JessielCH](https://github.com/JessielCH)           | Líder de grupo · App móvil (front) · Diseño UI/UX |
| **Kleber Chiliquinga** | [@kachiliquingal](https://github.com/kachiliquingal) | IoT simulado · Repositorio, CI/CD y QA            |
| **Liz Pillajo**        | [@LizPillajo](https://github.com/LizPillajo)         | Backend (core-api) y base de datos en Supabase    |
| **Alex Tituaña**       | [@aatituanau](https://github.com/aatituanau)         | Servicio de IA: voz, traducción Kichwa y resumen  |

El detalle de tareas está en el [tablero de Jira](https://uce-team-moviles.atlassian.net/jira/software/projects/PF/boards).

---

## 3. Stack tecnológico

| Pieza                   | Tecnología                                                          |
| ----------------------- | ------------------------------------------------------------------- |
| App móvil               | React Native 0.88 · **Expo SDK 58** · TypeScript 6                  |
| core-api                | **Python 3.12 + FastAPI** · DDD y arquitectura hexagonal            |
| Servicio de IA          | Python + FastAPI · Faster-Whisper, NLLB-200, MMS-TTS y Gemini       |
| Base de datos           | **Supabase** (Postgres, Auth y Realtime) · migraciones con su CLI   |
| Audio temporal          | **Redis** sin persistencia: el audio se borra al generar el resumen |
| Simulador IoT           | Python · envía lecturas a core-api                                  |
| Monorepo                | **Turborepo** + workspaces de npm · `uv` para Python                |
| Ejecución local         | **Docker Compose**                                                  |
| Calidad                 | ESLint · Prettier · ruff · pytest · commitlint + husky              |
| Límites de arquitectura | **import-linter** (core-api) · **eslint-plugin-boundaries** (app)   |
| CI                      | GitHub Actions                                                      |

---

## 4. Estructura del monorepo

```text
vitalia-app/
├── apps/
│   └── mobile/                 App Expo para el médico (Jessiel)
├── services/
│   ├── core-api/               Dominio y API, un paquete por contexto (Liz)
│   └── ai/                     Voz, traducción, resumen y voz al paciente (Alex)
├── tools/
│   └── iot-sim/                Simulador de sensores médicos (Kleber)
├── packages/
│   └── contracts/              OpenAPI y tipos TypeScript generados
├── supabase/                   Migraciones y seed (CLI de Supabase)
├── docs/
│   ├── adr/                    Decisiones de arquitectura
│   ├── ddd/                    Contextos, lenguaje ubicuo y reglas
│   ├── modelo-datos/           Diagrama ER y diccionario de datos
│   └── images/                 Logotipo y diagramas
├── .github/                    CI, plantilla de PR y CODEOWNERS
├── docker-compose.yml          Redis, core-api, ai e iot-sim
├── turbo.json                  Tareas del monorepo
└── Makefile                    Atajos para quien tenga make
```

Cada carpeta tiene su propio `README.md` con sus comandos.

---

## 5. Arquitectura y DDD

El backend sigue **Domain-Driven Design** con **arquitectura hexagonal**: el dominio no conoce la infraestructura, y entre ambos van los casos de uso.

<p align="center">
  <img src="docs/images/arquitectura-ddd-hexagonal.png" width="900" alt="Izquierda: los cinco contextos delimitados de VITALIA+ (Atención Clínica como principal; Asistencia Kinti y Pacientes y Agenda de soporte; Signos Vitales y Cuenta y Plan genéricos) con el lenguaje ubicuo. Derecha: arquitectura hexagonal con la app y los sensores simulados como entradas, y el motor de IA y la persistencia en Supabase y Redis como salidas." />
</p>

### Contextos delimitados

| Contexto               | Tipo      | Responsabilidad                                                           | Dueño      |
| ---------------------- | --------- | ------------------------------------------------------------------------- | ---------- |
| **Atención Clínica**   | Principal | Consulta, validación médica, resumen, diagnóstico, tratamiento y guardado | Liz        |
| **Pacientes y Agenda** | Soporte   | Paciente, alergias, Consentimiento de Audio, agenda del día y expediente  | Liz        |
| **Asistencia Kinti**   | Soporte   | Escucha, interpretación, dictado, diálogo de cierre y Audio Temporal      | Alex y Liz |
| **Signos Vitales**     | Genérico  | Lecturas, rangos, alertas y validación del médico                         | Kleber     |
| **Cuenta y Plan**      | Genérico  | Perfil profesional, Cuota Diaria, bloqueo y plan                          | Liz        |

### Límites verificados en el CI

Los límites no se quedan en el papel: el CI de cada pull request los revisa.

- **core-api:** `import-linter` comprueba que las capas solo importen hacia abajo, que los dominios de los contextos no se importen entre sí y que el dominio no use frameworks.
- **App móvil:** `eslint-plugin-boundaries` impide importar entre contextos o desde el dominio hacia capas externas.

Más detalle en **[ARCHITECTURE.md](ARCHITECTURE.md)** y en las [decisiones de arquitectura](docs/adr/README.md).

---

## 6. Desarrollo local

### Requisitos

| Herramienta                                                       | Para qué                           |
| ----------------------------------------------------------------- | ---------------------------------- |
| [Node.js](https://nodejs.org) **22 LTS** (ver `.nvmrc`)           | Monorepo, app móvil y herramientas |
| [uv](https://docs.astral.sh/uv/getting-started/installation/)     | Servicios Python                   |
| [Docker Desktop](https://www.docker.com/products/docker-desktop/) | Redis, servicios y Supabase local  |
| **Expo Go** para SDK 58                                           | Probar la app en el celular        |

Instalar `uv` en Windows (PowerShell): `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"`

> [!TIP]
> En Windows, clona el repositorio en una ruta corta (por ejemplo `D:\Proyectos\vitalia-app`) y activa rutas largas en Git con `git config --global core.longpaths true`. Algunas carpetas de `node_modules` superan el límite de 260 caracteres.

### Primera vez

```bash
git clone https://github.com/kachiliquingal/vitalia-app.git
cd vitalia-app
npm install                          # todo el monorepo; activa la validación de commits
cd services/core-api && uv sync      # repite en services/ai y tools/iot-sim si trabajas ahí
```

### Comandos del día a día

| Comando               | Qué hace                                                        |
| --------------------- | --------------------------------------------------------------- |
| `npm run docker:up`   | Levanta Redis, core-api (`:8000`) y ai (`:8001`) en Docker      |
| `npm run docker:down` | Detiene los contenedores                                        |
| `npm run docker:iot`  | Arranca el simulador IoT                                        |
| `npm run db:start`    | Levanta Supabase local (Postgres, Auth, Realtime y Studio)      |
| `npm run db:reset`    | Aplica las migraciones y el seed desde cero                     |
| `npm run lint`        | Lint de todo el monorepo, incluidos los límites de arquitectura |
| `npm test`            | Pruebas de todo el monorepo                                     |
| `npm run check`       | Lint, tipos, pruebas y formato: **ejecútalo antes de cada PR**  |

Para trabajar en una sola parte: `npx turbo run lint test --filter=@vitalia/core-api` (o `@vitalia/mobile`, `@vitalia/ai`, `@vitalia/iot-sim`).

### App móvil

```bash
cd apps/mobile
npx expo start
```

Escanea el código QR con **Expo Go**. El celular y la computadora deben estar en la misma red Wi-Fi.

---

## 7. Flujo de trabajo

1. Crea tu tarea dentro de tu épica en Jira y muévela a **En curso (DEV)**.
2. Crea una rama desde `main`: `tipo/PF-XX-descripcion-corta`.
3. Haz commits pequeños con el formato `tipo(alcance): descripción (PF-XX)`.
4. Ejecuta `npm run check` y abre un pull request hacia `main`.
5. El CI debe quedar en verde y alguien del equipo revisa antes de integrar.

La clave de la tarea en ramas, commits y pull requests hace que aparezcan solos en Jira.

Guía completa: **[CONTRIBUTING.md](CONTRIBUTING.md)**.

---

## 8. Herramientas del equipo

| Herramienta    | Uso                                                   | Enlace                                                                             |
| -------------- | ----------------------------------------------------- | ---------------------------------------------------------------------------------- |
| **Jira**       | Épicas, tareas y daily del proyecto **VITAL IA (PF)** | [Tablero](https://uce-team-moviles.atlassian.net/jira/software/projects/PF/boards) |
| **Confluence** | Documentación del negocio, DDD, diseño y arquitectura | [Espacio Vital IA](https://uce-team-moviles.atlassian.net/wiki/spaces/VI/overview) |
| **Figma**      | Diseño de las pantallas y prototipo                   | Enlace en Confluence                                                               |
| **GitHub**     | Código, pull requests y CI                            | [Repositorio](https://github.com/kachiliquingal/vitalia-app)                       |

---

## 9. Licencia

Distribuido bajo la licencia **[MIT](LICENSE)** © 2026 Grupo 9 · VITALIA+.

Consulta también el [Código de conducta](CODE_OF_CONDUCT.md) y la [Política de seguridad](SECURITY.md).
