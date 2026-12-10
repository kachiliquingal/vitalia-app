import { PlaceholderScreen } from '@shared/ui/templates/PlaceholderScreen';

/**
 * Pestaña 2 · Resumen clínico.
 * Máximo 4 tarjetas: motivo, síntomas, alergias y posible diagnóstico.
 * Diseño: Figma v4 · pantalla 5.
 */
export function SummaryScreen() {
  return (
    <PlaceholderScreen
      title="Resumen clínico"
      description="Motivo de consulta, síntomas, alergias y posible diagnóstico, con validación médica."
      boundedContext="Atención Clínica Rural"
    />
  );
}
