import { Text, View } from 'react-native';

export interface BarraProgresoPasosProps {
  readonly pasoActual: 1 | 2 | 3;
  readonly totalPasos?: 3;
}

/**
 * Barra de progreso segmentada (1 de 3, 2 de 3, 3 de 3) fiel al prototipo V3
 * para el flujo de registro y perfil de voz del Médico (pantallas 03–05).
 */
export function BarraProgresoPasos({ pasoActual, totalPasos = 3 }: BarraProgresoPasosProps) {
  const segmentos = Array.from({ length: totalPasos }, (_, index) => index + 1);

  return (
    <View className="gap-2">
      <View className="flex-row items-center justify-end">
        <Text className="text-xs font-medium text-ink-muted">
          {pasoActual} de {totalPasos}
        </Text>
      </View>
      <View className="flex-row gap-2">
        {segmentos.map((segmento) => (
          <View
            key={segmento}
            className={
              segmento <= pasoActual
                ? 'h-1.5 flex-1 rounded-full bg-brand'
                : 'h-1.5 flex-1 rounded-full bg-edge'
            }
          />
        ))}
      </View>
    </View>
  );
}
