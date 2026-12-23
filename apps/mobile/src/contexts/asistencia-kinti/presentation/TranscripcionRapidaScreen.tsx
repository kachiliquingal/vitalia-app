import { useNavigation } from '@react-navigation/native';

import { CONTEXTO_ASISTENCIA_KINTI } from '@contexts/asistencia-kinti/domain';
import type { AppNavigationProp } from '@shared/navigation';
import { PrimaryButton } from '@shared/ui/atoms/PrimaryButton';
import { PlaceholderScreen } from '@shared/ui/templates/PlaceholderScreen';

/** Pantalla 14 · Transcripción rápida en vivo (Turnos y marca de Alerta de Signos). */
export function TranscripcionRapidaScreen() {
  const navigation = useNavigation<AppNavigationProp>();

  return (
    <PlaceholderScreen
      screenCode="14 · En vivo"
      title="Transcripción"
      description="Turnos por hablante (Médico / Paciente), idioma Kichwa ↔ Español, cambio manual de Turno y marca de sensor (ej. fiebre 38,4 °C)."
      boundedContext={CONTEXTO_ASISTENCIA_KINTI}
    >
      <PrimaryButton
        label="Detener y finalizar consulta (Modal C)"
        variant="danger"
        onPress={() => navigation.navigate('ConfirmarFinalizarModal')}
      />
      <PrimaryButton
        label="Volver a Consulta en vivo"
        variant="neutral"
        onPress={() => navigation.goBack()}
      />
    </PlaceholderScreen>
  );
}
