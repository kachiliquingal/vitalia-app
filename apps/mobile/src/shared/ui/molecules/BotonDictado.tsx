import { Mic } from 'lucide-react-native';
import { ActivityIndicator, Pressable, View } from 'react-native';

import { useAppTheme } from '@shared/theme';

import type { EstadoDictado } from './useDictadoSimulado';

export interface BotonDictadoProps {
  readonly estado: EstadoDictado;
  readonly onPress: () => void;
  /** `compacto` para cabeceras/inputs (Modal B, 07, 08, 15, 18); `prominente` para foco central. */
  readonly variante?: 'compacto' | 'prominente';
  readonly etiquetaAccesible?: string;
  readonly deshabilitado?: boolean;
}

const ETIQUETA_POR_ESTADO: Readonly<Record<EstadoDictado, string>> = {
  reposo: 'Dictar por voz',
  escuchando: 'Escuchando dictado, toca para detener',
  procesando: 'Procesando dictado',
};

/**
 * Molécula reutilizable · Botón de micrófono para dictado por voz (AJ-10).
 * Soporta los 3 estados obligatorios (`reposo`, `escuchando`, `procesando`)
 * usando NativeWind con tokens semánticos del tema y `useAppTheme()`.
 */
export function BotonDictado({
  estado,
  onPress,
  variante = 'compacto',
  etiquetaAccesible,
  deshabilitado = false,
}: BotonDictadoProps) {
  const { colors } = useAppTheme();
  const bloqueado = deshabilitado || estado === 'procesando';
  const esProminente = variante === 'prominente';
  const label = etiquetaAccesible ?? ETIQUETA_POR_ESTADO[estado];

  if (esProminente) {
    const anilloClass =
      estado === 'escuchando'
        ? 'h-20 w-20 items-center justify-center rounded-full border-2 border-brand bg-brand/20'
        : 'h-20 w-20 items-center justify-center rounded-full border border-brand/25 bg-brand/15';
    const nucleoClass =
      estado === 'escuchando'
        ? 'h-16 w-16 items-center justify-center rounded-full bg-brand-dark'
        : estado === 'procesando'
          ? 'h-16 w-16 items-center justify-center rounded-full bg-surface-elevated border border-brand/30'
          : 'h-16 w-16 items-center justify-center rounded-full bg-brand';

    return (
      <Pressable
        accessibilityRole="button"
        accessibilityLabel={label}
        accessibilityState={{ busy: estado === 'procesando', disabled: bloqueado }}
        disabled={bloqueado}
        onPress={onPress}
        className={anilloClass}
      >
        <View className={nucleoClass}>
          {estado === 'procesando' ? (
            <ActivityIndicator size="small" color={colors.primary} />
          ) : (
            <Mic color={colors.onCta} size={26} />
          )}
        </View>
      </Pressable>
    );
  }

  const compactoClass =
    estado === 'escuchando'
      ? 'h-11 w-11 items-center justify-center rounded-full border-2 border-brand bg-brand-dark'
      : estado === 'procesando'
        ? 'h-11 w-11 items-center justify-center rounded-full border border-brand/40 bg-surface-elevated'
        : 'h-11 w-11 items-center justify-center rounded-full border border-brand/30 bg-surface-elevated';

  return (
    <Pressable
      accessibilityRole="button"
      accessibilityLabel={label}
      accessibilityState={{ busy: estado === 'procesando', disabled: bloqueado }}
      disabled={bloqueado}
      onPress={onPress}
      hitSlop={6}
      className={compactoClass}
    >
      {estado === 'procesando' ? (
        <ActivityIndicator size="small" color={colors.primary} />
      ) : (
        <Mic color={estado === 'escuchando' ? colors.onCta : colors.primary} size={20} />
      )}
    </Pressable>
  );
}
