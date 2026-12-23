import { useNavigation } from '@react-navigation/native';

import { CONTEXTO_CUENTA_PLAN } from '@contexts/cuenta-plan/domain';
import type { AppNavigationProp } from '@shared/navigation';
import { PrimaryButton } from '@shared/ui/atoms/PrimaryButton';
import { PlaceholderScreen } from '@shared/ui/templates/PlaceholderScreen';

/** Pantalla 03 · Registro del Médico (perfil profesional y Pausa de Silencio). */
export function RegistroMedicoScreen() {
  const navigation = useNavigation<AppNavigationProp>();

  return (
    <PlaceholderScreen
      screenCode="Pantalla 03"
      title="Registro del Médico"
      description="Datos profesionales del Médico (cédula, registro MSP, especialidad, centro de salud) y Pausa de Silencio (2, 3 o 5 s)."
      boundedContext={CONTEXTO_CUENTA_PLAN}
    >
      <PrimaryButton
        label="Continuar a Registro de voz (04)"
        onPress={() => navigation.navigate('RegistroVoz')}
      />
      <PrimaryButton
        label="Ir directo a la Agenda (06)"
        variant="neutral"
        onPress={() => navigation.replace('Main', { screen: 'Agenda' })}
      />
    </PlaceholderScreen>
  );
}
