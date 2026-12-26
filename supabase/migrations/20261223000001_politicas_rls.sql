-- ============================================================
-- VITALIA+ | Políticas de Row Level Security (RLS)
-- Aislamiento por médico usando auth.uid() en las 10 tablas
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

-- 2. Política para medicos (clave propietaria: id)
CREATE POLICY "medicos_aislamiento_por_medico"
  ON public.medicos
  FOR ALL
  TO authenticated
  USING (id = auth.uid())
  WITH CHECK (id = auth.uid());

-- 3. Políticas para el resto de tablas (clave propietaria: medico_id)
CREATE POLICY "cuotas_diarias_aislamiento_por_medico"
  ON public.cuotas_diarias
  FOR ALL
  TO authenticated
  USING (medico_id = auth.uid())
  WITH CHECK (medico_id = auth.uid());

CREATE POLICY "huellas_vocales_aislamiento_por_medico"
  ON public.huellas_vocales
  FOR ALL
  TO authenticated
  USING (medico_id = auth.uid())
  WITH CHECK (medico_id = auth.uid());

CREATE POLICY "pacientes_aislamiento_por_medico"
  ON public.pacientes
  FOR ALL
  TO authenticated
  USING (medico_id = auth.uid())
  WITH CHECK (medico_id = auth.uid());

CREATE POLICY "antecedentes_aislamiento_por_medico"
  ON public.antecedentes
  FOR ALL
  TO authenticated
  USING (medico_id = auth.uid())
  WITH CHECK (medico_id = auth.uid());

CREATE POLICY "consultas_aislamiento_por_medico"
  ON public.consultas
  FOR ALL
  TO authenticated
  USING (medico_id = auth.uid())
  WITH CHECK (medico_id = auth.uid());

CREATE POLICY "resumenes_clinicos_aislamiento_por_medico"
  ON public.resumenes_clinicos
  FOR ALL
  TO authenticated
  USING (medico_id = auth.uid())
  WITH CHECK (medico_id = auth.uid());

CREATE POLICY "receta_items_aislamiento_por_medico"
  ON public.receta_items
  FOR ALL
  TO authenticated
  USING (medico_id = auth.uid())
  WITH CHECK (medico_id = auth.uid());

CREATE POLICY "signos_vitales_aislamiento_por_medico"
  ON public.signos_vitales
  FOR ALL
  TO authenticated
  USING (medico_id = auth.uid())
  WITH CHECK (medico_id = auth.uid());

CREATE POLICY "turnos_aislamiento_por_medico"
  ON public.turnos
  FOR ALL
  TO authenticated
  USING (medico_id = auth.uid())
  WITH CHECK (medico_id = auth.uid());
  