/**
 * Mocks de desarrollo · Atención Clínica.
 * Consultas (guardada, programadas y en diálogo), Resumen Clínico y Líneas de Receta
 * alineados con `supabase/seed.sql`, incluyendo escenario de choque con alergia a Penicilina.
 */
import type { Consulta, LineaReceta, ResumenClinico } from '@contexts/atencion-clinica/domain';
import { crearId } from '@shared/kernel';

const MEDICO_DEMO_ID = crearId<'Medico'>('e17a4bd0-5e9a-4266-869d-d3dd499f936f');

const PAC_ROSA_ID = crearId<'Paciente'>('11111111-1111-4111-8111-111111111101');
const PAC_JUAN_ID = crearId<'Paciente'>('11111111-1111-4111-8111-111111111102');
const PAC_ELENA_ID = crearId<'Paciente'>('11111111-1111-4111-8111-111111111103');
const PAC_MATEO_ID = crearId<'Paciente'>('11111111-1111-4111-8111-111111111104');

const CONSULTA_GUARDADA_ID = crearId<'Consulta'>('33333333-3333-4333-8333-333333333301');
const CONSULTA_PROG_JUAN_ID = crearId<'Consulta'>('33333333-3333-4333-8333-333333333302');
const CONSULTA_PROG_ELENA_ID = crearId<'Consulta'>('33333333-3333-4333-8333-333333333303');
const CONSULTA_ACTIVA_MATEO_ID = crearId<'Consulta'>('33333333-3333-4333-8333-333333333304');

/** Consultas del día del Médico demo (respeta RN-05: máximo 1 Consulta activa). */
export const CONSULTAS_MOCK: readonly Consulta[] = [
  {
    id: CONSULTA_GUARDADA_ID,
    medico_id: MEDICO_DEMO_ID,
    paciente_id: PAC_ROSA_ID,
    estado: 'guardada',
    modo: 'interprete',
    programada_para: '2026-12-29T08:00:00-05:00',
    iniciada_en: '2026-12-29T08:05:00-05:00',
    guardada_en: '2026-12-29T08:25:00-05:00',
    nota_clinica: 'Paciente colaboradora, acude acompañada.',
    creado_en: '2026-12-29T07:50:00-05:00',
  },
  {
    id: CONSULTA_PROG_JUAN_ID,
    medico_id: MEDICO_DEMO_ID,
    paciente_id: PAC_JUAN_ID,
    estado: 'programada',
    modo: 'mismo_idioma',
    programada_para: '2026-12-29T10:00:00-05:00',
    iniciada_en: null,
    guardada_en: null,
    nota_clinica: null,
    creado_en: '2026-12-29T07:55:00-05:00',
  },
  {
    id: CONSULTA_PROG_ELENA_ID,
    medico_id: MEDICO_DEMO_ID,
    paciente_id: PAC_ELENA_ID,
    estado: 'programada',
    modo: 'interprete',
    programada_para: '2026-12-29T10:30:00-05:00',
    iniciada_en: null,
    guardada_en: null,
    nota_clinica: null,
    creado_en: '2026-12-29T07:56:00-05:00',
  },
  {
    id: CONSULTA_ACTIVA_MATEO_ID,
    medico_id: MEDICO_DEMO_ID,
    paciente_id: PAC_MATEO_ID,
    estado: 'en_dialogo',
    modo: 'mismo_idioma',
    programada_para: '2026-12-29T09:30:00-05:00',
    iniciada_en: '2026-12-29T09:32:00-05:00',
    guardada_en: null,
    nota_clinica: null,
    creado_en: '2026-12-29T07:58:00-05:00',
  },
];

/** Resúmenes Clínicos (1 validado completo + 1 en borrador pendiente de Validación Médica). */
export const RESUMENES_CLINICOS_MOCK: readonly ResumenClinico[] = [
  {
    consulta_id: CONSULTA_GUARDADA_ID,
    medico_id: MEDICO_DEMO_ID,
    borrador: {
      motivo: 'Dolor de garganta y fiebre',
      observacion_ia: 'Cuadro compatible con faringitis aguda; verificar alergia a Penicilina.',
    },
    motivo_sintomas: 'Odinofagia de 2 días de evolución acompañada de alza térmica (38,4 °C).',
    diagnostico: 'Faringitis aguda no especificada',
    diagnostico_cie10: 'J02.9',
    diagnostico_origen: 'voz',
    indicaciones:
      'Tomar abundantes líquidos tibios, reposo relativo y volver si la fiebre persiste más de 48 horas.',
    idioma_entrega: 'kichwa',
    entrega_texto: 'Paracetamol hampita 8 pachamanta upyanki, kunuk yakutapash achkata upyanki.',
    resumen_confirmado_en: '2026-12-29T08:22:00-05:00',
    alergias_confirmadas_en: '2026-12-29T08:23:00-05:00',
    creado_en: '2026-12-29T08:20:00-05:00',
    actualizado_en: '2026-12-29T08:25:00-05:00',
  },
  {
    consulta_id: CONSULTA_ACTIVA_MATEO_ID,
    medico_id: MEDICO_DEMO_ID,
    borrador: {
      motivo: 'Dolor de garganta intenso con placas desde hace 3 días',
      observacion_ia: 'Paciente con alergia grave a Penicilina registrada en su Expediente.',
    },
    motivo_sintomas: 'Dolor de garganta intenso con placas desde hace 3 días y fiebre de 38,4 °C.',
    diagnostico: null,
    diagnostico_cie10: null,
    diagnostico_origen: null,
    indicaciones: null,
    idioma_entrega: 'espanol',
    entrega_texto: null,
    resumen_confirmado_en: null,
    alergias_confirmadas_en: null,
    creado_en: '2026-12-29T09:40:00-05:00',
    actualizado_en: '2026-12-29T09:40:00-05:00',
  },
];

/** Líneas de Receta (`public.receta_items`): 2 seguras y 1 con alerta de choque por alergia. */
export const RECETA_ITEMS_MOCK: readonly LineaReceta[] = [
  {
    id: crearId<'LineaReceta'>('77777777-7777-4777-8777-777777777701'),
    consulta_id: CONSULTA_GUARDADA_ID,
    medico_id: MEDICO_DEMO_ID,
    medicamento: 'Paracetamol',
    concentracion: '500 mg',
    via: 'Oral',
    frecuencia: 'Cada 8 horas',
    duracion: '5 días',
    indicacion: 'Tomar después de las comidas si persiste la fiebre o el dolor.',
    alerta_alergia: false,
    alerta_aceptada_por_medico: false,
    creado_en: '2026-12-29T08:23:00-05:00',
  },
  {
    id: crearId<'LineaReceta'>('77777777-7777-4777-8777-777777777702'),
    consulta_id: CONSULTA_GUARDADA_ID,
    medico_id: MEDICO_DEMO_ID,
    medicamento: 'Azitromicina',
    concentracion: '500 mg',
    via: 'Oral',
    frecuencia: 'Cada 24 horas',
    duracion: '3 días',
    indicacion: 'Alternativa segura por alergia grave a Penicilina.',
    alerta_alergia: false,
    alerta_aceptada_por_medico: false,
    creado_en: '2026-12-29T08:23:00-05:00',
  },
  {
    id: crearId<'LineaReceta'>('77777777-7777-4777-8777-777777777703'),
    consulta_id: CONSULTA_ACTIVA_MATEO_ID,
    medico_id: MEDICO_DEMO_ID,
    medicamento: 'Amoxicilina',
    concentracion: '500 mg',
    via: 'Oral',
    frecuencia: 'Cada 8 horas',
    duracion: '7 días',
    indicacion: 'Antibiótico beta-lactámico; dispara alerta por alergia grave a Penicilina.',
    alerta_alergia: true,
    alerta_aceptada_por_medico: false,
    creado_en: '2026-12-29T09:42:00-05:00',
  },
];
