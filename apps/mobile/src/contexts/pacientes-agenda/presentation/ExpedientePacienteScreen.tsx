import { useNavigation } from '@react-navigation/native';

import { CONTEXTO_PACIENTES_AGENDA } from '@contexts/pacientes-agenda/domain';
import type { AppNavigationProp } from '@shared/navigation';
import { PrimaryButton } from '@shared/ui/atoms/PrimaryButton';
import { PlaceholderScreen } from '@shared/ui/templates/PlaceholderScreen';

/** Pantalla 09 · Expediente del Paciente (HC). */
export function ExpedientePacienteScreen() {
  const navigation = useNavigation<AppNavigationProp>();

  return (
    <PlaceholderScreen
      screenCode="09 · Expediente"
      title="Expediente (HC)"
      description="Datos del Paciente, idioma, alergias y antecedentes, historial de Consultas previas e inicio de Consulta con Kinti."
      boundedContext={CONTEXTO_PACIENTES_AGENDA}
    >
      <PrimaryButton
        label="Iniciar consulta con Kinti"
        onPress={() => navigation.navigate('Main', { screen: 'Kinti' })}
      />
      <PrimaryButton
        label="Abrir Resumen Clínico previo (17)"
        variant="neutral"
        onPress={() => navigation.navigate('ResumenClinico')}
      />
      <PrimaryButton
        label="Sensores médicos (10)"
        variant="neutral"
        onPress={() => navigation.navigate('SensoresMedicos')}
      />
    </PlaceholderScreen>
  );
}
