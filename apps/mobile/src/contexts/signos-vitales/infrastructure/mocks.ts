/**
 * Mocks de desarrollo · Signos Vitales.
 * Incluye equipos simulados y 1 Alerta de Signos activa (fiebre 38.4 °C, pendiente de validación).
 */
import {
  evaluarAlertasSignos,
  type AlertaDeSignos,
  type EstadoEquipo,
  type LecturaSignosPayload,
  type LecturaSignosVitales,
} from '@contexts/signos-vitales/domain';
import { crearId } from '@shared/kernel';

const MEDICO_DEMO_ID = crearId<'Medico'>('e17a4bd0-5e9a-4266-869d-d3dd499f936f');
const CONSULTA_GUARDADA_ID = crearId<'Consulta'>('33333333-3333-4333-8333-333333333301');
const CONSULTA_ACTIVA_ID = crearId<'Consulta'>('33333333-3333-4333-8333-333333333304');

/** Equipos médicos simulados alineados con `packages/contracts/openapi.yaml`. */
export const EQUIPOS_MEDICOS_MOCK: readonly EstadoEquipo[] = [
  {
    id: 'sim-termometro-01',
    tipo: 'termometro',
    nombre: 'Termómetro infrarrojo',
    bateria_pct: 92,
    conectado: true,
  },
  {
    id: 'sim-oximetro-01',
    tipo: 'oximetro',
    nombre: 'Oxímetro de pulso SpO₂',
    bateria_pct: 84,
    conectado: true,
  },
  {
    id: 'sim-tensiometro-01',
    tipo: 'tensiometro',
    nombre: 'Tensiómetro digital',
    bateria_pct: 100,
    conectado: true,
  },
];

/** Lectura simulada con Alerta de Signos (`fiebre 38.4 °C`) pendiente de Validación de Lectura. */
export const LECTURA_CON_ALERTA_MOCK: LecturaSignosVitales = {
  id: crearId<'LecturaSignos'>('44444444-4444-4444-8444-444444444401'),
  consulta_id: CONSULTA_ACTIVA_ID,
  medico_id: MEDICO_DEMO_ID,
  medida_en: '2026-12-29T09:34:00-05:00',
  temperatura_c: 38.4,
  spo2_pct: 96,
  sistolica_mmhg: 118,
  diastolica_mmhg: 76,
  frecuencia_cardiaca_lpm: 92,
  peso_kg: 62.5,
  origen: 'simulado',
  alertas: ['fiebre'],
  validada_en: null,
};

/** Alerta de Signos derivada de `LECTURA_CON_ALERTA_MOCK` (Fiebre: 38.4 °C · moderada). */
export const ALERTA_SIGNOS_MOCK: AlertaDeSignos = evaluarAlertasSignos(LECTURA_CON_ALERTA_MOCK)[0];

/** Payload equivalente al contrato OpenAPI de lectura enviada por el simulador IoT. */
export const LECTURA_SIMULADOR_PAYLOAD_MOCK: LecturaSignosPayload = {
  medida_en: LECTURA_CON_ALERTA_MOCK.medida_en,
  origen: 'simulado',
  temperatura_c: LECTURA_CON_ALERTA_MOCK.temperatura_c,
  spo2_pct: LECTURA_CON_ALERTA_MOCK.spo2_pct,
  sistolica_mmhg: LECTURA_CON_ALERTA_MOCK.sistolica_mmhg,
  diastolica_mmhg: LECTURA_CON_ALERTA_MOCK.diastolica_mmhg,
  frecuencia_cardiaca_lpm: LECTURA_CON_ALERTA_MOCK.frecuencia_cardiaca_lpm,
  escenario: 'fiebre',
  equipos: EQUIPOS_MEDICOS_MOCK,
};

/** Conjunto de lecturas mock (1 pendiente con Alerta de Signos + 1 normal validada). */
export const LECTURAS_SIGNOS_MOCK: readonly LecturaSignosVitales[] = [
  LECTURA_CON_ALERTA_MOCK,
  {
    id: crearId<'LecturaSignos'>('44444444-4444-4444-8444-444444444402'),
    consulta_id: CONSULTA_GUARDADA_ID,
    medico_id: MEDICO_DEMO_ID,
    medida_en: '2026-12-29T08:12:00-05:00',
    temperatura_c: 36.8,
    spo2_pct: 98,
    sistolica_mmhg: 116,
    diastolica_mmhg: 74,
    frecuencia_cardiaca_lpm: 76,
    peso_kg: 62.5,
    origen: 'manual',
    alertas: [],
    validada_en: '2026-12-29T08:25:00-05:00',
  },
];
