import { useNavigation } from '@react-navigation/native';

import { CONTEXTO_ASISTENCIA_KINTI } from '@contexts/asistencia-kinti/domain';
import type { AppNavigationProp } from '@shared/navigation';
import { PrimaryButton } from '@shared/ui/atoms/PrimaryButton';
import { PlaceholderScreen } from '@shared/ui/templates/PlaceholderScreen';

/** Pantalla 14 · Transcripción rápida por Turnos y Lecturas de Signos. */
export function TranscripcionRapidaScreen() {
  const navigation = useNavigation<AppNavigationProp>();

  return (
    <PlaceholderScreen
      screenCode="Pantalla 14"
      title="Transcripción rápida"
      description="Turnos por hablante, cambio manual de Turno, indicador «Kinti está procesando» y Lecturas/Alertas de Signos."
      boundedContext={CONTEXTO_ASISTENCIA_KINTI}
    >
      <PrimaryButton
        label="Pasar a Diálogo de Cierre (16)"
        onPress={() => navigation.navigate('DialogoCierre')}
      />
      <PrimaryButton
        label="Registrar Lecturas manuales (15)"
        variant="neutral"
        onPress={() => navigation.navigate('SignosVitalesManuales')}
      />
      <PrimaryButton
        label="Confirmar finalizar Consulta (Modal C)"
        variant="neutral"
        onPress={() => navigation.navigate('ConfirmarFinalizarModal')}
      />
    </PlaceholderScreen>
  );
}
