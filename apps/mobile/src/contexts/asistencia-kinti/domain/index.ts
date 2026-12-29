/**
 * Contexto delimitado · Asistencia Kinti (Soporte).
 * Contratos alineados 1:1 con `public.turnos` y `public.huellas_vocales` de Supabase.
 * Privacidad LOPDP: nunca existe columna ni persistencia de audio; solo texto.
 */
import type { ConsultaId, Id, IdiomaTipo, IsoTimestampString, MedicoId } from '@shared/kernel';

export const CONTEXTO_ASISTENCIA_KINTI = 'Asistencia Kinti' as const;

export type TurnoId = Id<'Turno'>;
export type HuellaVocalId = Id<'HuellaVocal'>;

/** Enum `modo_consulta` de Supabase. */
export type ModoConsulta = 'mismo_idioma' | 'interprete';

/** Enum `turno_tipo` de Supabase. */
export type TurnoTipo = 'transcripcion' | 'dialogo';

/** Enum `hablante_tipo` de Supabase. */
export type HablanteTipo = 'medico' | 'paciente' | 'kinti';

/** Estados de interfaz del componente de dictado por voz (PF-32). */
export type EstadoDictado = 'reposo' | 'escuchando' | 'procesando';

/** Registro de `public.turnos` (intercambio turno a turno sin almacenar audio). */
export interface Turno {
  readonly id: TurnoId;
  readonly consulta_id: ConsultaId;
  readonly medico_id: MedicoId;
  readonly orden: number;
  readonly tipo: TurnoTipo;
  readonly hablante: HablanteTipo;
  readonly idioma: IdiomaTipo;
  readonly texto_original: string;
  readonly texto_traducido: string | null;
  readonly marca_sensor: string | null;
  readonly creado_en: IsoTimestampString;
}

/**
 * Registro de `public.huellas_vocales` (P1 · biometría vocal del Médico).
 * En cliente nunca se expone ni almacena el `embedding` binario ni audio crudo.
 */
export interface HuellaVocal {
  readonly id: HuellaVocalId;
  readonly medico_id: MedicoId;
  readonly modelo_version: string;
  readonly frases_completadas: 0 | 1 | 2 | 3;
  readonly activa: boolean;
  readonly creado_en: IsoTimestampString;
  readonly actualizado_en: IsoTimestampString;
}

/** Propuesta inicial generada por Kinti (solo borrador; la IA nunca diagnostica ni guarda). */
export interface BorradorResumenIA {
  readonly motivo: string;
  readonly sintomas_detectados: readonly string[];
  readonly observacion_ia?: string;
}
