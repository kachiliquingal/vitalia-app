import type { NativeStackScreenProps } from '@react-navigation/native-stack';
import { useEffect } from 'react';
import { ActivityIndicator, StyleSheet, Text, View } from 'react-native';

import type { RootStackParamList } from '@app/navigation/types';
import { spacing, typography, useAppTheme } from '@shared/theme';
import { EcuadorAccentBar } from '@shared/ui/atoms/EcuadorAccentBar';

type Props = NativeStackScreenProps<RootStackParamList, 'Splash'>;

const SPLASH_DURATION_MS = 1500;

/** Pantalla 1 · Splash (carga). Diseño: Figma v4 · pantalla 1. */
export function SplashScreen({ navigation }: Props) {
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
          Asistente clínico rural · Ecuador
        </Text>
        <ActivityIndicator color={colors.accent} style={styles.loader} />
      </View>
      <EcuadorAccentBar />
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1 },
  center: { flex: 1, alignItems: 'center', justifyContent: 'center', gap: spacing.sm },
  brand: { ...typography.brand, letterSpacing: 3 },
  subtitle: { ...typography.label },
  loader: { marginTop: spacing.lg },
});
