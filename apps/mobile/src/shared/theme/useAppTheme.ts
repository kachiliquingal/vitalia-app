import { useColorScheme } from 'react-native';

import { darkColors, lightColors, type ColorTokens } from './colors';

export interface AppTheme {
  isDark: boolean;
  colors: ColorTokens;
}

/** Devuelve los tokens del tema activo (claro u oscuro) según el sistema. */
export function useAppTheme(): AppTheme {
  const isDark = useColorScheme() === 'dark';
  return { isDark, colors: isDark ? darkColors : lightColors };
}
