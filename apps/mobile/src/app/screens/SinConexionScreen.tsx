import { useNavigation } from '@react-navigation/native';

import type { AppNavigationProp } from '@shared/navigation';
import { PrimaryButton } from '@shared/ui/atoms/PrimaryButton';
import { PlaceholderScreen } from '@shared/ui/templates/PlaceholderScreen';

/** Pantalla 22 · Sin conexión a internet (transversal · P1). */
export function SinConexionScreen() {
  const navigation = useNavigation<AppNavigationProp>();

  return (
    <PlaceholderScreen
      screenCode="22 · Conexión"
      title="Sin conexión a internet"
      description="VITALIA+ requiere conexión activa para usar Kinti, traducir en tiempo real y guardar Consultas en la nube."
      boundedContext="Aplicación (transversal)"
    >
      <PrimaryButton label="Reintentar conexión" onPress={() => navigation.goBack()} />
    </PlaceholderScreen>
  );
}
