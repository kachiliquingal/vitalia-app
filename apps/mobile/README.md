# App móvil

App de VITALIA+ para el Médico, en **React Native + Expo SDK 58 + TypeScript**. Dueño: Jessiel (`@JessielCH`).

## Estructura (`src/`)

Organizada por los **5 contextos delimitados** (DDD) y arquitectura hexagonal (`domain`, `application`, `infrastructure`, `presentation`):

- `src/app/`: navegación raíz (`RootNavigator`, `MainTabs`: **Agenda · Kinti · Ajustes**) y pantalla transversal `SinConexionScreen` (`22`).
- `src/contexts/cuenta-plan/`: pantallas `01`–`05`, `21` y `Modal A` (`PlanYBloqueoModal`).
- `src/contexts/pacientes-agenda/`: pantallas `06`–`09` (Agenda, registro con Consentimiento de Audio y Expediente HC).
- `src/contexts/signos-vitales/`: pantallas `10` y `15` (sensores médicos y registro manual de Lecturas de Signos).
- `src/contexts/asistencia-kinti/`: pantallas `11`–`14` y `16` (Kinti en reposo, Modos de Consulta, Turnos y Diálogo de Cierre).
- `src/contexts/atencion-clinica/`: pantallas `17`–`20` y Modales `B` y `C` (Resumen Clínico, Receta, Entrega Hablada y cierre).
- `src/shared/`: `kernel/`, `navigation/` (tipos de rutas), `theme/` (`useAppTheme()`) y `ui/` (componentes reutilizables).

## Comandos

```bash
npx expo start      # servidor de desarrollo; escanea el QR con Expo Go
npm run lint        # ESLint, incluidos los límites de arquitectura
npm run typecheck   # TypeScript
```

Agrega dependencias con `npx expo install <paquete>` desde esta carpeta.

## Límites de arquitectura

`eslint-plugin-boundaries` (configurado en `eslint.config.js`) valida que solo existan los 5 contextos oficiales, impide que un contexto importe a otro y prohíbe que `domain/` importe capas externas.
