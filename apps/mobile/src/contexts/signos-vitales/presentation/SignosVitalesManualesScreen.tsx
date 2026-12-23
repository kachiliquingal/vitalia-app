import { useNavigation } from '@react-navigation/native';

import { CONTEXTO_SIGNOS_VITALES } from '@contexts/signos-vitales/domain';
import type { AppNavigationProp } from '@shared/navigation';
import { PrimaryButton } from '@shared/ui/atoms/PrimaryButton';
import { PlaceholderScreen } from '@shared/ui/templates/PlaceholderScreen';

/** Pantalla 15 · Registro manual de Lecturas de Signos. */
export function SignosVitalesManualesScreen() {
  const navigation = useNavigation<AppNavigationProp>();

  return (
    <PlaceholderScreen
      screenCode="Pantalla 15"
      title="Signos vitales manuales"
      description="Registro manual de Lectura de Signos con Origen manual y detección de Alertas de Signos."
      boundedContext={CONTEXTO_SIGNOS_VITALES}
    >
      <PrimaryButton
        label="Ir a Resumen Clínico (17)"
        onPress={() => navigation.navigate('ResumenClinico')}
      />
      <PrimaryButton label="Volver" variant="neutral" onPress={() => navigation.goBack()} />
    </PlaceholderScreen>
  );
}
