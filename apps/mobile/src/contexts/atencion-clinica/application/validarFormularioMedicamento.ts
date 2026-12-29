/**
 * Validación de entrada del formulario de Línea de Receta (Modal B).
 * Vive en `application/` para mantener la pantalla libre de lógica de negocio.
 */

export const VIAS_ADMINISTRACION = [
  'Vía oral',
  'Intravenosa',
  'Intramuscular',
  'Tópica',
  'Inhalatoria',
] as const;

export type ViaAdministracion = (typeof VIAS_ADMINISTRACION)[number];

export interface FormularioMedicamento {
  readonly medicamento: string;
  readonly concentracion: string;
  readonly via: ViaAdministracion;
  readonly frecuencia: string;
  readonly duracion: string;
  readonly indicacion: string;
}

export interface ResultadoValidacionMedicamento {
  readonly valido: boolean;
  readonly mensajeError: string | null;
}

export const TEXTO_DICTADO_MEDICAMENTO_SIMULADO = 'Tomar después de comidas si hay fiebre o dolor.';

export const VALORES_DICTADO_MEDICAMENTO_SIMULADO: FormularioMedicamento = {
  medicamento: 'Paracetamol',
  concentracion: '500 mg',
  via: 'Vía oral',
  frecuencia: 'Cada 8 h',
  duracion: '3 días',
  indicacion: TEXTO_DICTADO_MEDICAMENTO_SIMULADO,
};

/** Valida los campos obligatorios (*) antes de añadir una Línea de Receta. */
export function validarFormularioMedicamento(
  datos: FormularioMedicamento,
): ResultadoValidacionMedicamento {
  if (!datos.medicamento.trim()) {
    return { valido: false, mensajeError: 'Ingresa el nombre del medicamento.' };
  }
  if (!datos.concentracion.trim()) {
    return { valido: false, mensajeError: 'Ingresa la concentración (ej. 500 mg).' };
  }
  if (!datos.frecuencia.trim()) {
    return { valido: false, mensajeError: 'Ingresa la frecuencia (ej. Cada 8 h).' };
  }
  if (!datos.duracion.trim()) {
    return { valido: false, mensajeError: 'Ingresa la duración del tratamiento (ej. 3 días).' };
  }
  return { valido: true, mensajeError: null };
}
