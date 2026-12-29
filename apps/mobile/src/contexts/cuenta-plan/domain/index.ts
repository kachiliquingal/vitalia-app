/**
 * Contexto delimitado · Cuenta y Plan (Genérico).
 * Contratos alineados 1:1 con `public.medicos`, `public.cuotas_diarias`
 * y el endpoint `GET /cuota` de `services/core-api`.
 */
import type { IsoDateString, IsoTimestampString, MedicoId } from '@shared/kernel';

export const CONTEXTO_CUENTA_PLAN = 'Cuenta y Plan' as const;

/** Enum `plan_tipo` de Supabase. */
export type PlanTipo = 'esencial' | 'ilimitado' | 'pro';

/** Valores permitidos para Pausa de Silencio (CHECK en `public.medicos`). */
export type PausaSilencioSeg = 2 | 3 | 5;

export const PAUSA_SILENCIO_POR_DEFECTO: PausaSilencioSeg = 3;
export const CUOTA_DIARIA_PLAN_ESENCIAL = 10;
export const CONSULTAS_EXTRA_PREMIO = 1;

/** Precios vigentes aprobados en Acta 03 (USD/mes). */
export const PRECIOS_PLAN_USD: Readonly<Record<PlanTipo, number>> = {
  esencial: 0,
  ilimitado: 3.99,
  pro: 4.99,
};

/** Registro de `public.medicos` (agregado raíz Médico). */
export interface Medico {
  readonly id: MedicoId;
  readonly nombres: string;
  readonly cedula: string;
  readonly registro_msp: string;
  readonly especialidad: string;
  readonly centro_salud: string;
  readonly plan: PlanTipo;
  readonly plan_vence_en: IsoTimestampString | null;
  readonly pausa_silencio_seg: PausaSilencioSeg;
  readonly onboarding_completo: boolean;
  readonly creado_en: IsoTimestampString;
}

/** Entrada editable para actualizar el perfil profesional del Médico. */
export interface ActualizarPerfilMedicoInput {
  readonly nombres: string;
  readonly cedula: string;
  readonly registro_msp: string;
  readonly especialidad: string;
  readonly centro_salud: string;
  readonly pausa_silencio_seg: PausaSilencioSeg;
  readonly onboarding_completo: boolean;
}

/** Respuesta estándar de autenticación del Médico (contrato `core-api`). */
export interface SesionAuth {
  readonly medico_id: MedicoId;
  readonly email: string;
  readonly access_token: string | null;
  readonly refresh_token: string | null;
  readonly expires_in: number | null;
}

/** Registro de `public.cuotas_diarias` (PK compuesto: `medico_id`, `fecha` en America/Guayaquil). */
export interface CuotaDiaria {
  readonly medico_id: MedicoId;
  readonly fecha: IsoDateString;
  readonly consultas_completadas: number;
  readonly premio_otorgado: boolean;
}

/**
 * Contrato oficial de `GET /cuota` en `services/core-api` (`CuotaDiariaResponse`).
 * Es la única fuente de verdad para el contador único y el Bloqueo en la app.
 */
export interface CuotaDiariaResponse {
  readonly fecha: IsoDateString;
  readonly plan: PlanTipo;
  readonly consultas_completadas: number;
  readonly limite_diario: number | null;
  readonly consultas_restantes: number | null;
  readonly premio_otorgado: boolean;
  readonly bloqueada: boolean;
  readonly se_reinicia_en: IsoTimestampString;
}

/** Regla de dominio · Calcula el estado de Cuota Diaria a partir del registro y el Plan. */
export function calcularEstadoCuota(
  cuota: CuotaDiaria,
  plan: PlanTipo,
  seReiniciaEn: IsoTimestampString,
): CuotaDiariaResponse {
  if (plan !== 'esencial') {
    return {
      fecha: cuota.fecha,
      plan,
      consultas_completadas: cuota.consultas_completadas,
      limite_diario: null,
      consultas_restantes: null,
      premio_otorgado: cuota.premio_otorgado,
      bloqueada: false,
      se_reinicia_en: seReiniciaEn,
    };
  }

  const premioActivo =
    cuota.premio_otorgado || cuota.consultas_completadas >= CUOTA_DIARIA_PLAN_ESENCIAL;
  const limiteEfectivo = CUOTA_DIARIA_PLAN_ESENCIAL + (premioActivo ? CONSULTAS_EXTRA_PREMIO : 0);
  const restantes = Math.max(0, limiteEfectivo - cuota.consultas_completadas);

  return {
    fecha: cuota.fecha,
    plan,
    consultas_completadas: cuota.consultas_completadas,
    limite_diario: limiteEfectivo,
    consultas_restantes: restantes,
    premio_otorgado: premioActivo,
    bloqueada: restantes === 0,
    se_reinicia_en: seReiniciaEn,
  };
}
