import { useNavigation } from '@react-navigation/native';

import { CONTEXTO_ASISTENCIA_KINTI } from '@contexts/asistencia-kinti/domain';
import type { AppNavigationProp } from '@shared/navigation';
import { PrimaryButton } from '@shared/ui/atoms/PrimaryButton';
import { PlaceholderScreen } from '@shared/ui/templates/PlaceholderScreen';

/** Pantalla 16 · Diálogo de Cierre · Kinti ↔ Médico. */
export function DialogoCierreScreen() {
  const navigation = useNavigation<AppNavigationProp>();

  return (
    <PlaceholderScreen
      screenCode="Pantalla 16"
      title="Diálogo de Cierre · Kinti ↔ Médico"
      description="Conversación de cierre con Kinti para completar el Borrador de Resumen antes de la Validación Médica."
      boundedContext={CONTEXTO_ASISTENCIA_KINTI}
    >
      <PrimaryButton
        label="Revisar Resumen Clínico (17)"
        onPress={() => navigation.navigate('ResumenClinico')}
      />
      <PrimaryButton label="Volver" variant="neutral" onPress={() => navigation.goBack()} />
    </PlaceholderScreen>
  );
}
