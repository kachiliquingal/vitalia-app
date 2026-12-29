/**
 * Mocks de desarrollo · Pacientes y Agenda.
 * 4 Pacientes asignados al Médico demo, alineados con `supabase/seed.sql` (alergias y HC).
 */
import {
  obtenerAlergiasActivas,
  type Antecedente,
  type ExpedientePaciente,
  type Paciente,
} from '@contexts/pacientes-agenda/domain';
import { crearId } from '@shared/kernel';

const MEDICO_DEMO_ID = crearId<'Medico'>('e17a4bd0-5e9a-4266-869d-d3dd499f936f');

const PAC_ROSA_ID = crearId<'Paciente'>('11111111-1111-4111-8111-111111111101');
const PAC_JUAN_ID = crearId<'Paciente'>('11111111-1111-4111-8111-111111111102');
const PAC_ELENA_ID = crearId<'Paciente'>('11111111-1111-4111-8111-111111111103');
const PAC_MATEO_ID = crearId<'Paciente'>('11111111-1111-4111-8111-111111111104');

/** 4 Pacientes ficticios con Consentimiento de Audio LOPDP activo (`HC-0001` a `HC-0004`). */
export const PACIENTES_MOCK: readonly Paciente[] = [
  {
    id: PAC_ROSA_ID,
    medico_id: MEDICO_DEMO_ID,
    numero_hc: 'HC-0001',
    nombres: 'Rosa María Farinango',
    cedula: '1709123456',
    fecha_nacimiento: '1978-05-14',
    sexo: 'femenino',
    idioma: 'kichwa',
    telefono_emergencia: '0991234567',
    grupo_sanguineo: 'O+',
    peso_kg: 62.5,
    talla_m: 1.54,
    consentimiento_audio: true,
    consentimiento_audio_en: '2026-12-29T08:15:00-05:00',
    creado_en: '2026-12-22T09:00:00-05:00',
  },
  {
    id: PAC_JUAN_ID,
    medico_id: MEDICO_DEMO_ID,
    numero_hc: 'HC-0002',
    nombres: 'Juan Carlos Quilumba',
    cedula: '1714567890',
    fecha_nacimiento: '1965-11-02',
    sexo: 'masculino',
    idioma: 'espanol',
    telefono_emergencia: '0987654321',
    grupo_sanguineo: 'A+',
    peso_kg: 74.0,
    talla_m: 1.68,
    consentimiento_audio: true,
    consentimiento_audio_en: '2026-12-29T08:30:00-05:00',
    creado_en: '2026-12-22T09:10:00-05:00',
  },
  {
    id: PAC_ELENA_ID,
    medico_id: MEDICO_DEMO_ID,
    numero_hc: 'HC-0003',
    nombres: 'Elena Cachiguango',
    cedula: '1722334455',
    fecha_nacimiento: '1992-03-20',
    sexo: 'femenino',
    idioma: 'kichwa',
    telefono_emergencia: '0998877665',
    grupo_sanguineo: 'O+',
    peso_kg: 58.2,
    talla_m: 1.56,
    consentimiento_audio: true,
    consentimiento_audio_en: '2026-12-29T09:00:00-05:00',
    creado_en: '2026-12-22T09:20:00-05:00',
  },
  {
    id: PAC_MATEO_ID,
    medico_id: MEDICO_DEMO_ID,
    numero_hc: 'HC-0004',
    nombres: 'Mateo Villacís',
    cedula: '1719988776',
    fecha_nacimiento: '1988-08-10',
    sexo: 'masculino',
    idioma: 'espanol',
    telefono_emergencia: '0991122334',
    grupo_sanguineo: 'B+',
    peso_kg: 79.5,
    talla_m: 1.75,
    consentimiento_audio: true,
    consentimiento_audio_en: '2026-12-29T09:15:00-05:00',
    creado_en: '2026-12-22T09:30:00-05:00',
  },
];

/** Antecedentes normalizados (`public.antecedentes`), incluidas alergias a Penicilina y AINEs. */
export const ANTECEDENTES_MOCK: readonly Antecedente[] = [
  {
    id: crearId<'Antecedente'>('22222222-2222-4222-8222-222222222201'),
    paciente_id: PAC_ROSA_ID,
    medico_id: MEDICO_DEMO_ID,
    tipo: 'alergia',
    descripcion: 'Penicilina',
    severidad: 'grave',
    activo: true,
    creado_en: '2026-12-22T09:01:00-05:00',
  },
  {
    id: crearId<'Antecedente'>('22222222-2222-4222-8222-222222222202'),
    paciente_id: PAC_ROSA_ID,
    medico_id: MEDICO_DEMO_ID,
    tipo: 'enfermedad_cronica',
    descripcion: 'Gastritis crónica',
    severidad: 'leve',
    activo: true,
    creado_en: '2026-12-22T09:01:00-05:00',
  },
  {
    id: crearId<'Antecedente'>('22222222-2222-4222-8222-222222222203'),
    paciente_id: PAC_JUAN_ID,
    medico_id: MEDICO_DEMO_ID,
    tipo: 'alergia',
    descripcion: 'Ibuprofeno (AINEs)',
    severidad: 'moderada',
    activo: true,
    creado_en: '2026-12-22T09:11:00-05:00',
  },
  {
    id: crearId<'Antecedente'>('22222222-2222-4222-8222-222222222204'),
    paciente_id: PAC_JUAN_ID,
    medico_id: MEDICO_DEMO_ID,
    tipo: 'enfermedad_cronica',
    descripcion: 'Hipertensión arterial',
    severidad: 'moderada',
    activo: true,
    creado_en: '2026-12-22T09:11:00-05:00',
  },
  {
    id: crearId<'Antecedente'>('22222222-2222-4222-8222-222222222205'),
    paciente_id: PAC_JUAN_ID,
    medico_id: MEDICO_DEMO_ID,
    tipo: 'medicacion_habitual',
    descripcion: 'Losartán 50 mg cada 24 horas',
    severidad: null,
    activo: true,
    creado_en: '2026-12-22T09:11:00-05:00',
  },
  {
    id: crearId<'Antecedente'>('22222222-2222-4222-8222-222222222206'),
    paciente_id: PAC_MATEO_ID,
    medico_id: MEDICO_DEMO_ID,
    tipo: 'alergia',
    descripcion: 'Penicilina',
    severidad: 'grave',
    activo: true,
    creado_en: '2026-12-22T09:31:00-05:00',
  },
  {
    id: crearId<'Antecedente'>('22222222-2222-4222-8222-222222222207'),
    paciente_id: PAC_MATEO_ID,
    medico_id: MEDICO_DEMO_ID,
    tipo: 'enfermedad_cronica',
    descripcion: 'Asma bronquial',
    severidad: 'leve',
    activo: true,
    creado_en: '2026-12-22T09:31:00-05:00',
  },
  {
    id: crearId<'Antecedente'>('22222222-2222-4222-8222-222222222208'),
    paciente_id: PAC_MATEO_ID,
    medico_id: MEDICO_DEMO_ID,
    tipo: 'medicacion_habitual',
    descripcion: 'Salbutamol inhalador (SOS)',
    severidad: null,
    activo: true,
    creado_en: '2026-12-22T09:31:00-05:00',
  },
];

/** Expedientes (HC) completos listos para Agenda, Expediente y cruce de alergias. */
export const EXPEDIENTES_MOCK: readonly ExpedientePaciente[] = PACIENTES_MOCK.map((paciente) => {
  const antecedentes = ANTECEDENTES_MOCK.filter((item) => item.paciente_id === paciente.id);
  return {
    paciente,
    antecedentes,
    alergias: obtenerAlergiasActivas(antecedentes),
  };
});
