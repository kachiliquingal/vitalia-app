import { PlaceholderScreen } from '@shared/ui/templates/PlaceholderScreen';

/**
 * Pestaña 3 · Cadena de frío.
 * Dos estados: preparar (selección de insumos) y monitoreo activo en tiempo real.
 * Diseño: Figma v4 · pantallas 6 y 7.
 */
export function ColdChainScreen() {
  return (
    <PlaceholderScreen
      title="Cadena de frío"
      description="Preparación de insumos y monitoreo térmico de los sensores ESP32 (rango 2–8 °C)."
      boundedContext="Monitoreo de Cadena de Frío"
    />
  );
}
