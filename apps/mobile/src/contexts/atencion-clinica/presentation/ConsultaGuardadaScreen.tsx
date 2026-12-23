import { useNavigation } from '@react-navigation/native';

import { CONTEXTO_ATENCION_CLINICA } from '@contexts/atencion-clinica/domain';
import type { AppNavigationProp } from '@shared/navigation';
import { PrimaryButton } from '@shared/ui/atoms/PrimaryButton';
import { PlaceholderScreen } from '@shared/ui/templates/PlaceholderScreen';

/** Pantalla 20 · Consulta guardada (sin PDF, aviso de +1 Consulta Extra al llegar a 10). */
export function ConsultaGuardadaScreen() {
  const navigation = useNavigation<AppNavigationProp>();

  return (
    <PlaceholderScreen
      screenCode="Pantalla 20"
      title="Consulta guardada"
      description="Confirmación de guardado de la Consulta y aviso de premio: «Completaste 10 consultas: +1 consulta extra». Sin impresión ni PDF."
      boundedContext={CONTEXTO_ATENCION_CLINICA}
    >
      <PrimaryButton
        label="Volver a la Agenda del día (06)"
        onPress={() => navigation.navigate('Main', { screen: 'Agenda' })}
      />
      <PrimaryButton
        label="Ver Expediente (HC) del Paciente (09)"
        variant="neutral"
        onPress={() => navigation.navigate('ExpedientePaciente')}
      />
    </PlaceholderScreen>
  );
}
