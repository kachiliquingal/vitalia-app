import { useNavigation } from '@react-navigation/native';

import { CONTEXTO_CUENTA_PLAN } from '@contexts/cuenta-plan/domain';
import type { AppNavigationProp } from '@shared/navigation';
import { PrimaryButton } from '@shared/ui/atoms/PrimaryButton';
import { PlaceholderScreen } from '@shared/ui/templates/PlaceholderScreen';

/** Pantalla 04 · Registro de Huella Vocal (1 de 4 · P1) y Pausa de Silencio. */
export function RegistroVozScreen() {
  const navigation = useNavigation<AppNavigationProp>();

  return (
    <PlaceholderScreen
      screenCode="Pantalla 04"
      title="Registro de voz"
      description="Configuración de Pausa de Silencio (2, 3 o 5 s) y registro de Huella Vocal del Médico (P1)."
      boundedContext={CONTEXTO_CUENTA_PLAN}
    >
      <PrimaryButton
        label="Continuar a Huella Vocal lista (05)"
        onPress={() => navigation.navigate('HuellaVocalLista')}
      />
      <PrimaryButton label="Volver" variant="neutral" onPress={() => navigation.goBack()} />
    </PlaceholderScreen>
  );
}
