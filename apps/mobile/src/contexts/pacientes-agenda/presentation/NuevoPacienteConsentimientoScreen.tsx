import { useNavigation } from '@react-navigation/native';

import { CONTEXTO_PACIENTES_AGENDA } from '@contexts/pacientes-agenda/domain';
import type { AppNavigationProp } from '@shared/navigation';
import { PrimaryButton } from '@shared/ui/atoms/PrimaryButton';
import { PlaceholderScreen } from '@shared/ui/templates/PlaceholderScreen';

/** Pantalla 08 · Antecedentes (2 de 2 · Alergias y Consentimiento de Audio LOPDP). */
export function NuevoPacienteConsentimientoScreen() {
  const navigation = useNavigation<AppNavigationProp>();

  return (
    <PlaceholderScreen
      screenCode="08 · Paso 2 de 2"
      title="Antecedentes"
      description="Grupo sanguíneo, peso/talla, alergias conocidas, enfermedades crónicas, medicación habitual y Consentimiento de Audio obligatorio: «Sin esta autorización no se puede usar VITALIA+»."
      boundedContext={CONTEXTO_PACIENTES_AGENDA}
    >
      <PrimaryButton
        label="Guardar y abrir expediente"
        onPress={() => navigation.navigate('ExpedientePaciente')}
      />
      <PrimaryButton label="Volver" variant="neutral" onPress={() => navigation.goBack()} />
    </PlaceholderScreen>
  );
}
