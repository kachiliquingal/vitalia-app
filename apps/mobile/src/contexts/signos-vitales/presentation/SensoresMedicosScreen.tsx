import { useNavigation } from '@react-navigation/native';

import { CONTEXTO_SIGNOS_VITALES } from '@contexts/signos-vitales/domain';
import type { AppNavigationProp } from '@shared/navigation';
import { PrimaryButton } from '@shared/ui/atoms/PrimaryButton';
import { PlaceholderScreen } from '@shared/ui/templates/PlaceholderScreen';

/** Pantalla 10 · Sensores médicos (lecturas simuladas y estado). */
export function SensoresMedicosScreen() {
  const navigation = useNavigation<AppNavigationProp>();

  return (
    <PlaceholderScreen
      screenCode="Pantalla 10"
      title="Sensores médicos"
      description="Lecturas de Signos Vitales desde sensores simulados (temperatura, SpO₂, presión y pulso) pendientes de Validación de Lectura."
      boundedContext={CONTEXTO_SIGNOS_VITALES}
    >
      <PrimaryButton
        label="Ingresar Lecturas manuales (15)"
        onPress={() => navigation.navigate('SignosVitalesManuales')}
      />
      <PrimaryButton label="Volver" variant="neutral" onPress={() => navigation.goBack()} />
    </PlaceholderScreen>
  );
}
