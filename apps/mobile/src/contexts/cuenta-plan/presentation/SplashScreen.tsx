import { useNavigation } from '@react-navigation/native';
import { useEffect } from 'react';
import { ActivityIndicator, StyleSheet, Text, View } from 'react-native';

import { CONTEXTO_CUENTA_PLAN } from '@contexts/cuenta-plan/domain';
import type { AppNavigationProp } from '@shared/navigation';
import { spacing, typography, useAppTheme } from '@shared/theme';
import { EcuadorAccentBar } from '@shared/ui/atoms/EcuadorAccentBar';
import { PrimaryButton } from '@shared/ui/atoms/PrimaryButton';

const SPLASH_DURATION_MS = 1200;

/** Pantalla 01 · Splash · Inicio. */
export function SplashScreen() {
  const navigation = useNavigation<AppNavigationProp>();
  const { colors } = useAppTheme();

  useEffect(() => {
    const timer = setTimeout(() => navigation.replace('Login'), SPLASH_DURATION_MS);
    return () => clearTimeout(timer);
  }, [navigation]);

  return (
    <View style={[styles.container, { backgroundColor: colors.background }]}>
      <View style={styles.center}>
        <Text style={[styles.brand, { color: colors.primary }]}>
          VITALIA<Text style={{ color: colors.accent }}>+</Text>
        </Text>
        <Text style={[styles.subtitle, { color: colors.textMuted }]}>
          Tú conecta, Kinti documenta · {CONTEXTO_CUENTA_PLAN}
        </Text>
        <ActivityIndicator color={colors.accent} style={styles.loader} />
        <PrimaryButton label="Ir a Iniciar sesión" onPress={() => navigation.replace('Login')} />
      </View>
      <EcuadorAccentBar />
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1 },
  center: {
    flex: 1,
    alignItems: 'center',
    justifyContent: 'center',
    gap: spacing.md,
    padding: spacing.lg,
  },
  brand: { ...typography.brand, letterSpacing: 3 },
  subtitle: { ...typography.label, textAlign: 'center' },
  loader: { marginVertical: spacing.sm },
});
