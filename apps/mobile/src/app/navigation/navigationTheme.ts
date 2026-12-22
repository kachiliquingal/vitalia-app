import { DarkTheme, DefaultTheme, type Theme } from '@react-navigation/native';

import { darkColors, lightColors } from '@shared/theme';

/** Tema de React Navigation alineado con los tokens de VITALIA (claro / oscuro). */
export function buildNavigationTheme(isDark: boolean): Theme {
  const base = isDark ? DarkTheme : DefaultTheme;
  const colors = isDark ? darkColors : lightColors;

  return {
    ...base,
    colors: {
      ...base.colors,
      primary: colors.selection,
      background: colors.background,
      card: colors.surface,
      text: colors.text,
      border: colors.border,
      notification: colors.critical,
    },
  };
}
