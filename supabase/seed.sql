-- ============================================================
-- VITALIA+ | Datos de prueba (seed)
-- SOLO PARA DESARROLLO Y DEMO: el TRUNCATE del inicio limpia las
-- tablas de negocio (sin tocar auth.users) y vuelve a cargar todo.
-- Si los usuarios demo no existen en auth.users (ej. en local),
-- se crean automáticamente con ON CONFLICT DO NOTHING.
-- Todos los datos y textos son ficticios; los textos en Kichwa son
-- de ejemplo y no están validados por un hablante nativo.
-- ============================================================
DO $$
DECLARE
  -- UUIDs de los médicos demo (coinciden con Supabase Cloud y se crean solos en local)
  v_medico_1 uuid := 'e17a4bd0-5e9a-4266-869d-d3dd499f936f';
  v_medico_2 uuid := '910b90c8-64c3-40c5-aa6e-47f36381faba';

  v_pac_rosa uuid;
  v_pac_juan uuid;
  v_pac_elena uuid;
  v_pac_mateo uuid;
  v_consulta_guardada uuid;
  v_consulta_alerta uuid;
BEGIN
  -- 0. Limpieza para poder repetir el seed (si algo falla más abajo, todo se revierte)
  TRUNCATE TABLE
    public.receta_items, public.turnos, public.signos_vitales,
    public.resumenes_clinicos, public.consultas, public.antecedentes,
    public.pacientes, public.huellas_vocales, public.cuotas_diarias,
    public.medicos
  RESTART IDENTITY CASCADE;
  ALTER SEQUENCE public.seq_numero_hc RESTART WITH 1;  -- para que vuelva a empezar en HC-0001

  -- 0. Usuarios e identidades en Supabase Auth (compatible con local y Cloud)
  INSERT INTO auth.users (
    id, instance_id, aud, role, email, encrypted_password, email_confirmed_at,
    confirmation_token, recovery_token, email_change_token_new, email_change,
    raw_app_meta_data, raw_user_meta_data, created_at, updated_at
  )
  VALUES
    (
      v_medico_1, '00000000-0000-0000-0000-000000000000', 'authenticated', 'authenticated',
      'maria.quishpe@vitalia.ec', extensions.crypt('VitaliaLocal2026!', extensions.gen_salt('bf')), now(),
      '', '', '', '',
      '{"provider":"email","providers":["email"]}'::jsonb,
      '{"nombres":"Dra. María Elena Quishpe"}'::jsonb, now(), now()
    ),
    (
      v_medico_2, '00000000-0000-0000-0000-000000000000', 'authenticated', 'authenticated',
      'carlos.andrade@vitalia.ec', extensions.crypt('VitaliaLocal2026!', extensions.gen_salt('bf')), now(),
      '', '', '', '',
      '{"provider":"email","providers":["email"]}'::jsonb,
      '{"nombres":"Dr. Carlos Andrade"}'::jsonb, now(), now()
    )
  ON CONFLICT DO NOTHING;

  INSERT INTO auth.identities (
    id, user_id, provider_id, provider, identity_data,
    last_sign_in_at, created_at, updated_at
  )
  VALUES
    (
      gen_random_uuid(), v_medico_1, v_medico_1::text, 'email',
      jsonb_build_object('sub', v_medico_1::text, 'email', 'maria.quishpe@vitalia.ec', 'email_verified', true, 'phone_verified', false),
      now(), now(), now()
    ),
    (
      gen_random_uuid(), v_medico_2, v_medico_2::text, 'email',
      jsonb_build_object('sub', v_medico_2::text, 'email', 'carlos.andrade@vitalia.ec', 'email_verified', true, 'phone_verified', false),
      now(), now(), now()
    )
  ON CONFLICT DO NOTHING;

  -- 1. Médicos
  INSERT INTO public.medicos (id, nombres, cedula, registro_msp, especialidad, centro_salud, plan, pausa_silencio_seg, onboarding_completo)
  VALUES
    (v_medico_1, 'Dra. María Elena Quishpe', '1718293041', 'MSP-EC-10492', 'Medicina General', 'Subcentro de Salud Cayambe', 'esencial', 3, true),
    (v_medico_2, 'Dr. Carlos Andrade', '1720394852', 'MSP-EC-20815', 'Medicina Familiar', 'Centro de Salud Tabacundo', 'ilimitado', 3, true);

  -- 2. Huella vocal (estado P1)
  INSERT INTO public.huellas_vocales (medico_id, frases_completadas, activa)
  VALUES (v_medico_1, 3, true);

  -- 3. Pacientes (4 ficticios)
  INSERT INTO public.pacientes (medico_id, nombres, cedula, fecha_nacimiento, sexo, idioma, telefono_emergencia, grupo_sanguineo, peso_kg, talla_m, consentimiento_audio, consentimiento_audio_en)
  VALUES (v_medico_1, 'Rosa María Farinango', '1709123456', '1978-05-14', 'femenino', 'kichwa', '0991234567', 'O+', 62.50, 1.54, true, now())
  RETURNING id INTO v_pac_rosa;

  INSERT INTO public.pacientes (medico_id, nombres, cedula, fecha_nacimiento, sexo, idioma, telefono_emergencia, grupo_sanguineo, peso_kg, talla_m, consentimiento_audio, consentimiento_audio_en)
  VALUES (v_medico_1, 'Juan Carlos Quilumba', '1714567890', '1965-11-02', 'masculino', 'espanol', '0987654321', 'A+', 74.00, 1.68, true, now())
  RETURNING id INTO v_pac_juan;

  INSERT INTO public.pacientes (medico_id, nombres, cedula, fecha_nacimiento, sexo, idioma, telefono_emergencia, grupo_sanguineo, peso_kg, talla_m, consentimiento_audio, consentimiento_audio_en)
  VALUES (v_medico_1, 'Elena Cachiguango', '1722334455', '1992-03-20', 'femenino', 'kichwa', '0998877665', 'O+', 58.20, 1.56, true, now())
  RETURNING id INTO v_pac_elena;

  INSERT INTO public.pacientes (medico_id, nombres, cedula, fecha_nacimiento, sexo, idioma, telefono_emergencia, grupo_sanguineo, peso_kg, talla_m, consentimiento_audio, consentimiento_audio_en)
  VALUES (v_medico_2, 'Mateo Villacís', '1719988776', '1988-08-10', 'masculino', 'espanol', '0991122334', 'B+', 79.50, 1.75, true, now())
  RETURNING id INTO v_pac_mateo;

  -- 4. Antecedentes (Mateo tiene alergia a la penicilina: sirve para probar la alerta de la receta)
  INSERT INTO public.antecedentes (paciente_id, medico_id, tipo, descripcion, severidad)
  VALUES
    (v_pac_rosa, v_medico_1, 'alergia', 'Penicilina', 'grave'),
    (v_pac_rosa, v_medico_1, 'enfermedad_cronica', 'Gastritis crónica', 'leve'),
    (v_pac_juan, v_medico_1, 'enfermedad_cronica', 'Hipertensión arterial', 'moderada'),
    (v_pac_juan, v_medico_1, 'medicacion_habitual', 'Losartán 50 mg cada 24 horas', NULL),
    (v_pac_mateo, v_medico_2, 'alergia', 'Penicilina', 'grave');

  -- 5. Consultas del médico 1: 1 guardada completa + 2 programadas para hoy
  INSERT INTO public.consultas (medico_id, paciente_id, estado, modo, programada_para, iniciada_en, guardada_en, nota_clinica)
  VALUES (v_medico_1, v_pac_rosa, 'guardada', 'interprete', now() - interval '2 hours', now() - interval '2 hours', now() - interval '1 hour 40 minutes', 'Paciente colaboradora, acude acompañada.')
  RETURNING id INTO v_consulta_guardada;

  INSERT INTO public.consultas (medico_id, paciente_id, estado, modo, programada_para)
  VALUES
    (v_medico_1, v_pac_juan, 'programada', 'mismo_idioma', now() + interval '1 hour'),
    (v_medico_1, v_pac_elena, 'programada', 'interprete', now() + interval '2 hours');

  -- 6. Signos vitales de la consulta guardada
  INSERT INTO public.signos_vitales (consulta_id, medico_id, temperatura_c, spo2_pct, sistolica_mmhg, diastolica_mmhg, frecuencia_cardiaca_lpm, peso_kg, origen, alertas, validada_en)
  VALUES (v_consulta_guardada, v_medico_1, 38.4, 96, 118, 76, 92, 62.50, 'simulado', ARRAY['fiebre'], now() - interval '1 hour 42 minutes');

  -- 7. Turnos (transcripción y diálogo de cierre)
  INSERT INTO public.turnos (consulta_id, medico_id, orden, tipo, hablante, idioma, texto_original, texto_traducido, marca_sensor)
  VALUES
    (v_consulta_guardada, v_medico_1, 1, 'transcripcion', 'medico', 'espanol', 'Buenos días Rosa, ¿qué molestias tiene hoy?', 'Alli puncha Rosa, ¿ima nanayta charinki kunan?', NULL),
    (v_consulta_guardada, v_medico_1, 2, 'transcripcion', 'paciente', 'kichwa', 'Kunka nanawanmi, rupaytapash charini.', 'Me duele la garganta y también tengo fiebre.', 'fiebre 38.4 °C'),
    (v_consulta_guardada, v_medico_1, 3, 'dialogo', 'kinti', 'espanol', 'Doctora, Rosa presenta odinofagia y fiebre de 38.4 °C. Recuerde su alergia grave a la penicilina.', NULL, NULL);

  -- 8. Resumen clínico (1:1 con consulta)
  INSERT INTO public.resumenes_clinicos (consulta_id, medico_id, borrador, motivo_sintomas, diagnostico, diagnostico_cie10, diagnostico_origen, indicaciones, idioma_entrega, entrega_texto, resumen_confirmado_en, alergias_confirmadas_en)
  VALUES (
    v_consulta_guardada,
    v_medico_1,
    '{"motivo": "Dolor de garganta y fiebre", "sugerencia_ia": "Faringitis aguda"}'::jsonb,
    'Odinofagia de 2 días de evolución acompañada de alza térmica (38.4 °C).',
    'Faringitis aguda no especificada',
    'J02.9',
    'voz',
    'Tomar abundantes líquidos tibios, reposo relativo y volver si la fiebre persiste más de 48 horas.',
    'kichwa',
    'Paracetamol hampita 8 pachamanta upyanki, kunuk yakutapash achkata upyanki.',
    now() - interval '1 hour 41 minutes',
    now() - interval '1 hour 41 minutes'
  );

  -- 9. Receta de la consulta guardada (sin alertas)
  INSERT INTO public.receta_items (consulta_id, medico_id, medicamento, concentracion, via, frecuencia, duracion, indicacion, alerta_alergia)
  VALUES
    (v_consulta_guardada, v_medico_1, 'Paracetamol', '500 mg', 'Oral', 'Cada 8 horas', '5 días', 'Tomar después de las comidas si persiste la fiebre o el dolor.', false),
    (v_consulta_guardada, v_medico_1, 'Azitromicina', '500 mg', 'Oral', 'Cada 24 horas', '3 días', 'Alternativa segura por alergia a penicilina.', false);

  -- 10. Cuota diaria
  INSERT INTO public.cuotas_diarias (medico_id, consultas_completadas, premio_otorgado)
  VALUES (v_medico_1, 1, false);

  -- 11. ESCENARIO DE ALERTA DE ALERGIA (médico 2): consulta en diálogo con una línea de receta
  --     que choca con la alergia del paciente. Está pendiente: el médico aún no la acepta ni confirma alergias.
  --     Nota: usa la única consulta activa permitida del médico 2.
  INSERT INTO public.consultas (medico_id, paciente_id, estado, modo, programada_para, iniciada_en)
  VALUES (v_medico_2, v_pac_mateo, 'en_dialogo', 'mismo_idioma', now() - interval '30 minutes', now() - interval '20 minutes')
  RETURNING id INTO v_consulta_alerta;

  INSERT INTO public.resumenes_clinicos (consulta_id, medico_id, borrador, motivo_sintomas, idioma_entrega)
  VALUES (
    v_consulta_alerta,
    v_medico_2,
    '{"motivo": "Dolor de garganta con placas", "sugerencia_ia": "Amigdalitis bacteriana"}'::jsonb,
    'Dolor de garganta intenso con placas desde hace 3 días.',
    'espanol'
  );

  INSERT INTO public.receta_items (consulta_id, medico_id, medicamento, concentracion, via, frecuencia, duracion, indicacion, alerta_alergia, alerta_aceptada_por_medico)
  VALUES (v_consulta_alerta, v_medico_2, 'Amoxicilina', '500 mg', 'Oral', 'Cada 8 horas', '7 días', 'Antibiótico de la familia de las penicilinas.', true, false);
END $$;
