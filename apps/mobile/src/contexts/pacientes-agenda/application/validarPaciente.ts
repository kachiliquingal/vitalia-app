/**
 * Reglas de validación y utilidades de aplicación para Pacientes y Consentimiento (PF-34).
 * Vive en `application/` para mantener las pantallas libres de lógica de negocio.
 */
import type { SexoTipo } from '@contexts/pacientes-agenda/domain';
import type { IdiomaTipo, IsoDateString } from '@shared/kernel';

/** Texto obligatorio aprobado en Acta 03 y PF-34 (LOPDP). */
export const MENSAJE_CONSENTIMIENTO_OBLIGATORIO = 'Sin esta autorización no se puede usar VITALIA+';

export const GRUPOS_SANGUINEOS = [
  'Sin registro',
  'O+',
  'O-',
  'A+',
  'A-',
  'B+',
  'B-',
  'AB+',
  'AB-',
] as const;

export const ALERGIAS_COMUNES = ['Penicilina'] as const;
export const ENFERMEDADES_CRONICAS_COMUNES = ['Hipertensión', 'Diabetes', 'Asma'] as const;

export interface BorradorDatosBasicos {
  readonly nombres: string;
  readonly cedula: string;
  readonly fechaNacimientoTexto: string; // DD/MM/AAAA
  readonly sexo: SexoTipo;
  readonly telefonoEmergencia: string;
  readonly idioma: IdiomaTipo;
}

export interface BorradorAntecedentes {
  readonly grupoSanguineo: string;
  readonly pesoKgTexto: string;
  readonly tallaMTexto: string;
  readonly alergias: readonly string[];
  readonly sinAlergias: boolean;
  readonly enfermedadesCronicas: readonly string[];
  readonly sinEnfermedadesCronicas: boolean;
  readonly medicacionHabitual: string;
  readonly consentimientoAudio: boolean;
}

export interface BorradorNuevoPaciente extends BorradorDatosBasicos, BorradorAntecedentes {
  readonly editandoPacienteId: string | null;
}

export interface ResultadoValidacionPaciente {
  readonly valido: boolean;
  readonly mensajeError: string | null;
}

export const BORRADOR_PACIENTE_INICIAL: BorradorNuevoPaciente = {
  editandoPacienteId: null,
  nombres: '',
  cedula: '',
  fechaNacimientoTexto: '',
  sexo: 'masculino',
  telefonoEmergencia: '',
  idioma: 'kichwa',
  grupoSanguineo: '',
  pesoKgTexto: '',
  tallaMTexto: '',
  alergias: [],
  sinAlergias: false,
  enfermedadesCronicas: [],
  sinEnfermedadesCronicas: false,
  medicacionHabitual: '',
  consentimientoAudio: false,
};

export const DATOS_DICTADO_PASO_1_SIMULADO: Partial<BorradorDatosBasicos> = {
  nombres: 'Carlos Andrés Andrade Mera',
  cedula: '1710034065',
  fechaNacimientoTexto: '14/05/1994',
  sexo: 'masculino',
  telefonoEmergencia: '0994821103',
  idioma: 'kichwa',
};

export const TEXTO_DICTADO_PASO_2_SIMULADO = 'Salbutamol inhalador (SOS)';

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

/** Convierte `DD/MM/AAAA` a `YYYY-MM-DD` validando calendario real y fecha no futura. */
export function parsearFechaNacimientoDisplay(
  fechaTexto: string,
  referencia: Date = new Date(),
): IsoDateString | null {
  const match = /^(\d{2})\/(\d{2})\/(\d{4})$/.exec(fechaTexto.trim());
  if (!match) {
    return null;
  }

  const dia = Number(match[1]);
  const mes = Number(match[2]);
  const anio = Number(match[3]);

  if (anio < 1900 || mes < 1 || mes > 12 || dia < 1 || dia > 31) {
    return null;
  }

  const fecha = new Date(anio, mes - 1, dia);
  if (
    fecha.getFullYear() !== anio ||
    fecha.getMonth() !== mes - 1 ||
    fecha.getDate() !== dia ||
    fecha > referencia
  ) {
    return null;
  }

  return `${match[3]}-${match[2]}-${match[1]}`;
}

/** Convierte `YYYY-MM-DD` a `DD/MM/AAAA` para edición en pantalla 07. */
export function formatearFechaNacimientoDisplay(fechaIso: IsoDateString): string {
  const [anio, mes, dia] = fechaIso.split('-');
  if (!anio || !mes || !dia) {
    return '';
  }
  return `${dia}/${mes}/${anio}`;
}

/** Valida Paso 1 (`NuevoPacienteDatosScreen · 07`). */
export function validarDatosBasicosPaciente(
  datos: BorradorDatosBasicos,
  cedulasRegistradas: readonly string[],
): ResultadoValidacionPaciente {
  if (datos.nombres.trim().length < 3) {
    return { valido: false, mensajeError: 'Ingresa los nombres y apellidos del Paciente.' };
  }
  if (!validarCedulaEcuatoriana(datos.cedula)) {
    return {
      valido: false,
      mensajeError: 'Ingresa una cédula ecuatoriana válida de 10 dígitos.',
    };
  }
  if (cedulasRegistradas.includes(datos.cedula.trim())) {
    return {
      valido: false,
      mensajeError: 'Ya existe un Paciente registrado con ese número de cédula.',
    };
  }
  if (!parsearFechaNacimientoDisplay(datos.fechaNacimientoTexto)) {
    return {
      valido: false,
      mensajeError: 'Ingresa una fecha de nacimiento válida con formato DD/MM/AAAA.',
    };
  }
  return { valido: true, mensajeError: null };
}

/** Parsea número decimal aceptando coma o punto y redondeando a 2 decimales (como core-api). */
export function parsearDecimalOpcional(texto: string): number | null {
  const limpio = texto.trim().replace(',', '.');
  if (!limpio) {
    return null;
  }
  const numero = Number(limpio);
  return Number.isFinite(numero) ? Math.round(numero * 100) / 100 : Number.NaN;
}

/** Valida Paso 2 (`NuevoPacienteConsentimientoScreen · 08`), incluyendo regla LOPDP obligatoria. */
export function validarAntecedentesYConsentimiento(
  datos: BorradorAntecedentes,
): ResultadoValidacionPaciente {
  if (!datos.sinAlergias && datos.alergias.length === 0) {
    return {
      valido: false,
      mensajeError: 'Indica las alergias conocidas del Paciente o marca «Ninguna».',
    };
  }

  const peso = parsearDecimalOpcional(datos.pesoKgTexto);
  if (peso !== null && (Number.isNaN(peso) || peso <= 0 || peso >= 500)) {
    return { valido: false, mensajeError: 'El peso debe ser un valor entre 0,1 y 499 kg.' };
  }

  const talla = parsearDecimalOpcional(datos.tallaMTexto);
  if (talla !== null && (Number.isNaN(talla) || talla <= 0.3 || talla >= 2.6)) {
    return { valido: false, mensajeError: 'La talla debe expresarse en metros (ej. 1.71).' };
  }

  if (!datos.consentimientoAudio) {
    return { valido: false, mensajeError: MENSAJE_CONSENTIMIENTO_OBLIGATORIO };
  }

  return { valido: true, mensajeError: null };
}

/** Genera el siguiente número de Historia Clínica (`HC-0005`, `HC-0006`...). */
export function generarSiguienteNumeroHc(numerosExistentes: readonly string[]): string {
  const maximo = numerosExistentes.reduce((mayor, actual) => {
    const match = /^HC-(\d+)$/.exec(actual.trim());
    if (!match) {
      return mayor;
    }
    return Math.max(mayor, Number(match[1]));
  }, 0);
  return `HC-${String(maximo + 1).padStart(4, '0')}`;
}

/** Obtiene 2 iniciales para el avatar del Expediente del Paciente. */
export function obtenerInicialesPaciente(nombres: string): string {
  const partes = nombres.trim().split(/\s+/).filter(Boolean);
  if (partes.length === 0) {
    return 'PA';
  }
  if (partes.length === 1) {
    return partes[0].slice(0, 2).toUpperCase();
  }
  return `${partes[0][0]}${partes[partes.length - 1][0]}`.toUpperCase();
}
