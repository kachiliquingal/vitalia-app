import { Pressable, Text } from 'react-native';

interface PrimaryButtonProps {
  label: string;
  onPress: () => void;
  variant?: 'primary' | 'neutral' | 'danger';
}

const CONTAINER_BY_VARIANT: Readonly<Record<NonNullable<PrimaryButtonProps['variant']>, string>> = {
  primary: 'bg-cta border-cta',
  danger: 'bg-critical border-critical',
  neutral: 'bg-surface border-edge',
};

const TEXT_BY_VARIANT: Readonly<Record<NonNullable<PrimaryButtonProps['variant']>, string>> = {
  primary: 'text-on-cta',
  danger: 'text-on-cta',
  neutral: 'text-ink',
};

/**
 * Átomo · Botón clínico principal (Azul Vitalia), secundario (neutro) o crítico.
 * Usa clases NativeWind con tokens semánticos (evita `style` en función en `Pressable`).
 */
export function PrimaryButton({ label, onPress, variant = 'primary' }: PrimaryButtonProps) {
  return (
    <Pressable
      accessibilityRole="button"
      onPress={onPress}
      className={`min-h-12 items-center justify-center rounded-button border px-6 py-2 active:opacity-85 ${CONTAINER_BY_VARIANT[variant]}`}
    >
      <Text className={`text-center text-base font-semibold ${TEXT_BY_VARIANT[variant]}`}>
        {label}
      </Text>
    </Pressable>
  );
}
