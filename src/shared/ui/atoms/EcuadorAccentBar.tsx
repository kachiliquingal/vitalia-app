import { StyleSheet, View } from 'react-native';

import { ecuadorAccent } from '@shared/theme';

/** Átomo · Barra tricolor discreta del borde inferior (acento Ecuador). */
export function EcuadorAccentBar() {
  return (
    <View style={styles.row} accessibilityElementsHidden importantForAccessibility="no">
      <View style={[styles.segment, styles.wide, { backgroundColor: ecuadorAccent[0] }]} />
      <View style={[styles.segment, { backgroundColor: ecuadorAccent[1] }]} />
      <View style={[styles.segment, { backgroundColor: ecuadorAccent[2] }]} />
    </View>
  );
}

const styles = StyleSheet.create({
  row: { flexDirection: 'row', height: 4, width: '100%' },
  segment: { flex: 1 },
  wide: { flex: 2 },
});
