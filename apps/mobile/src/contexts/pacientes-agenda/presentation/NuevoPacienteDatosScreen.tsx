import { useNavigation } from '@react-navigation/native';

import { CONTEXTO_PACIENTES_AGENDA } from '@contexts/pacientes-agenda/domain';
import type { AppNavigationProp } from '@shared/navigation';
import { PrimaryButton } from '@shared/ui/atoms/PrimaryButton';
import { PlaceholderScreen } from '@shared/ui/templates/PlaceholderScreen';

/** Pantalla 07 · Nuevo Paciente (paso 1: identificación e idioma). */
export function NuevoPacienteDatosScreen() {
  const navigation = useNavigation<AppNavigationProp>();

  return (
    <PlaceholderScreen
      screenCode="Pantalla 07"
      title="Nuevo Paciente · Datos"
      description="Datos de identificación del Paciente, idioma principal y dictado por voz (se implementa en PF-34)."
      boundedContext={CONTEXTO_PACIENTES_AGENDA}
    >
      <PrimaryButton
        label="Continuar a Consentimiento de Audio (08)"
        onPress={() => navigation.navigate('NuevoPacienteConsentimiento')}
      />
      <PrimaryButton label="Volver" variant="neutral" onPress={() => navigation.goBack()} />
    </PlaceholderScreen>
  );
}
