/**
 * Escala tipográfica · Sistema de Diseño VITALIA.
 * La familia oficial es Inter; mientras no se integre la fuente
 * (expo-font), se usa la fuente del sistema.
 */
export const typography = {
  brand: { fontSize: 40, fontWeight: '700' },
  screenTitle: { fontSize: 28, fontWeight: '700' },
  cardHeader: { fontSize: 13, fontWeight: '700', textTransform: 'uppercase' },
  body: { fontSize: 18, fontWeight: '400' },
  sensorValue: { fontSize: 54, fontWeight: '700' },
  subtitle: { fontSize: 20, fontWeight: '600' },
  label: { fontSize: 14, fontWeight: '500' },
} as const;
