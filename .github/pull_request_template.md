## Tarea de Jira

PF-XX · <!-- enlace a la tarea -->

## ¿Qué cambia?

<!-- Describe brevemente el cambio y por qué es necesario. -->

## Tipo de cambio

- [ ] `feat` · Nueva funcionalidad
- [ ] `fix` · Corrección de error
- [ ] `docs` · Documentación
- [ ] `refactor` · Cambio interno sin nueva funcionalidad
- [ ] `test` · Pruebas
- [ ] `chore` / `build` / `ci` · Mantenimiento o configuración

## Parte del monorepo

- [ ] App móvil (`apps/mobile`)
- [ ] core-api (`services/core-api`)
- [ ] Servicio de IA (`services/ai`)
- [ ] Simulador IoT (`tools/iot-sim`)
- [ ] Base de datos (`supabase`)
- [ ] Contrato de la API (`packages/contracts`)
- [ ] Repositorio, CI o Docker

## Contexto delimitado (si aplica)

- [ ] Atención Clínica
- [ ] Pacientes y Agenda
- [ ] Asistencia Kinti
- [ ] Signos Vitales
- [ ] Cuenta y Plan

## Capturas (si cambia la interfaz)

| Modo claro       | Modo oscuro      |
| ---------------- | ---------------- |
| <!-- captura --> | <!-- captura --> |

## Lista de revisión

- [ ] El título del PR sigue el formato `tipo(alcance): descripción (PF-XX)`.
- [ ] `npm run check` pasa sin errores (lint, tipos, pruebas y formato).
- [ ] El CI está en verde, incluidos los límites de arquitectura.
- [ ] Si cambia la app, se abrió en Expo Go y se probó la funcionalidad.
- [ ] La lógica de negocio está en el dominio de su contexto, no en pantallas ni rutas.
- [ ] Se usan los tokens del tema (`useAppTheme()`), sin colores escritos a mano.
- [ ] No se suben claves ni archivos `.env`.
- [ ] Se actualizó la documentación si era necesario.
