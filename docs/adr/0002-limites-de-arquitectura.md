# ADR-0002 · Límites de arquitectura verificados en el CI

- **Estado:** Aceptada
- **Fecha:** 2026-12-22
- **Responsable:** Kléber Chiliquinga
- **Tarea de Jira:** PF-20

## Contexto

El equipo aprobó DDD con cinco contextos delimitados y arquitectura hexagonal. Escritos solo en un documento, esos límites se rompen sin que nadie lo note. Jessiel pidió que el CI verifique que se cumplen.

## Decisión

- **core-api (Python):** `import-linter`, con cuatro contratos en `pyproject.toml`: capas hexagonales dentro de cada contexto, dominios independientes entre contextos, dominio sin frameworks y `compartido` sin dependencias hacia los contextos.
- **App móvil (TypeScript):** `eslint-plugin-boundaries`, con reglas que impiden importar entre contextos o desde el dominio hacia capas externas. Las reglas finales las define Jessiel en FRT-01.
- Ambos se ejecutan en el CI de cada pull request.

## Consecuencias

- Un import prohibido hace fallar el CI e indica el archivo y la línea.
- Estas herramientas revisan dependencias, no el lenguaje ubicuo ni las reglas de negocio: eso se cubre con pruebas del dominio y con la revisión de cada pull request.
