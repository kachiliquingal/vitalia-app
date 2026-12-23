import { useNavigation } from '@react-navigation/native';

import { CONTEXTO_CUENTA_PLAN } from '@contexts/cuenta-plan/domain';
import type { AppNavigationProp } from '@shared/navigation';
import { PrimaryButton } from '@shared/ui/atoms/PrimaryButton';
import { PlaceholderScreen } from '@shared/ui/templates/PlaceholderScreen';

/** Pantalla 05 · Perfil de voz (3 de 3 · Huella Vocal registrada y Pausa de Silencio). */
export function HuellaVocalListaScreen() {
  const navigation = useNavigation<AppNavigationProp>();

  return (
    <PlaceholderScreen
      screenCode="05 · Paso 3 de 3"
      title="Huella de voz registrada"
      description="Configuración de Pausa de Silencio antes de traducir (2 s, 3 s por defecto o 5 s) y enlace opcional a sensores médicos."
      boundedContext={CONTEXTO_CUENTA_PLAN}
    >
      <PrimaryButton
        label="Ir a mi agenda clínica"
        onPress={() => navigation.replace('Main', { screen: 'Agenda' })}
      />
      <PrimaryButton
        label="Vincular sensores médicos (10)"
        variant="neutral"
        onPress={() => navigation.navigate('SensoresMedicos')}
      />
    </PlaceholderScreen>
  );
}
