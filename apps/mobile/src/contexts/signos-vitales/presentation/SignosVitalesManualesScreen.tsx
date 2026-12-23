import { useNavigation } from '@react-navigation/native';

import { CONTEXTO_SIGNOS_VITALES } from '@contexts/signos-vitales/domain';
import type { AppNavigationProp } from '@shared/navigation';
import { PrimaryButton } from '@shared/ui/atoms/PrimaryButton';
import { PlaceholderScreen } from '@shared/ui/templates/PlaceholderScreen';

/** Pantalla 15 · Signos vitales (registro manual con nota clínica opcional). */
export function SignosVitalesManualesScreen() {
  const navigation = useNavigation<AppNavigationProp>();

  return (
    <PlaceholderScreen
      screenCode="15 · Manual"
      title="Signos vitales"
      description="Temperatura, SpO₂, presión sistólica/diastólica, frecuencia cardíaca, peso, nota clínica opcional y Alerta de Signos (ej. fiebre 38,4 °C)."
      boundedContext={CONTEXTO_SIGNOS_VITALES}
    >
      <PrimaryButton label="Guardar signos" onPress={() => navigation.goBack()} />
      <PrimaryButton
        label="Ir a Resumen final (17)"
        variant="neutral"
        onPress={() => navigation.navigate('ResumenClinico')}
      />
    </PlaceholderScreen>
  );
}
