import { Image, Text, View } from 'react-native';

const LOGO_ICONO = require('../../../../assets/brand/logo_icono.png');

export interface VitaliaLogoProps {
  readonly size?: 'sm' | 'md';
}

/**
 * Átomo · Marca VITALIA+ (isotipo oficial + wordmark tipográfico).
 * Se adapta a modo claro y oscuro usando los tokens `text-ink` y `text-brand`.
 */
export function VitaliaLogo({ size = 'md' }: VitaliaLogoProps) {
  const iconSize = size === 'sm' ? 30 : 38;
  const textClass =
    size === 'sm'
      ? 'text-lg font-extrabold tracking-wide'
      : 'text-2xl font-extrabold tracking-wide';

  return (
    <View className="flex-row items-center gap-2">
      <Image
        source={LOGO_ICONO}
        style={{ width: iconSize, height: iconSize }}
        resizeMode="contain"
        accessibilityIgnoresInvertColors
      />
      <Text className={`${textClass} text-ink`}>
        VITALIA<Text className="text-brand">+</Text>
      </Text>
    </View>
  );
}
