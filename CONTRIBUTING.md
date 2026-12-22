# Guía de contribución

Gracias por aportar a VITALIA+. Esta guía explica cómo trabajamos con ramas, commits y pull requests para mantener el historial ordenado y conectado con Jira.

## Resumen rápido

1. Crea tu tarea dentro de tu épica en [Jira](https://uce-team-moviles.atlassian.net/jira/software/projects/PF/boards) y muévela a **En curso (DEV)**.
2. Crea una rama desde `main`: `tipo/PF-XX-descripcion-corta`.
3. Haz commits con el formato `tipo(alcance): descripción (PF-XX)`.
4. Ejecuta `npm run check` antes de subir.
5. Abre un pull request hacia `main` y pide revisión.
6. Cuando se apruebe y se integre, mueve la tarea a **En revisión (QA)** o **Listo**.

---

## 1. Ramas

**Formato:** `tipo/PF-XX-descripcion-corta`

- El **tipo** va en inglés (ver la tabla de tipos más abajo).
- La **descripción** va en español, en minúsculas, separada por guiones y **sin tildes ni ñ** (evita problemas en la terminal).
- Incluye la **clave de Jira**: así la rama aparece dentro de la tarea.

```
feat/PF-14-estructura-base
feat/PF-21-alerta-preventiva-cadena-frio
fix/PF-23-validacion-alergias
docs/PF-14-readme-y-guias
chore/PF-14-configurar-eslint
```

Siempre parte de `main` actualizada:

```bash
git checkout main
git pull
git checkout -b feat/PF-21-alerta-preventiva-cadena-frio
```

---

## 2. Commits · Conventional Commits en español

**Formato:** `tipo(alcance): descripción (PF-XX)`

| Parte           | Idioma               | Regla                                                                                                             |
| --------------- | -------------------- | ----------------------------------------------------------------------------------------------------------------- |
| **tipo**        | Inglés               | Uno de la tabla de tipos                                                                                          |
| **alcance**     | Nombre de la carpeta | Opcional. La parte afectada: `mobile`, `core-api`, `ai`, `iot-sim`, `supabase`, `signos-vitales`, `ci`, `readme`… |
| **descripción** | Español              | En infinitivo, en minúscula y sin punto final. Máximo 100 caracteres en total                                     |
| **(PF-XX)**     | —                    | Clave de la tarea de Jira al final                                                                                |

### Tipos

| Tipo       | Cuándo usarlo                                                |
| ---------- | ------------------------------------------------------------ |
| `feat`     | Nueva funcionalidad                                          |
| `fix`      | Corrección de un error                                       |
| `docs`     | Solo documentación                                           |
| `style`    | Formato o espacios, sin cambiar la lógica                    |
| `refactor` | Cambio interno sin agregar funcionalidad ni corregir errores |
| `perf`     | Mejora de rendimiento                                        |
| `test`     | Agregar o corregir pruebas                                   |
| `build`    | Dependencias o configuración de compilación                  |
| `ci`       | Integración continua                                         |
| `chore`    | Tareas de mantenimiento                                      |
| `revert`   | Revertir un commit anterior                                  |

### Ejemplos

```
feat(signos-vitales): agregar alerta de fiebre desde 38,0 °C (PF-21)
fix(core-api): impedir guardar la consulta sin confirmar alergias (PF-23)
docs(readme): agregar guía de desarrollo local (PF-14)
chore: configurar ESLint y Prettier (PF-14)
refactor(ui): extraer el botón primario a un átomo reutilizable (PF-19)
test(iot-sim): cubrir el escenario de sensor desconectado (PF-22)
```

Commit con cuerpo y pie, también en español:

```
feat(core-api): validar la consulta antes de guardarla (PF-23)

La consulta solo se guarda si el médico confirmó el resumen
y las alergias (regla 1 del dominio).

Refs: PF-23
```

Cambio que rompe compatibilidad (se marca con `!`):

```
feat(contracts)!: cambiar el formato de la lectura de signos vitales (PF-30)
```

### Si mi commit fue rechazado, ¿qué hago?

Al hacer `npm install`, **husky** activa una revisión automática: **commitlint** comprueba cada mensaje antes de crear el commit.

```
✖   subject may not be empty [subject-empty]
✖   type may not be empty [type-empty]
```

1. Lee el error: indica qué parte falta (normalmente el `tipo` o los dos puntos `:`).
2. Vuelve a escribir el commit con el formato correcto, guiándote por los ejemplos.
3. Si solo ves un **aviso** (⚠) por la clave de Jira, el commit sí se creó. Aun así, agrega `(PF-XX)` siempre que exista una tarea.

> No uses `git commit --no-verify` para saltarte la revisión, salvo una emergencia acordada con el equipo.

---

## 3. Pull requests

- **Destino:** `main`.
- **Título:** igual que un commit, por ejemplo `feat(signos-vitales): agregar alerta de fiebre (PF-21)`.
- **Descripción:** completa la plantilla (se carga automáticamente).
- **Antes de abrirlo:**
  - `npm run check` pasa sin errores.
  - Si cambia la app, abre en Expo Go y la funcionalidad se probó.
- **CI:** debe quedar en verde (commits, lint, tipos, pruebas, límites de arquitectura y Docker).
  - Si cambia una pantalla, adjunta capturas en modo claro y oscuro.
- **Revisión:** al menos un integrante revisa y aprueba antes de integrar.
- Un pull request debe resolver **una sola tarea** de Jira.

---

## 4. Reglas de código

### Para todos

- Respeta los **contextos delimitados** y la arquitectura hexagonal (ver [ARCHITECTURE.md](ARCHITECTURE.md)):
  - La lógica de negocio va en el **dominio** de su contexto, nunca en pantallas ni en rutas HTTP.
  - El dominio no importa frameworks ni librerías de infraestructura.
  - Un contexto no importa el dominio de otro: se comunican por eventos o interfaces.
  - El CI lo verifica con **import-linter** (core-api) y **eslint-plugin-boundaries** (app). Si falla, el mensaje indica el archivo y la línea.
- Usa el **lenguaje ubicuo** acordado (Consulta, Paciente, Turno, Lectura de Signos, Validación Médica…).
- Nunca subas claves ni archivos `.env`: cada servicio tiene un `.env.example`.

### App móvil (`apps/mobile`)

- Usa los **tokens del tema** (`useAppTheme()`), no colores escritos a mano.
- Agrega dependencias desde la carpeta de la app: `cd apps/mobile && npx expo install <paquete>`.
- Importa con los alias `@app/…`, `@contexts/…` y `@shared/…`.

### Servicios Python (`services/*`, `tools/iot-sim`)

- Agrega dependencias con `uv add <paquete>` dentro de la carpeta del servicio (actualiza `uv.lock`).
- Formatea con `npm run format` dentro del servicio (ruff).
- Cada caso de uso nuevo lleva su prueba en `tests/`.

---

## 5. Código de conducta

Al participar en este proyecto aceptas el [Código de conducta](CODE_OF_CONDUCT.md).
