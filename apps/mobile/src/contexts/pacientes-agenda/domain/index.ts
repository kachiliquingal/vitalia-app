/**
 * Contexto delimitado · Pacientes y Agenda (Soporte).
 * Contratos alineados 1:1 con `public.pacientes` y `public.antecedentes` de Supabase.
 */
import type {
  Id,
  IdiomaTipo,
  IsoDateString,
  IsoTimestampString,
  MedicoId,
  PacienteId,
  SeveridadTipo,
} from '@shared/kernel';

export const CONTEXTO_PACIENTES_AGENDA = 'Pacientes y Agenda' as const;

export type AntecedenteId = Id<'Antecedente'>;

/** Enum `sexo_tipo` de Supabase. */
export type SexoTipo = 'femenino' | 'masculino' | 'otro';

/** Enum `tipo_antecedente` de Supabase. */
export type TipoAntecedente =
  'alergia' | 'enfermedad_cronica' | 'medicacion_habitual' | 'quirurgico' | 'otro';

/** Registro de `public.pacientes` (agregado raíz Paciente). */
export interface Paciente {
  readonly id: PacienteId;
  readonly medico_id: MedicoId;
  readonly numero_hc: string;
  readonly nombres: string;
  readonly cedula: string;
  readonly fecha_nacimiento: IsoDateString;
  readonly sexo: SexoTipo;
  readonly idioma: IdiomaTipo;
  readonly telefono_emergencia: string | null;
  readonly grupo_sanguineo: string | null;
  readonly peso_kg: number | null;
  readonly talla_m: number | null;
  readonly consentimiento_audio: boolean;
  readonly consentimiento_audio_en: IsoTimestampString | null;
  readonly creado_en: IsoTimestampString;
}

/** Registro de `public.antecedentes` (alergias, enfermedades crónicas y medicación habitual). */
export interface Antecedente {
  readonly id: AntecedenteId;
  readonly paciente_id: PacienteId;
  readonly medico_id: MedicoId;
  readonly tipo: TipoAntecedente;
  readonly descripcion: string;
  readonly severidad: SeveridadTipo | null;
  readonly activo: boolean;
  readonly creado_en: IsoTimestampString;
}

/** Proyección del Expediente (HC) del Paciente con sus antecedentes y alergias activas. */
export interface ExpedientePaciente {
  readonly paciente: Paciente;
  readonly antecedentes: readonly Antecedente[];
  readonly alergias: readonly Antecedente[];
}

/** Regla de dominio · La edad no se almacena en base de datos; se calcula desde `fecha_nacimiento`. */
export function calcularEdad(
  fechaNacimiento: IsoDateString,
  referencia: Date = new Date(),
): number {
  const [anioStr, mesStr, diaStr] = fechaNacimiento.split('-');
  const anio = Number(anioStr);
  const mes = Number(mesStr);
  const dia = Number(diaStr);

  let edad = referencia.getFullYear() - anio;
  const mesActual = referencia.getMonth() + 1;
  if (mesActual < mes || (mesActual === mes && referencia.getDate() < dia)) {
    edad -= 1;
  }
  return Math.max(0, edad);
}

/** Filtra las alergias activas de un Paciente para cruce de seguridad en receta. */
export function obtenerAlergiasActivas(
  antecedentes: readonly Antecedente[],
): readonly Antecedente[] {
  return antecedentes.filter((item) => item.tipo === 'alergia' && item.activo);
}

/** Regla LOPDP (RN-04) · Sin Consentimiento de Audio (`true`) no se guarda ni se inicia Consulta. */
export function tieneConsentimientoAudio(
  paciente: Pick<Paciente, 'consentimiento_audio'>,
): boolean {
  return paciente.consentimiento_audio === true;
}
