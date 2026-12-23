import { useNavigation } from '@react-navigation/native';

import { CONTEXTO_ATENCION_CLINICA } from '@contexts/atencion-clinica/domain';
import type { AppNavigationProp } from '@shared/navigation';
import { PrimaryButton } from '@shared/ui/atoms/PrimaryButton';
import { PlaceholderScreen } from '@shared/ui/templates/PlaceholderScreen';

/** Pantalla 20 · Consulta registrada (sin imprimir receta/PDF; aviso de +1 consulta extra). */
export function ConsultaGuardadaScreen() {
  const navigation = useNavigation<AppNavigationProp>();

  return (
    <PlaceholderScreen
      screenCode="20 · Cierre"
      title="Consulta registrada"
      description="Expediente y Receta guardados de forma segura. Al completar la décima Consulta del día: «Completaste 10 consultas: +1 consulta extra». Sin impresión ni PDF."
      boundedContext={CONTEXTO_ATENCION_CLINICA}
    >
      <PrimaryButton
        label="Siguiente paciente"
        onPress={() => navigation.navigate('Main', { screen: 'Agenda' })}
      />
      <PrimaryButton
        label="Ver Expediente (HC) (09)"
        variant="neutral"
        onPress={() => navigation.navigate('ExpedientePaciente')}
      />
    </PlaceholderScreen>
  );
}
