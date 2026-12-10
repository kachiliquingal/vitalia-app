import type { ReactNode } from 'react';
import { StyleSheet, Text, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import { radius, spacing, typography, useAppTheme } from '@shared/theme';
import { EcuadorAccentBar } from '@shared/ui/atoms/EcuadorAccentBar';

interface PlaceholderScreenProps {
  title: string;
  description: string;
  /** Contexto delimitado (DDD) al que pertenece la pantalla. */
  boundedContext: string;
  children?: ReactNode;
}

/**
 * Plantilla · Pantalla en construcción.
 * Mantiene la estructura visual del diseño v4 (lienzo, tarjeta, acento Ecuador)
 * mientras cada equipo implementa la pantalla real.
 */
export function PlaceholderScreen({
  title,
  description,
  boundedContext,
  children,
}: PlaceholderScreenProps) {
  const { colors } = useAppTheme();

  return (
    <SafeAreaView
      edges={['left', 'right']}
      style={[styles.container, { backgroundColor: colors.background }]}
    >
      <View style={styles.content}>
        <View
          style={[styles.card, { backgroundColor: colors.surface, borderColor: colors.border }]}
        >
          <Text style={[styles.badge, { color: colors.selection }]}>EN CONSTRUCCIÓN</Text>
          <Text style={[styles.title, { color: colors.text }]}>{title}</Text>
          <Text style={[styles.description, { color: colors.textMuted }]}>{description}</Text>
          <Text style={[styles.context, { color: colors.textMuted }]}>
            Contexto: {boundedContext}
          </Text>
          {children}
        </View>
      </View>
      <EcuadorAccentBar />
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1 },
  content: { flex: 1, justifyContent: 'center', padding: spacing.lg },
  card: {
    borderRadius: radius.card,
    borderWidth: 1,
    padding: spacing.xl,
    gap: spacing.sm,
  },
  badge: { ...typography.cardHeader, letterSpacing: 0.8 },
  title: { ...typography.screenTitle },
  description: { fontSize: 16, lineHeight: 22 },
  context: { ...typography.label, marginTop: spacing.sm },
});
