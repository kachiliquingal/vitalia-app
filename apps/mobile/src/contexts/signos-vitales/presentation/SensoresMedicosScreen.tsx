import { useNavigation } from '@react-navigation/native';

import { CONTEXTO_SIGNOS_VITALES } from '@contexts/signos-vitales/domain';
import type { AppNavigationProp } from '@shared/navigation';
import { PrimaryButton } from '@shared/ui/atoms/PrimaryButton';
import { PlaceholderScreen } from '@shared/ui/templates/PlaceholderScreen';

/** Pantalla 10 · Sensores médicos (instrumentos clínicos y lectura de prueba). */
export function SensoresMedicosScreen() {
  const navigation = useNavigation<AppNavigationProp>();

  return (
    <PlaceholderScreen
      screenCode="10 · Sensores"
      title="Instrumentos clínicos"
      description="Termómetro, oxímetro SpO₂ y tensiómetro (simulados en esta fase) con lectura de prueba en vivo y acceso a ingreso manual."
      boundedContext={CONTEXTO_SIGNOS_VITALES}
    >
      <PrimaryButton
        label="Ingresar signos manualmente"
        onPress={() => navigation.navigate('SignosVitalesManuales')}
      />
      <PrimaryButton label="Volver" variant="neutral" onPress={() => navigation.goBack()} />
    </PlaceholderScreen>
  );
}
