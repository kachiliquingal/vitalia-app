import type { ReactNode } from 'react';
import { ScrollView, StyleSheet, Text, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import { radius, spacing, typography, useAppTheme } from '@shared/theme';

interface PlaceholderScreenProps {
  /** Código de referencia de Figma V3 (ej. "06 · Agenda" o "Modal A"). */
  screenCode?: string;
  title: string;
  description: string;
  /** Contexto delimitado (DDD) al que pertenece la pantalla. */
  boundedContext: string;
  children?: ReactNode;
}

/**
 * Plantilla marcador · Pantalla o modal navegable alineado a VITALIA+ Azul v3.
 * Usa exclusivamente tokens de `useAppTheme()` y admite desplazamiento
 * para navegar por los flujos exactos definidos en el prototipo.
 */
export function PlaceholderScreen({
  screenCode,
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
      <ScrollView contentContainerStyle={styles.scrollContent} showsVerticalScrollIndicator={false}>
        <View
          style={[styles.card, { backgroundColor: colors.surface, borderColor: colors.border }]}
        >
          <View
            style={[
              styles.badgePill,
              { backgroundColor: colors.surfaceElevated, borderColor: colors.border },
            ]}
          >
            <Text style={[styles.badge, { color: colors.primary }]}>
              {screenCode ? `${screenCode} · PROTOTIPO V3` : 'PROTOTIPO V3'}
            </Text>
          </View>
          <Text style={[styles.title, { color: colors.text }]}>{title}</Text>
          <Text style={[styles.description, { color: colors.textMuted }]}>{description}</Text>
          <Text style={[styles.context, { color: colors.textMuted }]}>
            Contexto: {boundedContext}
          </Text>
          {children ? <View style={styles.actions}>{children}</View> : null}
        </View>
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1 },
  scrollContent: {
    flexGrow: 1,
    justifyContent: 'center',
    padding: spacing.lg,
  },
  card: {
    borderRadius: radius.card,
    borderWidth: 1,
    padding: spacing.xl,
    gap: spacing.sm,
  },
  badgePill: {
    alignSelf: 'flex-start',
    borderRadius: radius.pill,
    borderWidth: 1,
    paddingHorizontal: spacing.md,
    paddingVertical: spacing.xs,
  },
  badge: { ...typography.cardHeader, letterSpacing: 0.6 },
  title: { ...typography.screenTitle, marginTop: spacing.xs },
  description: { fontSize: 15, lineHeight: 22 },
  context: { ...typography.label, marginTop: spacing.xs },
  actions: {
    marginTop: spacing.md,
    gap: spacing.sm,
  },
});
