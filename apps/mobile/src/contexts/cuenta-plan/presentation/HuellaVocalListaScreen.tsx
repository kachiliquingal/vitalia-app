import { useNavigation } from '@react-navigation/native';

import { CONTEXTO_CUENTA_PLAN } from '@contexts/cuenta-plan/domain';
import type { AppNavigationProp } from '@shared/navigation';
import { PrimaryButton } from '@shared/ui/atoms/PrimaryButton';
import { PlaceholderScreen } from '@shared/ui/templates/PlaceholderScreen';

/** Pantalla 05 · Huella Vocal lista y bienvenida al espacio clínico. */
export function HuellaVocalListaScreen() {
  const navigation = useNavigation<AppNavigationProp>();

  return (
    <PlaceholderScreen
      screenCode="Pantalla 05"
      title="Huella Vocal lista"
      description="Confirmación del perfil de voz del Médico y Pausa de Silencio activa para iniciar Consultas."
      boundedContext={CONTEXTO_CUENTA_PLAN}
    >
      <PrimaryButton
        label="Ir a la Agenda del día (06)"
        onPress={() => navigation.replace('Main', { screen: 'Agenda' })}
      />
    </PlaceholderScreen>
  );
}
