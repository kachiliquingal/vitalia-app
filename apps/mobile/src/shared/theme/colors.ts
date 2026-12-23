/**
 * Tokens de color · Sistema de Diseño VITALIA v4 (Kinti · Ecuador).
 * Fuente: Figma «VITALIA – Sistema de Diseño y Prototipo», zonas 1 (Identidad) y 2 (Atomic Design).
 *
 * Reglas del sistema:
 * - Blanco salud + Verde naturaleza como base; Azul para selección y frío.
 * - El rojo se usa EXCLUSIVAMENTE para Stop (■) y alertas críticas.
 * - El tricolor de Ecuador solo aparece como acento sutil en el borde inferior.
 */

/** Paleta base (valores tomados del diseño v4). */
export const palette = {
  verdeBosque: '#0B4C3E',
  verdeVitalia: '#00A878',
  esmeraldaVida: '#00C689',
  blancoSalud: '#FFFFFF',
  lienzoMenta: '#F4FAF7',
  azulSeleccion: '#1565C0',
  rojoCritico: '#D92D20',
  bosqueNocturno: '#071A16',
  amarilloEcuador: '#FFD100',
  azulEcuador: '#0038A8',
  rojoEcuador: '#CE1126',
} as const;

export interface ColorTokens {
  background: string;
  surface: string;
  surfaceElevated: string;
  primary: string;
  cta: string;
  onCta: string;
  accent: string;
  selection: string;
  critical: string;
  text: string;
  textMuted: string;
  border: string;
  tabInactive: string;
}

export const lightColors: ColorTokens = {
  background: palette.lienzoMenta,
  surface: palette.blancoSalud,
  surfaceElevated: '#E6F4EE',
  primary: palette.verdeBosque,
  cta: palette.verdeVitalia,
  onCta: palette.blancoSalud,
  accent: palette.esmeraldaVida,
  selection: palette.azulSeleccion,
  critical: palette.rojoCritico,
  text: '#092E26',
  textMuted: '#4A6B62',
  border: '#CFE3DA',
  tabInactive: '#7C958E',
};

export const darkColors: ColorTokens = {
  background: palette.bosqueNocturno,
  surface: '#0E2923',
  surfaceElevated: '#163B32',
  primary: '#EDF8F4',
  cta: palette.esmeraldaVida,
  onCta: palette.blancoSalud,
  accent: palette.esmeraldaVida,
  selection: palette.azulSeleccion,
  critical: palette.rojoCritico,
  text: '#EDF8F4',
  textMuted: '#8FB8AC',
  border: '#1E4B40',
  tabInactive: '#6F8F86',
};

/** Acento tricolor del borde inferior (Amarillo · Azul · Rojo). */
export const ecuadorAccent = [
  palette.amarilloEcuador,
  palette.azulEcuador,
  palette.rojoEcuador,
] as const;
