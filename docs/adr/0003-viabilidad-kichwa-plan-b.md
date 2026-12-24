# ADR-0003 · Viabilidad de modelos de Kichwa y activación del Plan B

- **Estado:** Propuesta
- **Fecha:** 2026-12-23
- **Responsable:** Alex Tituaña
- **Tarea de Jira:** PF-43

## Contexto

En una Consulta bilingüe (español ↔ Kichwa), Kinti debe asistir por Turnos y realizar la Entrega Hablada en Kichwa ecuatoriano respetando el principio manos libres (*"Tú conecta, Kinti documenta"*). Evaluamos en local (CPU, Python 3.12) los tres modelos candidatos con 20 frases clínicas de anamnesis, signos vitales e indicaciones terapéuticas:

- **Traducción (`facebook/nllb-200-distilled-600M`, `spa_Latn` ↔ `quy_Latn`, Quechua de Perú):** latencia mediana de ~2.85 s (ida y vuelta). Resuelve saludos básicos (*"Buenos días, ¿qué molestia tiene hoy?"* → *"Alli punchaw, ¿imatataq kunan llakichichkanki?"*), pero emplea una variante ajena al Kichwa ecuatoriano y en indicaciones médicas omite posologías (*"cada ocho horas"*), confunde términos (*"receta"* → *"Reyta"*) o entra en bucles repetitivos (*"chaymantaqa"* ×19 al anunciar toma de presión y temperatura).
- **Síntesis de voz (`facebook/mms-tts-quw`, adaptador `quw`, licencia `cc-by-nc-4.0`):** genera audio claro a 16 kHz en 0.52–1.94 s por frase, apto para uso académico local cuando recibe texto validado en Kichwa ecuatoriano.
- **Reconocimiento de voz (`facebook/mms-1b-all`, adaptador `quw`):** al transcribir el audio generado y retraducirlo con NLLB-200, ninguna de las 20 frases conservó el significado clínico (*"Alli punchaw..."* → *"ri punzha imatataj cunán yatchichandi"* → *"¿qué vamos a estudiar ahora?"*; preguntas sobre dolor o alergias derivaron en frases graves o contradictorias). Queda confirmado el choque dialectal y ortográfico entre el Quechua de Perú (`quy_Latn`) y el adaptador `quw` de MMS frente al Kichwa ecuatoriano.

## Decisión

- **Activar el Plan B (`AJ-05`, `PF-58`) en Sprint 1 como base segura y manos libres (P0):** ni el Médico ni el Paciente miran el teléfono ni tocan botones para elegir frases. El Médico habla con naturalidad en español (transcrito localmente con `Faster-Whisper`, `PF-55`), el sistema empareja automáticamente su intención clínica con un banco cerrado de 40 a 60 frases validadas en Kichwa ecuatoriano y Kinti las reproduce en voz alta tanto en la anamnesis como en la Entrega Hablada.
- **Mantener `facebook/mms-tts-quw` como P0 (`IA-11`, `PF-59`):** sintetizar en local la voz de Kinti en Kichwa a partir de las frases validadas (la voz en español sale en el móvil con `expo-speech`, y la Consulta íntegramente en español sigue 100% manos libres).
- **Acotar `facebook/nllb-200-distilled-600M` (`PF-57`) a respaldo referencial con advertencia:** únicamente para expresiones fuera del catálogo validado y nunca para traducir posologías libres.
- **Registrar el bloqueo técnico actual de `mms-1b-all` en `PF-56` para resolución obligatoria en la siguiente fase:** el reconocimiento de voz libre del Paciente en Kichwa es parte del core de VITALIA+ (no una funcionalidad opcional), pero queda bloqueado hoy con `mms-1b-all` sin precargar sus ~3.8 GB en Sprint 1 hasta destrabarlo en la siguiente fase ajustando un modelo con voces reales en Kichwa ecuatoriano o evaluando alternativas aprobadas por el equipo bajo Consentimiento de Audio.

## Consecuencias

- **Experiencia manos libres y seguridad clínica en Sprint 1:** el Médico mantiene el contacto visual con el Paciente sin depender de pantallas, se evitan errores graves en síntomas, alergias y dosis gracias al Plan B (`PF-58`), y `services/ai` ahorra ~3.8 GB de disco y RAM en esta primera entrega.
- **Bloqueo técnico en `PF-56` a resolver obligatoriamente en la siguiente fase:** en Sprint 1 aún no estará activo el reconocimiento de voz libre del Paciente en Kichwa debido al choque comprobado entre `quy_Latn`, el adaptador `quw` de MMS y el Kichwa ecuatoriano, sumado al procesamiento local del Audio Temporal por privacidad (LOPDP). Al ser una capacidad central del producto, el equipo deberá resolver `PF-56` en la siguiente fase mediante ajuste con voces reales en Kichwa ecuatoriano o alternativas aprobadas bajo Consentimiento de Audio.
- **Siguientes pasos inmediatos:** estructurar el banco de 40–60 frases validadas en Kichwa ecuatoriano y su emparejamiento por intención (`PF-58`), implementar `/transcribir` en español con `Faster-Whisper` (`PF-55`) y exponer `/sintetizar` en Kichwa con `mms-tts-quw` (`PF-59`).
