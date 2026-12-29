# Reglas del Dominio, Eventos y Puertos Hexagonales

## 1. Reglas invariantes del dominio

1. **Validación Médica obligatoria en 2 pasos:** no se puede guardar una `Consulta` sin ambas confirmaciones (`resumen_confirmado_en` y `alergias_confirmadas_en`), lo que incluye validar las lecturas de signos vitales pendientes.
2. **Control médico total sobre la IA:** `services/ai` solo produce borradores (`es_borrador: true`). El diagnóstico (CIE-10) y el tratamiento los registra el médico, conservando `diagnostico_origen` (`voz` o `manual`).
3. **Cruce automático de receta contra alergias:** cada línea de `receta_items` se contrasta con los antecedentes activos de tipo `alergia`; si existe coincidencia se marca `alerta_alergia = true` y se exige aceptación explícita del médico (`alerta_aceptada_por_medico`).
4. **Consentimiento de Audio obligatorio (LOPDP):** sin `consentimiento_audio = true` y fecha con zona horaria no se registra al paciente ni se inicia una consulta. No existe modo sin audio.
5. **Máximo una consulta activa por médico:** un médico solo puede tener una consulta en estado `en_curso`, `en_dialogo` o `validada` a la vez (garantizado tanto en dominio como por índice único parcial `idx_una_consulta_activa_por_medico` en PostgreSQL).
6. **Máquina de estados estricta de `Consulta`:** `programada → en_curso → en_dialogo → validada → guardada` (o `cancelada` desde cualquier estado previo a `guardada`). No se permiten saltos ni reactivación tras cancelar o guardar.
7. **Cuota Diaria en hora de Ecuador (`America/Guayaquil`):** el plan `esencial` permite 10 consultas completadas al día; al completar la décima se otorga automáticamente +1 consulta extra (una sola vez al día) y al agotarla se bloquea hasta las 00:00 locales. Los planes `ilimitado` y `pro` no tienen límite.
8. **Supervisión médica de sensores:** toda lectura de `signos_vitales` (simulada, sensor o manual) queda pendiente (`validada_en IS NULL`) hasta que el médico de la consulta la valida.
9. **Privacidad del Audio Temporal:** los fragmentos de voz viven únicamente en Redis en memoria (sin RDB/AOF) con TTL y clave sin datos personales (`audio:{turno|dictado}:{origen_id}:{fragmento_id}`). Se eliminan inmediatamente tras transcribir y al generar el borrador; nunca llegan a Supabase ni a logs.
10. **Persistencia exclusiva en Supabase:** los datos clínicos se almacenan aislados por `medico_id` (repositorios + RLS en PostgreSQL). No existe envío al MSP ni generación de PDF de receta.

## 2. Catálogo de eventos de dominio (en memoria)

Los eventos se publican en el bus en memoria `app.compartido.eventos.BusEventos` una vez persistido el cambio de estado del agregado:

| Evento                      | Contexto emisor  | Cuándo se emite                                                           | Consumidores previstos                        |
| --------------------------- | ---------------- | ------------------------------------------------------------------------- | --------------------------------------------- |
| `ConsultaIniciada`          | Atención Clínica | Al pasar una consulta de `programada` a `en_curso`                        | Auditoría en memoria / observabilidad         |
| `LecturaRegistrada`         | Signos Vitales   | Al registrar toda lectura válida de signos vitales                        | Atención Clínica                              |
| `AlertaDeSignosEmitida`     | Signos Vitales   | Por cada alerta clínica detectada (`fiebre`, `spo2_baja`, `presion_alta`) | Atención Clínica                              |
| `SignosVitalesValidados`    | Signos Vitales   | Cuando el médico valida una lectura pendiente                             | Atención Clínica                              |
| `TurnoRegistrado`           | Asistencia Kinti | Al persistir un turno de texto en `public.turnos`                         | Atención Clínica                              |
| `AudioDescartado`           | Asistencia Kinti | Al eliminar una clave o purgar fragmentos de una consulta en Redis        | Control LOPDP                                 |
| `BorradorDeResumenGenerado` | Asistencia Kinti | Al recibir el borrador anonimizado desde `services/ai`                    | Atención Clínica                              |
| `ResumenValidado`           | Atención Clínica | Al registrar `resumen_confirmado_en`                                      | Atención Clínica                              |
| `AlergiasConfirmadas`       | Atención Clínica | Al registrar `alergias_confirmadas_en`                                    | Atención Clínica                              |
| `ConsultaGuardada`          | Atención Clínica | Al cerrar la consulta en `guardada` dentro de la transacción              | Cuenta y Plan (cuota), Pacientes (expediente) |
| `ConsultaCancelada`         | Atención Clínica | Al cancelar una consulta no guardada                                      | Atención Clínica                              |
| `PremioOtorgado`            | Cuenta y Plan    | Al completar la 10.ª consulta del día en plan `esencial`                  | Notificación de premio (+1 consulta)          |
| `CuotaAgotada`              | Cuenta y Plan    | Al agotar la cuota diaria + premio en plan `esencial`                     | Bloqueo hasta las 00:00 EC                    |

## 3. Arquitectura hexagonal y contratos `import-linter`

Cada contexto en `services/core-api/app/contextos/<contexto>/` sigue estrictamente cuatro capas:

- `dominio/`: entidades, agregados, objetos de valor, eventos, excepciones de negocio y puertos (`Protocol`). Sin dependencias de frameworks ni infraestructura.
- `aplicacion/`: casos de uso y orquestación transaccional contra puertos.
- `infraestructura/`: adaptadores concretos (SQLAlchemy/PostgreSQL, Redis, `httpx` hacia `services/ai` y Supabase Auth).
- `api/`: esquemas Pydantic y rutas FastAPI.

### Puertos principales por contexto

- **Cuenta y Plan:** `RepositorioMedicos`, `ProveedorAuthPort`, `RepositorioCuotas`.
- **Pacientes y Agenda:** `RepositorioPacientes`, `RepositorioAntecedentes`, `LectorHistorialConsultas`.
- **Atención Clínica:** `RepositorioConsultas`, `LectorPacienteParaConsulta`, `VerificadorCuotaPort`.
- **Signos Vitales:** `SensorPort` (y persistencia de `RegistroSignosVitales`).
- **Asistencia Kinti:** `AlmacenAudioTemporalPort`, `TranscriptorPort`, `TraductorPort`, `RepositorioTurnos`, `ValidadorConsultaActivaPort`.

### Contratos verificados automáticamente en CI

El CI ejecuta `uv run lint-imports` sobre 4 contratos definidos en `services/core-api/pyproject.toml`:

1. `api > infraestructura > aplicacion > dominio` dentro de cada contexto.
2. Independencia entre los dominios de los 5 contextos.
3. El dominio no importa FastAPI, Pydantic, SQLAlchemy, `httpx`, `psycopg` ni `redis`.
4. `app.compartido` no depende de ningún contexto.
