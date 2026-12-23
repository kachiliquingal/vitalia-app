import { useNavigation } from '@react-navigation/native';

import { CONTEXTO_PACIENTES_AGENDA } from '@contexts/pacientes-agenda/domain';
import type { AppNavigationProp } from '@shared/navigation';
import { PrimaryButton } from '@shared/ui/atoms/PrimaryButton';
import { PlaceholderScreen } from '@shared/ui/templates/PlaceholderScreen';

/** Pantalla 08 · Nuevo Paciente (paso 2: antecedentes, alergias y Consentimiento de Audio LOPDP). */
export function NuevoPacienteConsentimientoScreen() {
  const navigation = useNavigation<AppNavigationProp>();

  return (
    <PlaceholderScreen
      screenCode="Pantalla 08"
      title="Antecedentes y Consentimiento"
      description="Alergias, antecedentes y Consentimiento de Audio obligatorio (LOPDP): «Sin esta autorización no se puede usar VITALIA+»."
      boundedContext={CONTEXTO_PACIENTES_AGENDA}
    >
      <PrimaryButton
        label="Guardar e ir al Expediente (09)"
        onPress={() => navigation.navigate('ExpedientePaciente')}
      />
      <PrimaryButton label="Volver" variant="neutral" onPress={() => navigation.goBack()} />
    </PlaceholderScreen>
  );
}
