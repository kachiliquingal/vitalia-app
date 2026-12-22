# App móvil

App de VITALIA+ para el médico, en **React Native + Expo SDK 58 + TypeScript**. Dueño: Jessiel.

> La estructura actual de `src/` es la base heredada del primer prototipo. Se reorganiza en FRT-01 según el diseño de 22 pantallas y el Documento de Contexto v2.

## Comandos

```bash
npx expo start      # servidor de desarrollo; escanea el QR con Expo Go
npm run lint        # ESLint, incluidos los límites de arquitectura
npm run typecheck   # TypeScript
```

Agrega dependencias con `npx expo install <paquete>` desde esta carpeta.

## Límites de arquitectura

`eslint-plugin-boundaries` (configurado en `eslint.config.js`) impide que un contexto importe a otro y que el dominio importe capas externas. Las reglas se ajustan cuando cambie la estructura de carpetas.
