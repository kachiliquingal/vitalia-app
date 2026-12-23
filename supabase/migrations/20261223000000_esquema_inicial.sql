-- ============================================================
-- VITALIA+ | Esquema relacional en PostgreSQL (Supabase)
-- 10 tablas normalizadas alineadas a los 5 Bounded Contexts DDD
-- ============================================================

-- 1. TIPOS ENUMERADOS (ENUMS)
CREATE TYPE public.plan_tipo AS ENUM ('esencial', 'ilimitado', 'pro');
CREATE TYPE public.idioma_tipo AS ENUM ('espanol', 'kichwa', 'ingles');
CREATE TYPE public.sexo_tipo AS ENUM ('femenino', 'masculino', 'otro');
CREATE TYPE public.tipo_antecedente AS ENUM ('alergia', 'enfermedad_cronica', 'medicacion_habitual', 'quirurgico', 'otro');
CREATE TYPE public.severidad_tipo AS ENUM ('leve', 'moderada', 'grave');
CREATE TYPE public.consulta_estado AS ENUM ('programada', 'en_curso', 'en_dialogo', 'validada', 'guardada', 'cancelada');
CREATE TYPE public.modo_consulta AS ENUM ('mismo_idioma', 'interprete');
CREATE TYPE public.origen_lectura AS ENUM ('simulado', 'sensor', 'manual');
CREATE TYPE public.turno_tipo AS ENUM ('transcripcion', 'dialogo');
CREATE TYPE public.hablante_tipo AS ENUM ('medico', 'paciente', 'kinti');
CREATE TYPE public.origen_diagnostico AS ENUM ('voz', 'manual');

-- Secuencia para generar números de Historia Clínica (HC-0001, HC-0002...)
CREATE SEQUENCE IF NOT EXISTS public.seq_numero_hc START 1;

-- ============================================================
-- CONTEXTO: CUENTA Y PLAN
-- ============================================================

-- 1. medicos (1:1 con auth.users de Supabase)
CREATE TABLE public.medicos (
  id uuid PRIMARY KEY REFERENCES auth.users(id) ON DELETE CASCADE,
  nombres text NOT NULL,
  cedula text NOT NULL UNIQUE,
  registro_msp text NOT NULL UNIQUE,
  especialidad text NOT NULL,
  centro_salud text NOT NULL,
  plan public.plan_tipo NOT NULL DEFAULT 'esencial',
  plan_vence_en timestamptz,
  pausa_silencio_seg smallint NOT NULL DEFAULT 3 CHECK (pausa_silencio_seg IN (2, 3, 5)),
  onboarding_completo boolean NOT NULL DEFAULT false,
  creado_en timestamptz NOT NULL DEFAULT now()
);

-- 2. cuotas_diarias (control de 10 consultas + 1 premio y bloqueo en hora Ecuador)
CREATE TABLE public.cuotas_diarias (
  medico_id uuid NOT NULL REFERENCES public.medicos(id) ON DELETE CASCADE,
  fecha date NOT NULL DEFAULT ((now() AT TIME ZONE 'America/Guayaquil')::date),
  consultas_completadas smallint NOT NULL DEFAULT 0 CHECK (consultas_completadas >= 0),
  premio_otorgado boolean NOT NULL DEFAULT false,
  PRIMARY KEY (medico_id, fecha)
);

-- ============================================================
-- CONTEXTO: ASISTENCIA KINTI (Biometría vocal - P1)
-- ============================================================

-- 3. huellas_vocales (1:1 con medicos; solo embedding, nunca audio)
CREATE TABLE public.huellas_vocales (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  medico_id uuid NOT NULL UNIQUE REFERENCES public.medicos(id) ON DELETE CASCADE,
  embedding bytea,
  modelo_version text NOT NULL DEFAULT 'ecapa-tdnn',
  frases_completadas smallint NOT NULL DEFAULT 0 CHECK (frases_completadas BETWEEN 0 AND 3),
  activa boolean NOT NULL DEFAULT false,
  creado_en timestamptz NOT NULL DEFAULT now(),
  actualizado_en timestamptz NOT NULL DEFAULT now()
);

-- ============================================================
-- CONTEXTO: PACIENTES Y AGENDA
-- ============================================================

-- 4. pacientes (expediente e información base)
CREATE TABLE public.pacientes (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  medico_id uuid NOT NULL REFERENCES public.medicos(id) ON DELETE CASCADE,
  numero_hc text NOT NULL UNIQUE DEFAULT ('HC-' || lpad(nextval('public.seq_numero_hc')::text, 4, '0')),
  nombres text NOT NULL,
  cedula text NOT NULL,
  fecha_nacimiento date NOT NULL,
  sexo public.sexo_tipo NOT NULL,
  idioma public.idioma_tipo NOT NULL DEFAULT 'espanol',
  telefono_emergencia text,
  grupo_sanguineo text,
  peso_kg numeric(5,2) CHECK (peso_kg > 0 AND peso_kg < 500),
  talla_m numeric(3,2) CHECK (talla_m > 0.30 AND talla_m < 2.60),
  consentimiento_audio boolean NOT NULL,
  consentimiento_audio_en timestamptz,
  creado_en timestamptz NOT NULL DEFAULT now(),
  UNIQUE (medico_id, cedula)
);

-- 5. antecedentes (alergias, enfermedades crónicas y medicación habitual normalizados)
CREATE TABLE public.antecedentes (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  paciente_id uuid NOT NULL REFERENCES public.pacientes(id) ON DELETE CASCADE,
  medico_id uuid NOT NULL REFERENCES public.medicos(id) ON DELETE CASCADE,
  tipo public.tipo_antecedente NOT NULL,
  descripcion text NOT NULL,
  severidad public.severidad_tipo,
  activo boolean NOT NULL DEFAULT true,
  creado_en timestamptz NOT NULL DEFAULT now()
);

-- ============================================================
-- CONTEXTO: ATENCIÓN CLÍNICA
-- ============================================================

-- 6. consultas (agregado raíz y agenda del día)
CREATE TABLE public.consultas (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  medico_id uuid NOT NULL REFERENCES public.medicos(id) ON DELETE CASCADE,
  paciente_id uuid NOT NULL REFERENCES public.pacientes(id) ON DELETE RESTRICT,
  estado public.consulta_estado NOT NULL DEFAULT 'programada',
  modo public.modo_consulta NOT NULL DEFAULT 'mismo_idioma',
  programada_para timestamptz,
  iniciada_en timestamptz,
  guardada_en timestamptz,
  nota_clinica text,
  creado_en timestamptz NOT NULL DEFAULT now()
);

-- 7. resumenes_clinicos (1:1 con consultas; incluye borrador IA y validación en 2 pasos)
CREATE TABLE public.resumenes_clinicos (
  consulta_id uuid PRIMARY KEY REFERENCES public.consultas(id) ON DELETE CASCADE,
  medico_id uuid NOT NULL REFERENCES public.medicos(id) ON DELETE CASCADE,
  borrador jsonb,
  motivo_sintomas text,
  diagnostico text,
  diagnostico_cie10 text,
  diagnostico_origen public.origen_diagnostico,
  indicaciones text,
  idioma_entrega public.idioma_tipo NOT NULL DEFAULT 'espanol',
  entrega_texto text,
  resumen_confirmado_en timestamptz,
  alergias_confirmadas_en timestamptz,
  creado_en timestamptz NOT NULL DEFAULT now(),
  actualizado_en timestamptz NOT NULL DEFAULT now()
);

-- 8. receta_items (líneas de tratamiento vinculadas al resumen para cruce con alergias)
CREATE TABLE public.receta_items (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  consulta_id uuid NOT NULL REFERENCES public.resumenes_clinicos(consulta_id) ON DELETE CASCADE,
  medico_id uuid NOT NULL REFERENCES public.medicos(id) ON DELETE CASCADE,
  medicamento text NOT NULL,
  concentracion text,
  via text,
  frecuencia text NOT NULL,
  duracion text NOT NULL,
  indicacion text,
  alerta_alergia boolean NOT NULL DEFAULT false,
  alerta_aceptada_por_medico boolean NOT NULL DEFAULT false,
  creado_en timestamptz NOT NULL DEFAULT now()
);

-- ============================================================
-- CONTEXTO: SIGNOS VITALES (IoT)
-- ============================================================

-- 9. signos_vitales (lecturas simuladas, por sensor o manuales con validación médica)
CREATE TABLE public.signos_vitales (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  consulta_id uuid NOT NULL REFERENCES public.consultas(id) ON DELETE CASCADE,
  medico_id uuid NOT NULL REFERENCES public.medicos(id) ON DELETE CASCADE,
  medida_en timestamptz NOT NULL DEFAULT now(),
  temperatura_c numeric(4,1) CHECK (temperatura_c BETWEEN 30.0 AND 45.0),
  spo2_pct smallint CHECK (spo2_pct BETWEEN 0 AND 100),
  sistolica_mmhg smallint CHECK (sistolica_mmhg BETWEEN 40 AND 300),
  diastolica_mmhg smallint CHECK (diastolica_mmhg BETWEEN 20 AND 200),
  frecuencia_cardiaca_lpm smallint CHECK (frecuencia_cardiaca_lpm BETWEEN 20 AND 250),
  peso_kg numeric(5,2) CHECK (peso_kg > 0 AND peso_kg < 500),
  origen public.origen_lectura NOT NULL DEFAULT 'simulado',
  alertas text[] NOT NULL DEFAULT '{}',
  validada_en timestamptz,
  CHECK (sistolica_mmhg IS NULL OR diastolica_mmhg IS NULL OR sistolica_mmhg > diastolica_mmhg),
  CHECK (
    temperatura_c IS NOT NULL OR spo2_pct IS NOT NULL OR
    sistolica_mmhg IS NOT NULL OR diastolica_mmhg IS NOT NULL OR
    frecuencia_cardiaca_lpm IS NOT NULL OR peso_kg IS NOT NULL
  )
);

-- ============================================================
-- CONTEXTO: ASISTENCIA KINTI (Transcripción y diálogo)
-- ============================================================

-- 10. turnos (intercambio turno a turno sin almacenar audio)
CREATE TABLE public.turnos (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  consulta_id uuid NOT NULL REFERENCES public.consultas(id) ON DELETE CASCADE,
  medico_id uuid NOT NULL REFERENCES public.medicos(id) ON DELETE CASCADE,
  orden integer NOT NULL CHECK (orden > 0),
  tipo public.turno_tipo NOT NULL,
  hablante public.hablante_tipo NOT NULL,
  idioma public.idioma_tipo NOT NULL,
  texto_original text NOT NULL,
  texto_traducido text,
  marca_sensor text,
  creado_en timestamptz NOT NULL DEFAULT now(),
  UNIQUE (consulta_id, orden)
);

-- ============================================================
-- ÍNDICES Y REGLAS DE INTEGRIDAD
-- ============================================================

-- Regla 5: Un médico solo puede tener UNA consulta activa a la vez
CREATE UNIQUE INDEX idx_una_consulta_activa_por_medico
  ON public.consultas (medico_id)
  WHERE estado IN ('en_curso', 'en_dialogo', 'validada');

-- Índices de consulta frecuente
CREATE INDEX idx_consultas_agenda ON public.consultas (medico_id, programada_para);
CREATE INDEX idx_antecedentes_paciente ON public.antecedentes (paciente_id, tipo);
CREATE INDEX idx_signos_vitales_consulta ON public.signos_vitales (consulta_id, medida_en DESC);
CREATE INDEX idx_receta_items_consulta ON public.receta_items (consulta_id);
