import { useNavigation } from '@react-navigation/native';

import type { AppNavigationProp } from '@shared/navigation';
import { PrimaryButton } from '@shared/ui/atoms/PrimaryButton';
import { PlaceholderScreen } from '@shared/ui/templates/PlaceholderScreen';

/** Pantalla 22 · Sin conexión a internet (transversal · P1). */
export function SinConexionScreen() {
  const navigation = useNavigation<AppNavigationProp>();

  return (
    <PlaceholderScreen
      screenCode="Pantalla 22"
      title="Sin conexión a internet"
      description="Aviso transversal cuando el dispositivo pierde conectividad. VITALIA+ requiere conexión activa para continuar la Consulta."
      boundedContext="Aplicación (transversal)"
    >
      <PrimaryButton label="Reintentar y volver" onPress={() => navigation.goBack()} />
    </PlaceholderScreen>
  );
}
