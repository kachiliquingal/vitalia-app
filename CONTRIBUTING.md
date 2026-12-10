# Guía de contribución

Gracias por aportar a VITALIA+. Esta guía explica cómo trabajamos con ramas, commits y pull requests para mantener el historial ordenado y conectado con Jira.

## Resumen rápido

1. Toma una tarea de [Jira](https://uce-team-moviles.atlassian.net/jira/software/projects/PF/boards) y muévela a **En curso (DEV)**.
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

| Parte           | Idioma               | Regla                                                                                            |
| --------------- | -------------------- | ------------------------------------------------------------------------------------------------ |
| **tipo**        | Inglés               | Uno de la tabla de tipos                                                                         |
| **alcance**     | Nombre de la carpeta | Opcional. El contexto o módulo afectado: `clinical-care`, `cold-chain`, `ui`, `theme`, `readme`… |
| **descripción** | Español              | En infinitivo, en minúscula y sin punto final. Máximo 100 caracteres en total                    |
| **(PF-XX)**     | —                    | Clave de la tarea de Jira al final                                                               |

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
feat(cold-chain): agregar alerta preventiva entre 7,0 y 7,9 °C (PF-21)
fix(clinical-care): impedir guardar la consulta sin verificar alergias (PF-23)
docs(readme): agregar guía de desarrollo local (PF-14)
chore: configurar ESLint y Prettier (PF-14)
refactor(ui): extraer el botón primario a un átomo reutilizable (PF-19)
test(cold-chain): cubrir reglas de umbral térmico RN-02 y RN-05 (PF-22)
```

Commit con cuerpo y pie, también en español:

```
feat(clinical-care): validar consulta antes de persistir (PF-23)

La consulta solo se guarda si el médico confirmó la validación
y las alergias fueron verificadas (reglas RN-01 y RN-03).

Refs: PF-23
```

Cambio que rompe compatibilidad (se marca con `!`):

```
feat(offline-sync)!: cambiar el formato de la cola de sincronización (PF-30)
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
- **Título:** igual que un commit, por ejemplo `feat(cold-chain): agregar alerta preventiva (PF-21)`.
- **Descripción:** completa la plantilla (se carga automáticamente).
- **Antes de abrirlo:**
  - `npm run check` pasa sin errores.
  - La app abre en Expo Go y la funcionalidad se probó.
  - Si cambia una pantalla, adjunta capturas en modo claro y oscuro.
- **Revisión:** al menos un integrante revisa y aprueba antes de integrar.
- Un pull request debe resolver **una sola tarea** de Jira.

---

## 4. Reglas de código

- Respeta la estructura por **contextos delimitados** (ver [ARCHITECTURE.md](ARCHITECTURE.md)):
  - La lógica de negocio va en `domain/`, nunca en las pantallas.
  - `domain/` no importa React Native, Expo ni librerías externas.
  - Un contexto no importa archivos internos de otro.
- Usa el **lenguaje ubicuo**: los nombres en el código siguen el modelo de Confluence (`Consultation`, `ThermalSensor`, `TranslationSession`…).
- Usa los **tokens del tema** (`useAppTheme()`), no colores escritos a mano.
- Agrega dependencias con `npx expo install <paquete>`.
- Importa con los alias `@app/…`, `@contexts/…` y `@shared/…`.

---

## 5. Código de conducta

Al participar en este proyecto aceptas el [Código de conducta](CODE_OF_CONDUCT.md).
