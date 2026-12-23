import { useNavigation } from '@react-navigation/native';

import { CONTEXTO_PACIENTES_AGENDA } from '@contexts/pacientes-agenda/domain';
import type { AppNavigationProp } from '@shared/navigation';
import { PrimaryButton } from '@shared/ui/atoms/PrimaryButton';
import { PlaceholderScreen } from '@shared/ui/templates/PlaceholderScreen';

/** Pantalla 06 · Inicio · Agenda del día (pestaña Agenda). */
export function AgendaDiaScreen() {
  const navigation = useNavigation<AppNavigationProp>();

  return (
    <PlaceholderScreen
      screenCode="Pantalla 06"
      title="Agenda del día"
      description="Consultas programadas del día, buscador de Paciente y contador único de Cuota Diaria."
      boundedContext={CONTEXTO_PACIENTES_AGENDA}
    >
      <PrimaryButton
        label="Registrar nuevo Paciente (07)"
        onPress={() => navigation.navigate('NuevoPacienteDatos')}
      />
      <PrimaryButton
        label="Abrir Expediente (HC) de Paciente (09)"
        variant="neutral"
        onPress={() => navigation.navigate('ExpedientePaciente')}
      />
      <PrimaryButton
        label="Sensores médicos (10)"
        variant="neutral"
        onPress={() => navigation.navigate('SensoresMedicos')}
      />
      <PrimaryButton
        label="Ver Cuota Diaria / Planes (Modal A)"
        variant="neutral"
        onPress={() => navigation.navigate('PlanYBloqueoModal', { motivo: 'planes' })}
      />
    </PlaceholderScreen>
  );
}
