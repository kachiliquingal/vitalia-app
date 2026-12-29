/**
 * Núcleo compartido (Shared Kernel).
 * Tipos mínimos que comparten varios contextos delimitados, alineados con
 * `supabase/migrations/20261223000000_esquema_inicial.sql`.
 * Mantener este módulo pequeño: lo que pertenezca a un solo contexto va en ese contexto.
 */

/** Identificador tipado para evitar mezclar ids de distintas entidades. */
export type Id<TBrand extends string> = string & { readonly __brand: TBrand };

/** Identificadores de agregados referenciados por múltiples contextos. */
export type MedicoId = Id<'Medico'>;
export type PacienteId = Id<'Paciente'>;
export type ConsultaId = Id<'Consulta'>;

/** Fecha calendario en formato ISO (`YYYY-MM-DD`, ej. zona `America/Guayaquil`). */
export type IsoDateString = string;

/** Marca temporal ISO 8601 con zona horaria (`timestamptz`). */
export type IsoTimestampString = string;

/** Enum `idioma_tipo` de Supabase (compartido por Pacientes, Kinti y Atención Clínica). */
export type IdiomaTipo = 'espanol' | 'kichwa' | 'ingles';

/** Enum `severidad_tipo` de Supabase (compartido por Antecedentes y Signos Vitales). */
export type SeveridadTipo = 'leve' | 'moderada' | 'grave';

/** Helper tipado para construir un `Id` desde un UUID/cadena conocida. */
export function crearId<TBrand extends string>(valor: string): Id<TBrand> {
  return valor as Id<TBrand>;
}

/** Error de dominio: una regla de negocio (RN-XX) no se cumple. */
export class DomainError extends Error {
  constructor(
    public readonly ruleCode: string,
    message: string,
  ) {
    super(`${ruleCode}: ${message}`);
    this.name = 'DomainError';
  }
}
