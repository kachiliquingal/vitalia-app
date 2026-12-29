/**
 * Contexto delimitado · Signos Vitales (Genérico).
 * Contratos alineados 1:1 con `public.signos_vitales`, `packages/contracts/openapi.yaml`
 * y las reglas clínicas NEWS2 / ESH 2023 de `services/core-api`.
 */
import type { ConsultaId, Id, IsoTimestampString, MedicoId, SeveridadTipo } from '@shared/kernel';

export const CONTEXTO_SIGNOS_VITALES = 'Signos Vitales' as const;

export type LecturaSignosId = Id<'LecturaSignos'>;

/** Enum `origen_lectura` de Supabase y `OrigenLectura` en OpenAPI. */
export type OrigenLectura = 'simulado' | 'sensor' | 'manual';

/** Enum `CodigoAlerta` de OpenAPI (valores en la columna `alertas` de `signos_vitales`). */
export type CodigoAlerta = 'fiebre' | 'spo2_baja' | 'presion_alta';

/** Enum `SeveridadAlerta` de OpenAPI (subconjunto de `severidad_tipo`). */
export type SeveridadAlerta = Exclude<SeveridadTipo, 'leve'>;

export type TipoEquipoMedico = 'termometro' | 'oximetro' | 'tensiometro';
export type EscenarioSimulador = 'normal' | 'fiebre' | 'spo2-baja' | 'desconectado';

/** Esquema `EstadoEquipo` de OpenAPI (`packages/contracts/openapi.yaml`). */
export interface EstadoEquipo {
  readonly id: string;
  readonly tipo: TipoEquipoMedico;
  readonly nombre: string;
  readonly bateria_pct: number;
  readonly conectado: boolean;
}

/** Registro persistido en `public.signos_vitales`. */
export interface LecturaSignosVitales {
  readonly id: LecturaSignosId;
  readonly consulta_id: ConsultaId;
  readonly medico_id: MedicoId;
  readonly medida_en: IsoTimestampString;
  readonly temperatura_c: number | null;
  readonly spo2_pct: number | null;
  readonly sistolica_mmhg: number | null;
  readonly diastolica_mmhg: number | null;
  readonly frecuencia_cardiaca_lpm: number | null;
  readonly peso_kg: number | null;
  readonly origen: OrigenLectura;
  readonly alertas: readonly CodigoAlerta[];
  readonly validada_en: IsoTimestampString | null;
}

/** Esquema de entrada `LecturaSignosVitales` en `packages/contracts/openapi.yaml`. */
export interface LecturaSignosPayload {
  readonly medida_en: IsoTimestampString;
  readonly origen: OrigenLectura;
  readonly temperatura_c?: number | null;
  readonly spo2_pct?: number | null;
  readonly sistolica_mmhg?: number | null;
  readonly diastolica_mmhg?: number | null;
  readonly frecuencia_cardiaca_lpm?: number | null;
  readonly peso_kg?: number | null;
  readonly escenario?: EscenarioSimulador;
  readonly equipos?: readonly EstadoEquipo[];
}

/** Alerta de Signos derivada de los umbrales clínicos (apoyo al criterio del Médico). */
export interface AlertaDeSignos {
  readonly tipo: CodigoAlerta;
  readonly severidad: SeveridadAlerta;
  readonly mensaje: string;
}

/** Umbrales clínicos oficiales (NEWS2 2017 y ESH 2023), idénticos a `alertas.py`. */
export const UMBRALES_ALERTA_SIGNOS = {
  fiebreDesdeC: 38.1,
  fiebreGraveDesdeC: 39.1,
  spo2BajaHastaPct: 93,
  spo2GraveHastaPct: 91,
  sistolicaAltaDesdeMmhg: 140,
  diastolicaAltaDesdeMmhg: 90,
  sistolicaGraveDesdeMmhg: 180,
  diastolicaGraveDesdeMmhg: 110,
} as const;

/** Evalúa Alertas de Signos en orden fijo: fiebre, SpO₂ baja y presión alta. */
export function evaluarAlertasSignos(
  lectura: Pick<
    LecturaSignosVitales,
    'temperatura_c' | 'spo2_pct' | 'sistolica_mmhg' | 'diastolica_mmhg'
  >,
): readonly AlertaDeSignos[] {
  const alertas: AlertaDeSignos[] = [];

  if (
    lectura.temperatura_c !== null &&
    lectura.temperatura_c >= UMBRALES_ALERTA_SIGNOS.fiebreDesdeC
  ) {
    alertas.push({
      tipo: 'fiebre',
      severidad:
        lectura.temperatura_c >= UMBRALES_ALERTA_SIGNOS.fiebreGraveDesdeC ? 'grave' : 'moderada',
      mensaje: `Fiebre: ${lectura.temperatura_c.toFixed(1)} °C`,
    });
  }

  if (lectura.spo2_pct !== null && lectura.spo2_pct <= UMBRALES_ALERTA_SIGNOS.spo2BajaHastaPct) {
    alertas.push({
      tipo: 'spo2_baja',
      severidad:
        lectura.spo2_pct <= UMBRALES_ALERTA_SIGNOS.spo2GraveHastaPct ? 'grave' : 'moderada',
      mensaje: `Saturación de oxígeno baja: ${lectura.spo2_pct} %`,
    });
  }

  if (lectura.sistolica_mmhg !== null && lectura.diastolica_mmhg !== null) {
    const alta =
      lectura.sistolica_mmhg >= UMBRALES_ALERTA_SIGNOS.sistolicaAltaDesdeMmhg ||
      lectura.diastolica_mmhg >= UMBRALES_ALERTA_SIGNOS.diastolicaAltaDesdeMmhg;
    if (alta) {
      const grave =
        lectura.sistolica_mmhg >= UMBRALES_ALERTA_SIGNOS.sistolicaGraveDesdeMmhg ||
        lectura.diastolica_mmhg >= UMBRALES_ALERTA_SIGNOS.diastolicaGraveDesdeMmhg;
      alertas.push({
        tipo: 'presion_alta',
        severidad: grave ? 'grave' : 'moderada',
        mensaje: `Presión arterial alta: ${lectura.sistolica_mmhg}/${lectura.diastolica_mmhg} mmHg`,
      });
    }
  }

  return alertas;
}

/** Regla RN-08 · Toda Lectura de Signos permanece pendiente hasta su Validación de Lectura. */
export function estaPendienteDeValidacion(
  lectura: Pick<LecturaSignosVitales, 'validada_en'>,
): boolean {
  return lectura.validada_en === null;
}
