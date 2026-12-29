# Lenguaje Ubicuo — VITALIA+

Este glosario fija los términos oficiales que deben usarse de forma consistente en código (`services/core-api`, `services/ai`, `tools/iot-sim`, `apps/mobile`), contratos OpenAPI, migraciones SQL y documentación.

| Término oficial | Significado en el dominio | Evitar |
| --- | --- | --- |
| **Médico** | Profesional de salud autenticado con cuenta, cédula ecuatoriana y registro MSP | usuario, doctor |
| **Paciente / Expediente (HC)** | Persona atendida por el médico y su historial clínico (`HC-0001`) | cliente, ficha |
| **Consulta** | Atención clínica de un paciente de inicio a guardado (agregado raíz); también alimenta la agenda del día | visita, cita |
| **Sesión de Escucha / Turno** | Periodo en que Kinti procesa la consulta e intervención individual de un hablante (`medico`, `paciente`, `kinti`) guardada únicamente como texto | grabación, mensaje |
| **Modo de Consulta** | `mismo_idioma` (escucha silenciosa) o `interprete` (traducción bidireccional) | modo traducción |
| **Audio Temporal** | Fragmento efímero de voz en Redis (`audio:{turno\|dictado}:{origen_id}:{fragmento_id}`) sin persistencia en disco y con TTL; se borra tras transcribir o al generar el borrador | archivo de audio, grabación |
| **Huella Vocal / Pausa de Silencio** | Embedding biométrico de voz del médico (P1, nunca audio) y espera configurable (`2`, `3` o `5` s) antes de traducir | voiceprint, delay |
| **Lectura de Signos / Origen** | Medición clínica con marca de tiempo y origen (`simulado`, `sensor`, `manual`) | vitales BLE |
| **Validación de Lectura** | Confirmación explícita del médico sobre las lecturas recibidas antes de guardar la consulta | — |
| **Alerta de Signos** | Lectura fuera de umbral clínico (`fiebre`, `spo2_baja`, `presion_alta`) con severidad `moderada` o `grave` | warning |
| **Diálogo de Cierre** | Conversación privada por voz entre Kinti y el médico al terminar la escucha (`en_dialogo`) | encuesta |
| **Borrador de Resumen / Resumen Clínico** | Propuesta inicial de la IA en solo lectura (`borrador`) frente a la versión editada y validada por el médico | resultado IA, nota |
| **Diagnóstico** | Diagnóstico registrado por el médico con código CIE-10 y `diagnostico_origen` (`voz` o `manual`) | sugerencia IA |
| **Validación Médica** | Confirmación obligatoria en dos pasos: `resumen_confirmado_en` y `alergias_confirmadas_en` | aprobación |
| **Receta / Línea de Receta / Indicaciones** | Tratamiento estructurado en `receta_items` (sin exportación a PDF) y recomendaciones clínicas al paciente | receta PDF |
| **Idioma de Entrega / Entrega Hablada** | Idioma en que Kinti explica el tratamiento por voz (`idioma_entrega`); en BD se guarda únicamente `entrega_texto`, nunca audio | Receta Kichwa |
| **Consentimiento de Audio** | Autorización LOPDP obligatoria (`consentimiento_audio = true` + fecha) para registrar al paciente e iniciar consultas | permiso |
| **Cuota Diaria / Consulta Extra / Bloqueo** | 10 consultas completadas al día en plan `esencial`, +1 consulta extra automática al completar la décima y bloqueo hasta las 00:00 (`America/Guayaquil`) | créditos, racha |
| **Plan Esencial / Ilimitado / PRO** | `esencial` (gratis, 10/día + 1 premio), `ilimitado` ($3,99 español y Kichwa sin límite) y `pro` ($4,99 con inglés) | — |
