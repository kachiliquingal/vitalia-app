/**
 * Tokens de color · Sistema de Diseño VITALIA+ Azul v3.
 * Fuente de verdad: `Prototipo/VITALIA+ · Diseño Clínico Completo v2 (Voz y Flujos)`.
 *
 * Reglas del sistema:
 * - Lienzo clínico claro + tarjetas blancas + Azul Vitalia para acción y selección.
 * - Morado exclusivo para distintivos y planes PRO.
 * - Rojo clínico reservado para detener Sesión de Escucha y Alertas de Signos.
 */

export const palette = {
  azulVitalia: '#1D4ED8',
  azulInteractivo: '#2563EB',
  azulMarino: '#1E3A8A',
  azulClaro: '#EFF6FF',
  azulCielo: '#60A5FA',
  moradoPro: '#5B21B6',
  moradoProSuave: '#F3E8FF',
  moradoProOscuro: '#2E1065',
  moradoProClaro: '#A78BFA',
  blanco: '#FFFFFF',
  lienzoClinico: '#F6F8FC',
  pizarraOscuro: '#0F172A',
  pizarraMedio: '#64748B',
  bordeSuave: '#E2E8F0',
  rojoClinico: '#DC2626',
  rojoSuave: '#FEF2F2',
  rojoClaro: '#F87171',
  rojoOscuro: '#450A0A',
  verdeClinico: '#059669',
  verdeClaro: '#34D399',
  nocheFondo: '#0B1220',
  nocheSuperficie: '#111B2E',
  nocheElevada: '#1A2742',
  nocheBorde: '#1E293B',
  nocheTexto: '#F8FAFC',
  nocheTextoSecundario: '#94A3B8',
} as const;

export interface ColorTokens {
  background: string;
  surface: string;
  surfaceElevated: string;
  primary: string;
  primaryDark: string;
  cta: string;
  onCta: string;
  accent: string;
  pro: string;
  proSoft: string;
  selection: string;
  critical: string;
  criticalSoft: string;
  success: string;
  text: string;
  textMuted: string;
  border: string;
  tabInactive: string;
}

export const lightColors: ColorTokens = {
  background: palette.lienzoClinico,
  surface: palette.blanco,
  surfaceElevated: palette.azulClaro,
  primary: palette.azulVitalia,
  primaryDark: palette.azulMarino,
  cta: palette.azulVitalia,
  onCta: palette.blanco,
  accent: palette.azulInteractivo,
  pro: palette.moradoPro,
  proSoft: palette.moradoProSuave,
  selection: palette.azulVitalia,
  critical: palette.rojoClinico,
  criticalSoft: palette.rojoSuave,
  success: palette.verdeClinico,
  text: palette.pizarraOscuro,
  textMuted: palette.pizarraMedio,
  border: palette.bordeSuave,
  tabInactive: palette.pizarraMedio,
};

export const darkColors: ColorTokens = {
  background: palette.nocheFondo,
  surface: palette.nocheSuperficie,
  surfaceElevated: palette.nocheElevada,
  primary: palette.azulCielo,
  primaryDark: palette.azulMarino,
  cta: palette.azulInteractivo,
  onCta: palette.blanco,
  accent: palette.azulCielo,
  pro: palette.moradoProClaro,
  proSoft: palette.moradoProOscuro,
  selection: palette.azulCielo,
  critical: palette.rojoClaro,
  criticalSoft: palette.rojoOscuro,
  success: palette.verdeClaro,
  text: palette.nocheTexto,
  textMuted: palette.nocheTextoSecundario,
  border: palette.nocheBorde,
  tabInactive: palette.nocheTextoSecundario,
};
