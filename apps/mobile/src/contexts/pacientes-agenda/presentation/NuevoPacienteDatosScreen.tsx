import { useNavigation } from '@react-navigation/native';

import { CONTEXTO_PACIENTES_AGENDA } from '@contexts/pacientes-agenda/domain';
import type { AppNavigationProp } from '@shared/navigation';
import { PrimaryButton } from '@shared/ui/atoms/PrimaryButton';
import { PlaceholderScreen } from '@shared/ui/templates/PlaceholderScreen';

/** Pantalla 07 · Nuevo paciente (1 de 2 · Datos del Paciente). */
export function NuevoPacienteDatosScreen() {
  const navigation = useNavigation<AppNavigationProp>();

  return (
    <PlaceholderScreen
      screenCode="07 · Paso 1 de 2"
      title="Datos del paciente"
      description="Nombres, cédula, fecha de nacimiento, sexo, teléfono de emergencia, idioma del Paciente (Español, Kichwa o Inglés PRO) y dictado por voz."
      boundedContext={CONTEXTO_PACIENTES_AGENDA}
    >
      <PrimaryButton
        label="Continuar a antecedentes"
        onPress={() => navigation.navigate('NuevoPacienteConsentimiento')}
      />
      <PrimaryButton label="Volver" variant="neutral" onPress={() => navigation.goBack()} />
    </PlaceholderScreen>
  );
}
