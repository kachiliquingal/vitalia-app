import { useNavigation } from '@react-navigation/native';
import { StyleSheet, Text, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import type { AppNavigationProp } from '@shared/navigation';
import { spacing, typography, useAppTheme } from '@shared/theme';
import { PrimaryButton } from '@shared/ui/atoms/PrimaryButton';

/** Pantalla 01 · Splash · Inicio (Prototipo V3: logo, lema y botón «Comenzar»). */
export function SplashScreen() {
  const navigation = useNavigation<AppNavigationProp>();
  const { colors } = useAppTheme();

  return (
    <SafeAreaView style={[styles.container, { backgroundColor: colors.surface }]}>
      <View style={styles.center}>
        <Text style={[styles.brand, { color: colors.text }]}>
          VITALIA<Text style={{ color: colors.primary }}>+</Text>
        </Text>
        <Text style={[styles.tagline, { color: colors.text }]}>Tú conecta, Kinti documenta.</Text>
        <Text style={[styles.subtitle, { color: colors.textMuted }]}>
          Asistente clínico por voz, sensores médicos e intérprete intercultural en tiempo real.
        </Text>
      </View>

      <View style={styles.footer}>
        <PrimaryButton label="Comenzar" onPress={() => navigation.replace('Login')} />
        <Text style={[styles.legal, { color: colors.textMuted }]}>
          Cumplimiento LOPDP · Datos clínicos cifrados
        </Text>
      </View>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, justifyContent: 'space-between', padding: spacing.xl },
  center: {
    flex: 1,
    alignItems: 'center',
    justifyContent: 'center',
    gap: spacing.sm,
  },
  brand: { ...typography.brand, letterSpacing: 1.5 },
  tagline: { ...typography.subtitle, textAlign: 'center', marginTop: spacing.sm },
  subtitle: { fontSize: 15, lineHeight: 22, textAlign: 'center', maxWidth: 320 },
  footer: { gap: spacing.md, paddingBottom: spacing.md },
  legal: { ...typography.label, textAlign: 'center' },
});
