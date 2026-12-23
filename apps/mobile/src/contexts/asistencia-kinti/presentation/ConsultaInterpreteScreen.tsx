import { useNavigation } from '@react-navigation/native';

import { CONTEXTO_ASISTENCIA_KINTI } from '@contexts/asistencia-kinti/domain';
import type { AppNavigationProp } from '@shared/navigation';
import { PrimaryButton } from '@shared/ui/atoms/PrimaryButton';
import { PlaceholderScreen } from '@shared/ui/templates/PlaceholderScreen';

/** Pantalla 13 · Consulta en Modo intérprete (Kichwa ↔ Español) con Alerta de Signos. */
export function ConsultaInterpreteScreen() {
  const navigation = useNavigation<AppNavigationProp>();

  return (
    <PlaceholderScreen
      screenCode="Pantalla 13"
      title="Intérprete Kichwa + Alerta"
      description="Sesión de Escucha en modo interprete por Turnos con cambio manual de hablante y Alertas de Signos pendientes de validación."
      boundedContext={CONTEXTO_ASISTENCIA_KINTI}
    >
      <PrimaryButton
        label="Ver Transcripción rápida (14)"
        onPress={() => navigation.navigate('TranscripcionRapida')}
      />
      <PrimaryButton
        label="Registrar Lecturas manuales (15)"
        variant="neutral"
        onPress={() => navigation.navigate('SignosVitalesManuales')}
      />
      <PrimaryButton
        label="Finalizar Sesión de Escucha (Modal C)"
        variant="neutral"
        onPress={() => navigation.navigate('ConfirmarFinalizarModal')}
      />
    </PlaceholderScreen>
  );
}
