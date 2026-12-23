import { useNavigation } from '@react-navigation/native';

import { CONTEXTO_PACIENTES_AGENDA } from '@contexts/pacientes-agenda/domain';
import type { AppNavigationProp } from '@shared/navigation';
import { PrimaryButton } from '@shared/ui/atoms/PrimaryButton';
import { PlaceholderScreen } from '@shared/ui/templates/PlaceholderScreen';

/** Pantalla 09 · Expediente (HC) del Paciente. */
export function ExpedientePacienteScreen() {
  const navigation = useNavigation<AppNavigationProp>();

  return (
    <PlaceholderScreen
      screenCode="Pantalla 09"
      title="Expediente del Paciente (HC)"
      description="Historial clínico, alergias registradas, estado de Consentimiento de Audio y acceso directo a Consultas."
      boundedContext={CONTEXTO_PACIENTES_AGENDA}
    >
      <PrimaryButton
        label="Iniciar Consulta · Mismo idioma (12)"
        onPress={() => navigation.navigate('ConsultaMismoIdioma')}
      />
      <PrimaryButton
        label="Iniciar Consulta · Intérprete Kichwa (13)"
        variant="neutral"
        onPress={() => navigation.navigate('ConsultaInterprete')}
      />
      <PrimaryButton
        label="Revisar Sensores médicos (10)"
        variant="neutral"
        onPress={() => navigation.navigate('SensoresMedicos')}
      />
      <PrimaryButton
        label="Ver último Resumen Clínico (17)"
        variant="neutral"
        onPress={() => navigation.navigate('ResumenClinico')}
      />
    </PlaceholderScreen>
  );
}
