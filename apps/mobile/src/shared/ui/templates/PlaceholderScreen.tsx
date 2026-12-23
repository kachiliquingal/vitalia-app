import type { ReactNode } from 'react';
import { ScrollView, StyleSheet, Text, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import { radius, spacing, typography, useAppTheme } from '@shared/theme';
import { EcuadorAccentBar } from '@shared/ui/atoms/EcuadorAccentBar';

interface PlaceholderScreenProps {
  /** Código de referencia de Figma V3 (ej. "Pantalla 06" o "Modal A"). */
  screenCode?: string;
  title: string;
  description: string;
  /** Contexto delimitado (DDD) al que pertenece la pantalla. */
  boundedContext: string;
  children?: ReactNode;
}

/**
 * Plantilla marcador · Pantalla o modal navegable en construcción.
 * Usa exclusivamente tokens de `useAppTheme()` y admite desplazamiento
 * para mostrar acciones de navegación hacia pantallas y modales relacionados.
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
          <Text style={[styles.badge, { color: colors.selection }]}>
            {screenCode ? `${screenCode} · MARCADOR` : 'EN CONSTRUCCIÓN'}
          </Text>
          <Text style={[styles.title, { color: colors.text }]}>{title}</Text>
          <Text style={[styles.description, { color: colors.textMuted }]}>{description}</Text>
          <Text style={[styles.context, { color: colors.textMuted }]}>
            Contexto: {boundedContext}
          </Text>
          {children ? <View style={styles.actions}>{children}</View> : null}
        </View>
      </ScrollView>
      <EcuadorAccentBar />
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
  badge: { ...typography.cardHeader, letterSpacing: 0.8 },
  title: { ...typography.screenTitle },
  description: { fontSize: 16, lineHeight: 22 },
  context: { ...typography.label, marginTop: spacing.xs },
  actions: {
    marginTop: spacing.md,
    gap: spacing.sm,
  },
});
