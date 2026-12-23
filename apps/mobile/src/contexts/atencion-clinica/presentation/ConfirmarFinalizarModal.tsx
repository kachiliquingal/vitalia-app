import { useNavigation } from '@react-navigation/native';

import { CONTEXTO_ATENCION_CLINICA } from '@contexts/atencion-clinica/domain';
import type { AppNavigationProp } from '@shared/navigation';
import { PrimaryButton } from '@shared/ui/atoms/PrimaryButton';
import { PlaceholderScreen } from '@shared/ui/templates/PlaceholderScreen';

/** Modal C · ¿Finalizar esta consulta? (pasa al Diálogo de Cierre con Kinti). */
export function ConfirmarFinalizarModal() {
  const navigation = useNavigation<AppNavigationProp>();

  return (
    <PlaceholderScreen
      screenCode="Modal C"
      title="¿Finalizar esta consulta?"
      description="Kinti cerrará la escucha con el Paciente y pasará al diálogo privado contigo."
      boundedContext={CONTEXTO_ATENCION_CLINICA}
    >
      <PrimaryButton
        label="Sí, finalizar"
        onPress={() => {
          navigation.goBack();
          navigation.navigate('DialogoCierre');
        }}
      />
      <PrimaryButton label="No" variant="neutral" onPress={() => navigation.goBack()} />
    </PlaceholderScreen>
  );
}
