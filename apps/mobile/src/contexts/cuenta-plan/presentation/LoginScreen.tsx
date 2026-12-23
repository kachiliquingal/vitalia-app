import { useNavigation } from '@react-navigation/native';

import { CONTEXTO_CUENTA_PLAN } from '@contexts/cuenta-plan/domain';
import type { AppNavigationProp } from '@shared/navigation';
import { PrimaryButton } from '@shared/ui/atoms/PrimaryButton';
import { PlaceholderScreen } from '@shared/ui/templates/PlaceholderScreen';

/** Pantalla 02 · Acceso profesional (Iniciar sesión del Médico). */
export function LoginScreen() {
  const navigation = useNavigation<AppNavigationProp>();

  return (
    <PlaceholderScreen
      screenCode="02 · Acceso"
      title="Acceso profesional"
      description="Ingresa con tu cuenta médica. El formulario y validación de acceso se implementan en PF-33."
      boundedContext={CONTEXTO_CUENTA_PLAN}
    >
      <PrimaryButton
        label="Iniciar sesión"
        onPress={() => navigation.replace('Main', { screen: 'Agenda' })}
      />
      <PrimaryButton
        label="Registrar nueva cuenta médica"
        variant="neutral"
        onPress={() => navigation.navigate('RegistroMedico')}
      />
    </PlaceholderScreen>
  );
}
