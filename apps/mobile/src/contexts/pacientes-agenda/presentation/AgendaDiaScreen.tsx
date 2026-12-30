import { useNavigation } from '@react-navigation/native';

import { CONTEXTO_PACIENTES_AGENDA } from '@contexts/pacientes-agenda/domain';
import { usePacientes } from '@contexts/pacientes-agenda/presentation/PacientesProvider';
import type { AppNavigationProp } from '@shared/navigation';
import { PrimaryButton } from '@shared/ui/atoms/PrimaryButton';
import { PlaceholderScreen } from '@shared/ui/templates/PlaceholderScreen';

/** Pantalla 06 · Inicio · Agenda del día (pestaña Agenda; se implementa completa en PF-35). */
export function AgendaDiaScreen() {
  const navigation = useNavigation<AppNavigationProp>();
  const { reiniciarBorrador } = usePacientes();

  return (
    <PlaceholderScreen
      screenCode="06 · Agenda"
      title="Consultas de hoy"
      description="Cabecera del Médico, estado de sensores, buscador por nombre o cédula, Consultas del día y contador único de Cuota Diaria."
      boundedContext={CONTEXTO_PACIENTES_AGENDA}
    >
      <PrimaryButton
        label="Nuevo Paciente (07)"
        onPress={() => {
          reiniciarBorrador();
          navigation.navigate('NuevoPacienteDatos');
        }}
      />
      <PrimaryButton
        label="Abrir Expediente del Paciente (09)"
        variant="neutral"
        onPress={() => navigation.navigate('ExpedientePaciente')}
      />
      <PrimaryButton
        label="Sensores médicos (10)"
        variant="neutral"
        onPress={() => navigation.navigate('SensoresMedicos')}
      />
      <PrimaryButton
        label="Cuota Diaria / VITALIA+ PRO (Modal A)"
        variant="neutral"
        onPress={() => navigation.navigate('PlanYBloqueoModal', { motivo: 'planes' })}
      />
    </PlaceholderScreen>
  );
}
