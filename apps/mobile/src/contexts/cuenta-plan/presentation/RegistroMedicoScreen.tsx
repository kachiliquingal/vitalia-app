import { useNavigation } from '@react-navigation/native';

import { CONTEXTO_CUENTA_PLAN } from '@contexts/cuenta-plan/domain';
import type { AppNavigationProp } from '@shared/navigation';
import { PrimaryButton } from '@shared/ui/atoms/PrimaryButton';
import { PlaceholderScreen } from '@shared/ui/templates/PlaceholderScreen';

/** Pantalla 03 · Registro médico (1 de 3 · Perfil profesional). */
export function RegistroMedicoScreen() {
  const navigation = useNavigation<AppNavigationProp>();

  return (
    <PlaceholderScreen
      screenCode="03 · Paso 1 de 3"
      title="Perfil profesional"
      description="Nombres, cédula ecuatoriana, registro MSP, especialidad, centro de salud y correo profesional del Médico."
      boundedContext={CONTEXTO_CUENTA_PLAN}
    >
      <PrimaryButton
        label="Continuar a huella de voz"
        onPress={() => navigation.navigate('RegistroVoz')}
      />
      <PrimaryButton
        label="Ir a mi agenda clínica"
        variant="neutral"
        onPress={() => navigation.replace('Main', { screen: 'Agenda' })}
      />
    </PlaceholderScreen>
  );
}
