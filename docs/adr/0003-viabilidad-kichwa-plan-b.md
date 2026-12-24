# ADR-0003 · Viabilidad de modelos de Kichwa y activación del Plan B

- **Estado:** Propuesta
- **Fecha:** 2026-12-24
- **Responsable:** Alex Tituaña
- **Tarea de Jira:** PF-43

## Contexto

En una Consulta bilingüe (español ↔ Kichwa), Kinti debe asistir por Turnos y realizar la Entrega Hablada en Kichwa ecuatoriano respetando el principio manos libres (_"Tú conecta, Kinti documenta"_). Evaluamos en local (CPU, Python 3.12) los modelos locales candidatos con 20 frases clínicas y realizamos una validación complementaria con variantes TTS y `gemini-3.5-flash-lite`:

- **Traducción local (`facebook/nllb-200-distilled-600M`, `spa_Latn` ↔ `quy_Latn`, Quechua de Perú):** latencia mediana de ~2.85 s (ida y vuelta). Resuelve saludos básicos, pero usa una variante ajena al Kichwa ecuatoriano y en indicaciones clínicas omite posologías (_"cada ocho horas"_), confunde términos (_"receta"_ → _"Reyta"_) o entra en bucles (_"chaymantaqa"_ ×19). En contraste, **`gemini-3.5-flash-lite` guiado por un mini-glosario clínico JSON en el prompt (Few-Shot)** tradujo 7/7 frases críticas en 3.96 s totales conservando dosis exactas (_"sapa pusak pachapi"_) sin bucles.
- **Síntesis de voz local (`Meta MMS-TTS`, licencia `cc-by-nc-4.0`):** se verificó que `facebook/mms-tts-qug` y `facebook/mms-tts-qvi` no están publicados como modelos independientes en Hugging Face (`404`). Entre las variantes disponibles (`facebook/mms-tts-quw` y `facebook/mms-tts-qvz`, ~145 MB), ambas generan audio claro a 16 kHz en ~0.5–2.2 s en CPU aplicando una normalización ortográfica previa `w → hu` (pues ninguna incluye `w` en su vocabulario nativo).
- **Reconocimiento de voz en Kichwa (ASR):** con `facebook/mms-1b-all` (adaptador `quw`) ninguna de las 20 frases conservó el significado clínico al retraducir con NLLB-200 por el choque entre `quy_Latn`, `quw` y el Kichwa ecuatoriano. En la prueba exploratoria con **`gemini-3.5-flash-lite` Multimodal + mini-glosario clínico**, el modelo comprendió 3/3 audios cortos en Kichwa y los tradujo al español con precisión clínica en 1.40–3.55 s.

## Decisión

- **Activar el Plan B (`AJ-05`, `PF-58`) en Sprint 1 como base segura y manos libres (P0):** ni el Médico ni el Paciente interactúan con la pantalla para elegir frases. El Médico habla en español (transcrito localmente con `Faster-Whisper`, `PF-55`), el sistema empareja su intención con el banco cerrado de 40 a 60 frases validadas en Kichwa ecuatoriano y Kinti las reproduce en voz alta en la anamnesis y en la Entrega Hablada.
- **Usar traducción controlada con `gemini-3.5-flash-lite` + mini-glosario JSON (Few-Shot) como respaldo fuera de catálogo (`PF-57`):** previa anonimización obligatoria (`AJ-04`), sustituyendo a `NLLB-200` en indicaciones médicas libres (dejando `NLLB-200` solo como referencia offline con advertencia y nunca para posologías).
- **Mantener síntesis de voz local en Kichwa con `MMS-TTS` (`PF-59`, P0):** usar `facebook/mms-tts-quw` (con opción configurable a `mms-tts-qvz`) aplicando normalización `w → hu` antes de sintetizar; el español se reproduce en el móvil con `expo-speech`.
- **Descartar `mms-1b-all` en Sprint 1 y definir la ruta de resolución obligatoria para `PF-56`:** el reconocimiento de voz libre del Paciente en Kichwa es parte del core de VITALIA+, pero queda bloqueado con `mms-1b-all` (ahorrando ~3.8 GB locales). Para destrabarlo en la siguiente fase sin arquitecturas complejas, se propone evaluar con el equipo el uso de `gemini-3.5-flash-lite` Multimodal con mini-glosario clínico, sujeto estrictamente a aprobación bajo Consentimiento de Audio expreso y cumplimiento de la LOPDP (lectura en memoria desde Redis sin persistir audio).

## Consecuencias

- **Manos libres, precisión en dosis y menor huella en Docker:** el Médico conserva el contacto visual con el Paciente, se eliminan alucinaciones en posologías mediante el catálogo validado (`PF-58`) más el respaldo Few-Shot con mini-glosario, y el contenedor `services/ai` evita precargar los ~3.8 GB de `mms-1b-all`.
- **Condición de privacidad para destrabar `PF-56` en la siguiente fase:** mientras el equipo formaliza el alcance del Consentimiento de Audio y LOPDP para procesar fragmentos de voz en Kichwa con Gemini Multimodal, Sprint 1 opera únicamente con audio procesado en local (`Faster-Whisper` para español y `MMS-TTS` para voz de Kinti en Kichwa).
- **Siguientes pasos inmediatos:** construir el banco de 40–60 frases validadas y el mini-glosario clínico JSON (`PF-58`), implementar `/transcribir` en español (`PF-55`) e integrar la normalización `w → hu` en `/sintetizar` con `MMS-TTS` (`PF-59`).
