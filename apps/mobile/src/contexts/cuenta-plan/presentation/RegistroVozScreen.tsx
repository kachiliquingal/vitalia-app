import { useNavigation } from '@react-navigation/native';

import { CONTEXTO_CUENTA_PLAN } from '@contexts/cuenta-plan/domain';
import type { AppNavigationProp } from '@shared/navigation';
import { PrimaryButton } from '@shared/ui/atoms/PrimaryButton';
import { PlaceholderScreen } from '@shared/ui/templates/PlaceholderScreen';

/** Pantalla 04 · Registra tu voz (Huella Vocal del Médico · P1). */
export function RegistroVozScreen() {
  const navigation = useNavigation<AppNavigationProp>();

  return (
    <PlaceholderScreen
      screenCode="04 · Paso 2 de 3"
      title="Kinti reconocerá tu voz"
      description="Lectura de frases para diferenciar la voz del Médico y la del Paciente (Huella Vocal P1)."
      boundedContext={CONTEXTO_CUENTA_PLAN}
    >
      <PrimaryButton
        label="Continuar a perfil de voz"
        onPress={() => navigation.navigate('HuellaVocalLista')}
      />
      <PrimaryButton
        label="Configurar más tarde"
        variant="neutral"
        onPress={() => navigation.replace('Main', { screen: 'Agenda' })}
      />
    </PlaceholderScreen>
  );
}
