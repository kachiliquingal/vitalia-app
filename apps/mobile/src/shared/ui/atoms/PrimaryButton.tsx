import { Pressable, StyleSheet, Text } from 'react-native';

import { minTouchTarget, radius, spacing, useAppTheme } from '@shared/theme';

interface PrimaryButtonProps {
  label: string;
  onPress: () => void;
  variant?: 'primary' | 'neutral' | 'danger';
}

/** Átomo · Botón clínico principal (Azul Vitalia), secundario (neutro) o crítico (Stop/alerta). */
export function PrimaryButton({ label, onPress, variant = 'primary' }: PrimaryButtonProps) {
  const { colors } = useAppTheme();

  const backgroundColor =
    variant === 'primary' ? colors.cta : variant === 'danger' ? colors.critical : colors.surface;
  const borderColor =
    variant === 'primary' ? colors.cta : variant === 'danger' ? colors.critical : colors.border;
  const textColor = variant === 'neutral' ? colors.text : colors.onCta;

  return (
    <Pressable
      accessibilityRole="button"
      onPress={onPress}
      style={({ pressed }) => [
        styles.base,
        {
          backgroundColor,
          borderColor,
          opacity: pressed ? 0.85 : 1,
        },
      ]}
    >
      <Text style={[styles.label, { color: textColor }]}>{label}</Text>
    </Pressable>
  );
}

const styles = StyleSheet.create({
  base: {
    minHeight: minTouchTarget,
    borderRadius: radius.button,
    borderWidth: 1,
    paddingHorizontal: spacing.xl,
    paddingVertical: spacing.sm,
    alignItems: 'center',
    justifyContent: 'center',
  },
  label: { fontSize: 16, fontWeight: '600', textAlign: 'center' },
});
