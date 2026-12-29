/**
 * Contexto delimitado · Atención Clínica (Principal).
 * Contratos alineados 1:1 con `public.consultas`, `public.resumenes_clinicos`
 * y `public.receta_items` de Supabase.
 */
import type {
  ConsultaId,
  Id,
  IdiomaTipo,
  IsoTimestampString,
  MedicoId,
  PacienteId,
} from '@shared/kernel';

export const CONTEXTO_ATENCION_CLINICA = 'Atención Clínica' as const;

export type LineaRecetaId = Id<'LineaReceta'>;

/** Enum `consulta_estado` de Supabase (máquina de estados estricta). */
export type ConsultaEstado =
  'programada' | 'en_curso' | 'en_dialogo' | 'validada' | 'guardada' | 'cancelada';

/** Enum `modo_consulta` de Supabase. */
export type ModoConsulta = 'mismo_idioma' | 'interprete';

/** Enum `origen_diagnostico` de Supabase. */
export type OrigenDiagnostico = 'voz' | 'manual';

/** Registro de `public.consultas` (agregado raíz Consulta y entrada de la agenda del día). */
export interface Consulta {
  readonly id: ConsultaId;
  readonly medico_id: MedicoId;
  readonly paciente_id: PacienteId;
  readonly estado: ConsultaEstado;
  readonly modo: ModoConsulta;
  readonly programada_para: IsoTimestampString | null;
  readonly iniciada_en: IsoTimestampString | null;
  readonly guardada_en: IsoTimestampString | null;
  readonly nota_clinica: string | null;
  readonly creado_en: IsoTimestampString;
}

/** Contenido JSONB de solo lectura en `resumenes_clinicos.borrador`. */
export interface BorradorResumenClinico {
  readonly motivo: string;
  readonly observacion_ia?: string;
}

/** Registro de `public.resumenes_clinicos` (relación 1:1 con `consultas`). */
export interface ResumenClinico {
  readonly consulta_id: ConsultaId;
  readonly medico_id: MedicoId;
  readonly borrador: BorradorResumenClinico | null;
  readonly motivo_sintomas: string | null;
  readonly diagnostico: string | null;
  readonly diagnostico_cie10: string | null;
  readonly diagnostico_origen: OrigenDiagnostico | null;
  readonly indicaciones: string | null;
  readonly idioma_entrega: IdiomaTipo;
  readonly entrega_texto: string | null;
  readonly resumen_confirmado_en: IsoTimestampString | null;
  readonly alergias_confirmadas_en: IsoTimestampString | null;
  readonly creado_en: IsoTimestampString;
  readonly actualizado_en: IsoTimestampString;
}

/** Registro de `public.receta_items` (Línea de Receta vinculada al Resumen Clínico, sin PDF). */
export interface LineaReceta {
  readonly id: LineaRecetaId;
  readonly consulta_id: ConsultaId;
  readonly medico_id: MedicoId;
  readonly medicamento: string;
  readonly concentracion: string | null;
  readonly via: string | null;
  readonly frecuencia: string;
  readonly duracion: string;
  readonly indicacion: string | null;
  readonly alerta_alergia: boolean;
  readonly alerta_aceptada_por_medico: boolean;
  readonly creado_en: IsoTimestampString;
}

const TRANSICIONES_VALIDAS: Readonly<Record<ConsultaEstado, readonly ConsultaEstado[]>> = {
  programada: ['en_curso', 'cancelada'],
  en_curso: ['en_dialogo', 'cancelada'],
  en_dialogo: ['validada', 'cancelada'],
  validada: ['guardada', 'cancelada'],
  guardada: [],
  cancelada: [],
};

const FAMILIAS_CRUCE_ALERGIA: readonly {
  readonly alergiaClave: string;
  readonly medicamentosRelacionados: readonly string[];
}[] = [
  {
    alergiaClave: 'penicilina',
    medicamentosRelacionados: [
      'penicilina',
      'amoxicilina',
      'ampicilina',
      'dicloxacilina',
      'piperacilina',
    ],
  },
  {
    alergiaClave: 'aine',
    medicamentosRelacionados: ['ibuprofeno', 'naproxeno', 'diclofenaco', 'ketorolaco', 'aspirina'],
  },
  {
    alergiaClave: 'ibuprofeno',
    medicamentosRelacionados: ['ibuprofeno', 'naproxeno', 'diclofenaco', 'ketorolaco'],
  },
  {
    alergiaClave: 'sulfa',
    medicamentosRelacionados: ['sulfametoxazol', 'trimetoprima', 'cotrimoxazol'],
  },
];

function normalizarTexto(texto: string): string {
  return texto
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .toLowerCase()
    .trim();
}

/** Regla RN-05 · Identifica los estados que cuentan como Consulta activa (máximo 1 por Médico). */
export function esConsultaActiva(estado: ConsultaEstado): boolean {
  return estado === 'en_curso' || estado === 'en_dialogo' || estado === 'validada';
}

/** Regla RN-06 · Valida la máquina de estados estricta sin saltos. */
export function puedeTransicionarEstadoConsulta(
  actual: ConsultaEstado,
  siguiente: ConsultaEstado,
): boolean {
  return TRANSICIONES_VALIDAS[actual].includes(siguiente);
}

/** Regla RN-01 · La Consulta exige Validación Médica en 2 pasos (resumen + alergias). */
export function tieneValidacionMedicaCompleta(
  resumen: Pick<ResumenClinico, 'resumen_confirmado_en' | 'alergias_confirmadas_en'>,
): boolean {
  return resumen.resumen_confirmado_en !== null && resumen.alergias_confirmadas_en !== null;
}

/** Regla RN-03 · Contrasta una Línea de Receta con las alergias del Paciente. */
export function detectarChoqueAlergia(
  medicamento: string,
  alergiasPaciente: readonly string[],
): string | null {
  const medNormalizado = normalizarTexto(medicamento);
  if (!medNormalizado) {
    return null;
  }

  for (const alergia of alergiasPaciente) {
    const alergiaNormalizada = normalizarTexto(alergia);
    if (!alergiaNormalizada) {
      continue;
    }

    if (
      medNormalizado.includes(alergiaNormalizada) ||
      alergiaNormalizada.includes(medNormalizado)
    ) {
      return alergia;
    }

    const familia = FAMILIAS_CRUCE_ALERGIA.find((item) =>
      alergiaNormalizada.includes(item.alergiaClave),
    );
    if (
      familia &&
      familia.medicamentosRelacionados.some((relacionado) => medNormalizado.includes(relacionado))
    ) {
      return alergia;
    }
  }

  return null;
}
