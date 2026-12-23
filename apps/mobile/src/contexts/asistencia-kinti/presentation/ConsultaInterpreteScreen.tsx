import { useNavigation } from '@react-navigation/native';

import { CONTEXTO_ASISTENCIA_KINTI } from '@contexts/asistencia-kinti/domain';
import type { AppNavigationProp } from '@shared/navigation';
import { PrimaryButton } from '@shared/ui/atoms/PrimaryButton';
import { PlaceholderScreen } from '@shared/ui/templates/PlaceholderScreen';

/** Pantalla 13 · Intérprete Kichwa + Alerta de Signos. */
export function ConsultaInterpreteScreen() {
  const navigation = useNavigation<AppNavigationProp>();

  return (
    <PlaceholderScreen
      screenCode="13 · Intérprete"
      title="Traduciendo al paciente..."
      description="Modo de Consulta interprete (Kichwa ↔ Español) por Turnos, cambio manual de Turno, tarjeta de Lecturas y Alerta de Signos (ej. fiebre 38,4 °C)."
      boundedContext={CONTEXTO_ASISTENCIA_KINTI}
    >
      <PrimaryButton
        label="Ver Transcripción en vivo (14)"
        onPress={() => navigation.navigate('TranscripcionRapida')}
      />
      <PrimaryButton
        label="Ingresar Signos vitales manuales (15)"
        variant="neutral"
        onPress={() => navigation.navigate('SignosVitalesManuales')}
      />
      <PrimaryButton
        label="Detener y finalizar consulta (Modal C)"
        variant="danger"
        onPress={() => navigation.navigate('ConfirmarFinalizarModal')}
      />
    </PlaceholderScreen>
  );
}
