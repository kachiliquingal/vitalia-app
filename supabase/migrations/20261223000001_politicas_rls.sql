-- ============================================================
-- VITALIA+ | Políticas de Row Level Security (RLS)
-- Aislamiento por médico usando (select auth.uid()) en las 10 tablas
-- ============================================================

-- 1. Habilitar RLS en todas las tablas de negocio
ALTER TABLE public.medicos ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.cuotas_diarias ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.huellas_vocales ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.pacientes ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.antecedentes ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.consultas ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.resumenes_clinicos ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.receta_items ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.signos_vitales ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.turnos ENABLE ROW LEVEL SECURITY;

-- 2. Permisos por columna en medicos (bloquea edición de plan y plan_vence_en)
REVOKE UPDATE ON public.medicos FROM authenticated;
GRANT UPDATE (
  nombres,
  cedula,
  registro_msp,
  especialidad,
  centro_salud,
  pausa_silencio_seg,
  onboarding_completo
) ON public.medicos TO authenticated;

CREATE POLICY "medicos_select_propio"
  ON public.medicos
  FOR SELECT
  TO authenticated
  USING (id = (select auth.uid()));

CREATE POLICY "medicos_insert_propio"
  ON public.medicos
  FOR INSERT
  TO authenticated
  WITH CHECK (
    id = (select auth.uid())
    AND plan = 'esencial'
    AND plan_vence_en IS NULL
  );

CREATE POLICY "medicos_update_propio"
  ON public.medicos
  FOR UPDATE
  TO authenticated
  USING (id = (select auth.uid()))
  WITH CHECK (id = (select auth.uid()));

-- 3. Cuotas diarias en solo lectura para el médico (actualiza core-api)
CREATE POLICY "cuotas_diarias_lectura_por_medico"
  ON public.cuotas_diarias
  FOR SELECT
  TO authenticated
  USING (medico_id = (select auth.uid()));

-- 4. Tablas con aislamiento directo por medico_id
CREATE POLICY "huellas_vocales_aislamiento_por_medico"
  ON public.huellas_vocales
  FOR ALL
  TO authenticated
  USING (medico_id = (select auth.uid()))
  WITH CHECK (medico_id = (select auth.uid()));

CREATE POLICY "pacientes_aislamiento_por_medico"
  ON public.pacientes
  FOR ALL
  TO authenticated
  USING (medico_id = (select auth.uid()))
  WITH CHECK (medico_id = (select auth.uid()));

-- 5. Tablas hijas: validan también pertenencia del paciente/consulta referenciado
CREATE POLICY "antecedentes_aislamiento_por_medico"
  ON public.antecedentes
  FOR ALL
  TO authenticated
  USING (medico_id = (select auth.uid()))
  WITH CHECK (
    medico_id = (select auth.uid())
    AND EXISTS (
      SELECT 1 FROM public.pacientes p
      WHERE p.id = antecedentes.paciente_id
        AND p.medico_id = (select auth.uid())
    )
  );

CREATE POLICY "consultas_aislamiento_por_medico"
  ON public.consultas
  FOR ALL
  TO authenticated
  USING (medico_id = (select auth.uid()))
  WITH CHECK (
    medico_id = (select auth.uid())
    AND EXISTS (
      SELECT 1 FROM public.pacientes p
      WHERE p.id = consultas.paciente_id
        AND p.medico_id = (select auth.uid())
    )
  );

CREATE POLICY "resumenes_clinicos_aislamiento_por_medico"
  ON public.resumenes_clinicos
  FOR ALL
  TO authenticated
  USING (medico_id = (select auth.uid()))
  WITH CHECK (
    medico_id = (select auth.uid())
    AND EXISTS (
      SELECT 1 FROM public.consultas c
      WHERE c.id = resumenes_clinicos.consulta_id
        AND c.medico_id = (select auth.uid())
    )
  );

CREATE POLICY "receta_items_aislamiento_por_medico"
  ON public.receta_items
  FOR ALL
  TO authenticated
  USING (medico_id = (select auth.uid()))
  WITH CHECK (
    medico_id = (select auth.uid())
    AND EXISTS (
      SELECT 1 FROM public.consultas c
      WHERE c.id = receta_items.consulta_id
        AND c.medico_id = (select auth.uid())
    )
  );

CREATE POLICY "signos_vitales_aislamiento_por_medico"
  ON public.signos_vitales
  FOR ALL
  TO authenticated
  USING (medico_id = (select auth.uid()))
  WITH CHECK (
    medico_id = (select auth.uid())
    AND EXISTS (
      SELECT 1 FROM public.consultas c
      WHERE c.id = signos_vitales.consulta_id
        AND c.medico_id = (select auth.uid())
    )
  );

CREATE POLICY "turnos_aislamiento_por_medico"
  ON public.turnos
  FOR ALL
  TO authenticated
  USING (medico_id = (select auth.uid()))
  WITH CHECK (
    medico_id = (select auth.uid())
    AND EXISTS (
      SELECT 1 FROM public.consultas c
      WHERE c.id = turnos.consulta_id
        AND c.medico_id = (select auth.uid())
    )
  );
