import { useNavigation } from '@react-navigation/native';

import { CONTEXTO_CUENTA_PLAN } from '@contexts/cuenta-plan/domain';
import type { AppNavigationProp } from '@shared/navigation';
import { PrimaryButton } from '@shared/ui/atoms/PrimaryButton';
import { PlaceholderScreen } from '@shared/ui/templates/PlaceholderScreen';

/** Pantalla 02 · Iniciar sesión del Médico. */
export function LoginScreen() {
  const navigation = useNavigation<AppNavigationProp>();

  return (
    <PlaceholderScreen
      screenCode="Pantalla 02"
      title="Iniciar sesión"
      description="Acceso del Médico con correo y contraseña. Flujo real de perfil y Pausa de Silencio se implementa en PF-33."
      boundedContext={CONTEXTO_CUENTA_PLAN}
    >
      <PrimaryButton
        label="Entrar a la Agenda del día (06)"
        onPress={() => navigation.replace('Main', { screen: 'Agenda' })}
      />
      <PrimaryButton
        label="Primer ingreso: Registro del Médico (03)"
        variant="neutral"
        onPress={() => navigation.navigate('RegistroMedico')}
      />
    </PlaceholderScreen>
  );
}
