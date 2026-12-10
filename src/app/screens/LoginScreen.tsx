import type { NativeStackScreenProps } from '@react-navigation/native-stack';
import { StyleSheet, Text, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import type { RootStackParamList } from '@app/navigation/types';
import { radius, spacing, typography, useAppTheme } from '@shared/theme';
import { EcuadorAccentBar } from '@shared/ui/atoms/EcuadorAccentBar';
import { PrimaryButton } from '@shared/ui/atoms/PrimaryButton';

type Props = NativeStackScreenProps<RootStackParamList, 'Login'>;

/**
 * Pantalla 2 · Iniciar sesión. Diseño: Figma v4 · pantalla 2.
 * Estructura base: aún no hay autenticación real; «Entrar» lleva a la app principal.
 */
export function LoginScreen({ navigation }: Props) {
  const { colors } = useAppTheme();

  return (
    <SafeAreaView style={[styles.container, { backgroundColor: colors.background }]}>
      <View style={styles.content}>
        <Text style={[styles.brand, { color: colors.primary }]}>
          VITALIA<Text style={{ color: colors.accent }}>+</Text>
        </Text>
        <View
          style={[styles.card, { backgroundColor: colors.surface, borderColor: colors.border }]}
        >
          <Text style={[styles.title, { color: colors.text }]}>Iniciar sesión</Text>
          <Text style={[styles.subtitle, { color: colors.textMuted }]}>
            Accede a tu espacio clínico seguro
          </Text>
          <Text style={[styles.note, { color: colors.selection }]}>
            Autenticación pendiente de implementar
          </Text>
          <PrimaryButton
            label="Entrar"
            onPress={() => navigation.replace('Main', { screen: 'Kinti' })}
          />
        </View>
      </View>
      <EcuadorAccentBar />
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1 },
  content: { flex: 1, justifyContent: 'center', padding: spacing.lg, gap: spacing.xl },
  brand: { fontSize: 28, fontWeight: '700', letterSpacing: 2, textAlign: 'center' },
  card: { borderRadius: radius.card, borderWidth: 1, padding: spacing.xl, gap: spacing.md },
  title: { ...typography.screenTitle },
  subtitle: { fontSize: 15 },
  note: { ...typography.label },
});
