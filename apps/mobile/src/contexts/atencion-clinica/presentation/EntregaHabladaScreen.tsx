import { useNavigation } from '@react-navigation/native';

import { CONTEXTO_ATENCION_CLINICA } from '@contexts/atencion-clinica/domain';
import type { AppNavigationProp } from '@shared/navigation';
import { PrimaryButton } from '@shared/ui/atoms/PrimaryButton';
import { PlaceholderScreen } from '@shared/ui/templates/PlaceholderScreen';

/** Pantalla 19 · Entrega Hablada de indicaciones al Paciente en su Idioma de Entrega. */
export function EntregaHabladaScreen() {
  const navigation = useNavigation<AppNavigationProp>();

  return (
    <PlaceholderScreen
      screenCode="Pantalla 19"
      title="Entrega Hablada al Paciente"
      description="Selector de Idioma de Entrega y reproducción por voz de las Indicaciones para el Paciente (se guarda solo texto)."
      boundedContext={CONTEXTO_ATENCION_CLINICA}
    >
      <PrimaryButton
        label="Guardar Consulta (20)"
        onPress={() => navigation.navigate('ConsultaGuardada')}
      />
      <PrimaryButton label="Volver" variant="neutral" onPress={() => navigation.goBack()} />
    </PlaceholderScreen>
  );
}
