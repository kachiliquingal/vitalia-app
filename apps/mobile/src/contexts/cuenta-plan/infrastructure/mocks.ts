/**
 * Mocks de desarrollo · Cuenta y Plan.
 * Datos alineados 1:1 con `supabase/seed.sql` y `GET /cuota` de `core-api`.
 */
import {
  calcularEstadoCuota,
  type CuotaDiaria,
  type CuotaDiariaResponse,
  type Medico,
  type SesionAuth,
} from '@contexts/cuenta-plan/domain';
import { crearId } from '@shared/kernel';

const MEDICO_DEMO_ID = crearId<'Medico'>('e17a4bd0-5e9a-4266-869d-d3dd499f936f');
const FECHA_DEMO_EC = '2026-12-29';
const REINICIO_DEMO_EC = '2026-12-30T00:00:00-05:00';

/** 1 Médico demo (mismo UUID y perfil base que `supabase/seed.sql`). */
export const MEDICO_MOCK: Medico = {
  id: MEDICO_DEMO_ID,
  nombres: 'Dra. María Elena Quishpe',
  cedula: '1718293044',
  registro_msp: 'MSP-EC-10492',
  especialidad: 'Medicina General',
  centro_salud: 'Subcentro de Salud Cayambe',
  plan: 'esencial',
  plan_vence_en: null,
  pausa_silencio_seg: 3,
  onboarding_completo: true,
  creado_en: '2026-12-22T08:00:00-05:00',
};

export const SESION_AUTH_MOCK: SesionAuth = {
  medico_id: MEDICO_DEMO_ID,
  email: 'maria.quishpe@vitalia.ec',
  access_token: null,
  refresh_token: null,
  expires_in: 3600,
};

/** Registro base de `public.cuotas_diarias` para la fecha actual en Ecuador. */
export const CUOTA_DIARIA_MOCK: CuotaDiaria = {
  medico_id: MEDICO_DEMO_ID,
  fecha: FECHA_DEMO_EC,
  consultas_completadas: 7,
  premio_otorgado: false,
};

/** Respuesta por defecto de `GET /cuota` (7 de 10 Consultas completadas). */
export const GET_CUOTA_MOCK: CuotaDiariaResponse = calcularEstadoCuota(
  CUOTA_DIARIA_MOCK,
  MEDICO_MOCK.plan,
  REINICIO_DEMO_EC,
);

/** Escenarios de `GET /cuota` para probar contador único, Consulta Extra (+1) y Bloqueo. */
export const GET_CUOTA_ESCENARIOS_MOCK: Readonly<{
  normal: CuotaDiariaResponse;
  conPremio: CuotaDiariaResponse;
  bloqueada: CuotaDiariaResponse;
}> = {
  normal: GET_CUOTA_MOCK,
  conPremio: calcularEstadoCuota(
    {
      medico_id: MEDICO_DEMO_ID,
      fecha: FECHA_DEMO_EC,
      consultas_completadas: 10,
      premio_otorgado: true,
    },
    'esencial',
    REINICIO_DEMO_EC,
  ),
  bloqueada: calcularEstadoCuota(
    {
      medico_id: MEDICO_DEMO_ID,
      fecha: FECHA_DEMO_EC,
      consultas_completadas: 11,
      premio_otorgado: true,
    },
    'esencial',
    REINICIO_DEMO_EC,
  ),
};
