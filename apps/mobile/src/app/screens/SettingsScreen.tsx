import type { NativeStackScreenProps } from '@react-navigation/native-stack';
import { Text } from 'react-native';

import type { RootStackParamList } from '@app/navigation/types';
import { spacing, useAppTheme } from '@shared/theme';
import { PrimaryButton } from '@shared/ui/atoms/PrimaryButton';
import { PlaceholderScreen } from '@shared/ui/templates/PlaceholderScreen';

type Props = NativeStackScreenProps<RootStackParamList, 'Settings'>;

/** Pantalla 8 · Configuración (⚙️). Diseño: Figma v4 · pantalla 8. */
export function SettingsScreen({ navigation }: Props) {
  const { colors, isDark } = useAppTheme();

  return (
    <PlaceholderScreen
      title="Configuración"
      description="Perfil clínico, cuenta, apariencia (claro / oscuro) e idioma de consulta."
      boundedContext="Aplicación (transversal)"
    >
      <Text style={{ color: colors.textMuted, marginBottom: spacing.sm }}>
        Tema actual: {isDark ? 'Modo oscuro' : 'Modo claro'} (según el sistema)
      </Text>
      <PrimaryButton
        label="Cerrar sesión"
        variant="neutral"
        onPress={() => navigation.reset({ index: 0, routes: [{ name: 'Login' }] })}
      />
    </PlaceholderScreen>
  );
}
