/**
 * Reglas de validación y datos de apoyo para Acceso y Perfil del Médico (PF-33).
 * Vive en `application/` para mantener las pantallas libres de lógica de negocio.
 */
import type { PausaSilencioSeg } from '@contexts/cuenta-plan/domain';

export const ESPECIALIDADES_MEDICAS = [
  'Medicina Familiar',
  'Medicina General',
  'Pediatría',
  'Ginecología y Obstetricia',
  'Medicina Interna',
  'Enfermería Comunitaria',
] as const;

export const OPCIONES_PAUSA_SILENCIO: readonly PausaSilencioSeg[] = [2, 3, 5];

export interface DatosRegistroMedicoFormulario {
  readonly nombres: string;
  readonly cedula: string;
  readonly registro_msp: string;
  readonly especialidad: string;
  readonly centro_salud: string;
  readonly email: string;
}

export interface ResultadoValidacion {
  readonly valido: boolean;
  readonly mensajeError: string | null;
}

const REGEX_EMAIL = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

/** Valida cédula ecuatoriana de 10 dígitos con dígito verificador módulo 10. */
export function validarCedulaEcuatoriana(cedulaRaw: string): boolean {
  const cedula = cedulaRaw.trim();
  if (!/^\d{10}$/.test(cedula)) {
    return false;
  }

  const provincia = Number(cedula.slice(0, 2));
  const tercerDigito = Number(cedula[2]);
  const provinciaValida = (provincia >= 1 && provincia <= 24) || provincia === 30;
  if (!provinciaValida || tercerDigito >= 6) {
    return false;
  }

  const coeficientes = [2, 1, 2, 1, 2, 1, 2, 1, 2];
  let suma = 0;
  for (let i = 0; i < 9; i += 1) {
    let producto = Number(cedula[i]) * coeficientes[i];
    if (producto >= 10) {
      producto -= 9;
    }
    suma += producto;
  }

  const decenaSuperior = Math.ceil(suma / 10) * 10;
  const verificadorEsperado = (decenaSuperior - suma) % 10;
  return verificadorEsperado === Number(cedula[9]);
}

/** Valida correo y contraseña en el acceso profesional (Pantalla 02). */
export function validarCredencialesAcceso(email: string, password: string): ResultadoValidacion {
  if (!email.trim() || !REGEX_EMAIL.test(email.trim())) {
    return { valido: false, mensajeError: 'Ingresa un correo profesional válido.' };
  }
  if (password.trim().length < 6) {
    return { valido: false, mensajeError: 'La contraseña debe tener al menos 6 caracteres.' };
  }
  return { valido: true, mensajeError: null };
}

/** Valida el perfil profesional del Médico (Pantalla 03). */
export function validarPerfilMedico(datos: DatosRegistroMedicoFormulario): ResultadoValidacion {
  if (datos.nombres.trim().length < 3) {
    return { valido: false, mensajeError: 'Ingresa tus nombres y apellidos completos.' };
  }
  if (!validarCedulaEcuatoriana(datos.cedula)) {
    return {
      valido: false,
      mensajeError: 'Ingresa una cédula ecuatoriana válida de 10 dígitos.',
    };
  }
  if (datos.registro_msp.trim().length < 4) {
    return { valido: false, mensajeError: 'Ingresa tu número de Registro MSP.' };
  }
  if (!datos.especialidad.trim()) {
    return { valido: false, mensajeError: 'Selecciona tu especialidad médica.' };
  }
  if (datos.centro_salud.trim().length < 3) {
    return { valido: false, mensajeError: 'Ingresa tu consultorio o centro de salud.' };
  }
  if (!datos.email.trim() || !REGEX_EMAIL.test(datos.email.trim())) {
    return { valido: false, mensajeError: 'Ingresa un correo profesional válido.' };
  }
  return { valido: true, mensajeError: null };
}

/** Construye las 3 frases guiadas para el registro simulado de Huella Vocal (Pantalla 04). */
export function construirFrasesHuellaVocal(nombresMedico: string): readonly string[] {
  const nombreVisible = nombresMedico.trim() || 'Médico de guardia';
  return [
    `«Buenos días, soy ${nombreVisible}. Cuénteme qué síntomas presenta hoy.»`,
    '«Voy a tomar sus signos vitales y revisar si tiene alergias registradas.»',
    '«Le explicaré las indicaciones del tratamiento para que las siga en casa.»',
  ];
}
