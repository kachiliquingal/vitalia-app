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
      screenCode="16 · Diálogo"
      title="Kinti te habla · Interrumpe para ajustar"
      description="Sesión privada Kinti ↔ Médico para revisar el Borrador de Resumen y ajustar datos antes de la Validación Médica."
      boundedContext={CONTEXTO_ASISTENCIA_KINTI}
    >
      <PrimaryButton
        label="Finalizar conversación"
        onPress={() => navigation.navigate('ResumenClinico')}
      />
      <PrimaryButton
        label="Consultar Transcripción (14)"
        variant="neutral"
        onPress={() => navigation.navigate('TranscripcionRapida')}
      />
    </PlaceholderScreen>
  );
}
