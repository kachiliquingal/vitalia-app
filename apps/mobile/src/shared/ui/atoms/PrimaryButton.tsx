import { Pressable, StyleSheet, Text } from 'react-native';

import { minTouchTarget, radius, spacing, useAppTheme } from '@shared/theme';

interface PrimaryButtonProps {
  label: string;
  onPress: () => void;
  variant?: 'primary' | 'neutral';
}

/** Átomo · Botón principal (CTA Verde) o neutro. */
export function PrimaryButton({ label, onPress, variant = 'primary' }: PrimaryButtonProps) {
  const { colors } = useAppTheme();
  const isPrimary = variant === 'primary';

  return (
    <Pressable
      accessibilityRole="button"
      onPress={onPress}
      style={({ pressed }) => [
        styles.base,
        {
          backgroundColor: isPrimary ? colors.cta : colors.surface,
          borderColor: isPrimary ? colors.cta : colors.border,
          opacity: pressed ? 0.85 : 1,
        },
      ]}
    >
      <Text style={[styles.label, { color: isPrimary ? colors.onCta : colors.text }]}>{label}</Text>
    </Pressable>
  );
}

const styles = StyleSheet.create({
  base: {
    minHeight: minTouchTarget,
    borderRadius: radius.pill,
    borderWidth: 1,
    paddingHorizontal: spacing.xl,
    alignItems: 'center',
    justifyContent: 'center',
  },
  label: { fontSize: 16, fontWeight: '700' },
});
