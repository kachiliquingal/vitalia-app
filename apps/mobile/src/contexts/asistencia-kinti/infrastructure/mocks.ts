/**
 * Mocks de desarrollo · Asistencia Kinti.
 * Turnos Kichwa ↔ Español (ficticios) con marca de Alerta de Signos y Diálogo de Cierre.
 */
import type { BorradorResumenIA, HuellaVocal, Turno } from '@contexts/asistencia-kinti/domain';
import { crearId } from '@shared/kernel';

const MEDICO_DEMO_ID = crearId<'Medico'>('e17a4bd0-5e9a-4266-869d-d3dd499f936f');
const CONSULTA_GUARDADA_ID = crearId<'Consulta'>('33333333-3333-4333-8333-333333333301');

/** Estado de Huella Vocal (P1) del Médico demo, alineado con `supabase/seed.sql`. */
export const HUELLA_VOCAL_MOCK: HuellaVocal = {
  id: crearId<'HuellaVocal'>('55555555-5555-4555-8555-555555555501'),
  medico_id: MEDICO_DEMO_ID,
  modelo_version: 'ecapa-tdnn',
  frases_completadas: 3,
  activa: true,
  creado_en: '2026-12-22T08:10:00-05:00',
  actualizado_en: '2026-12-22T08:12:00-05:00',
};

/** Turnos de ejemplo (transcripción Kichwa ↔ Español + Diálogo de Cierre con Kinti). */
export const TURNOS_MOCK: readonly Turno[] = [
  {
    id: crearId<'Turno'>('66666666-6666-4666-8666-666666666601'),
    consulta_id: CONSULTA_GUARDADA_ID,
    medico_id: MEDICO_DEMO_ID,
    orden: 1,
    tipo: 'transcripcion',
    hablante: 'medico',
    idioma: 'espanol',
    texto_original: 'Buenos días Rosa, ¿qué molestias tiene hoy?',
    texto_traducido: 'Alli puncha Rosa, ¿ima nanayta charinki kunan?',
    marca_sensor: null,
    creado_en: '2026-12-29T08:10:00-05:00',
  },
  {
    id: crearId<'Turno'>('66666666-6666-4666-8666-666666666602'),
    consulta_id: CONSULTA_GUARDADA_ID,
    medico_id: MEDICO_DEMO_ID,
    orden: 2,
    tipo: 'transcripcion',
    hablante: 'paciente',
    idioma: 'kichwa',
    texto_original: 'Kunka nanawanmi, rupaytapash charini.',
    texto_traducido: 'Me duele la garganta y también tengo fiebre.',
    marca_sensor: 'fiebre 38.4 °C',
    creado_en: '2026-12-29T08:12:00-05:00',
  },
  {
    id: crearId<'Turno'>('66666666-6666-4666-8666-666666666603'),
    consulta_id: CONSULTA_GUARDADA_ID,
    medico_id: MEDICO_DEMO_ID,
    orden: 3,
    tipo: 'dialogo',
    hablante: 'kinti',
    idioma: 'espanol',
    texto_original:
      'Rosa presenta odinofagia y fiebre de 38,4 °C. Recuerde su alergia grave a la Penicilina.',
    texto_traducido: null,
    marca_sensor: null,
    creado_en: '2026-12-29T08:18:00-05:00',
  },
];

/** Borrador inicial de Kinti (sin valor clínico hasta Validación Médica). */
export const BORRADOR_RESUMEN_MOCK: BorradorResumenIA = {
  motivo: 'Dolor de garganta y fiebre de 2 días de evolución.',
  sintomas_detectados: ['Odinofagia', 'Alza térmica (38,4 °C)', 'Escalofríos nocturnos'],
  observacion_ia: 'Revisar alergia grave registrada a Penicilina antes de prescribir.',
};
