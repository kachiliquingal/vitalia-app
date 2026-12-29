import { ActivityIndicator, Pressable, Text, View } from 'react-native';

import { useAppTheme } from '@shared/theme';

import type { EstadoDictado } from './useDictadoSimulado';

export interface EstadoDictadoBannerProps {
  readonly estado: EstadoDictado;
  readonly textoInsertadoReciente?: boolean;
  readonly onDetener?: () => void;
}

/**
 * Molécula reutilizable · Indicador de estado del dictado simulado.
 * Acompaña al `BotonDictado` mostrando retroalimentación clara en cada estado.
 */
export function EstadoDictadoBanner({
  estado,
  textoInsertadoReciente = false,
  onDetener,
}: EstadoDictadoBannerProps) {
  const { colors } = useAppTheme();

  if (estado === 'escuchando') {
    return (
      <View
        accessibilityLiveRegion="polite"
        className="flex-row items-center justify-between gap-2 rounded-row border border-brand/30 bg-surface-elevated px-3.5 py-2.5"
      >
        <View className="flex-1 flex-row items-center gap-2">
          <View className="h-2.5 w-2.5 rounded-full bg-brand" />
          <Text className="flex-1 text-xs font-medium text-ink">
            Escuchando dictado simulado… toca el micrófono para finalizar.
          </Text>
        </View>
        {onDetener ? (
          <Pressable
            accessibilityRole="button"
            onPress={onDetener}
            className="rounded-full bg-brand px-3 py-1"
          >
            <Text className="text-xs font-semibold text-on-cta">Finalizar</Text>
          </Pressable>
        ) : null}
      </View>
    );
  }

  if (estado === 'procesando') {
    return (
      <View
        accessibilityLiveRegion="polite"
        className="flex-row items-center gap-2.5 rounded-row border border-edge bg-surface-elevated px-3.5 py-2.5"
      >
        <ActivityIndicator size="small" color={colors.primary} />
        <Text className="flex-1 text-xs font-medium text-ink-muted">Procesando texto dictado…</Text>
      </View>
    );
  }

  if (textoInsertadoReciente) {
    return (
      <View
        accessibilityLiveRegion="polite"
        className="rounded-row border border-success/30 bg-surface-elevated px-3.5 py-2"
      >
        <Text className="text-xs font-medium text-success">
          Texto dictado insertado. Puedes revisarlo y editarlo libremente.
        </Text>
      </View>
    );
  }

  return null;
}
