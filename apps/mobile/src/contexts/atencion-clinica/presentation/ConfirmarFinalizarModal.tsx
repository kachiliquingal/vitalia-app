import { useNavigation } from '@react-navigation/native';

import { CONTEXTO_ATENCION_CLINICA } from '@contexts/atencion-clinica/domain';
import type { AppNavigationProp } from '@shared/navigation';
import { PrimaryButton } from '@shared/ui/atoms/PrimaryButton';
import { PlaceholderScreen } from '@shared/ui/templates/PlaceholderScreen';

/** Modal C · Confirmar finalizar Sesión de Escucha y pasar al Diálogo de Cierre. */
export function ConfirmarFinalizarModal() {
  const navigation = useNavigation<AppNavigationProp>();

  return (
    <PlaceholderScreen
      screenCode="Modal C"
      title="Confirmar finalizar Consulta"
      description="Confirma el cierre de la Sesión de Escucha para pasar al Diálogo de Cierre con Kinti y generar el Borrador de Resumen."
      boundedContext={CONTEXTO_ATENCION_CLINICA}
    >
      <PrimaryButton
        label="Finalizar e ir a Diálogo de Cierre (16)"
        onPress={() => {
          navigation.goBack();
          navigation.navigate('DialogoCierre');
        }}
      />
      <PrimaryButton
        label="Seguir escuchando"
        variant="neutral"
        onPress={() => navigation.goBack()}
      />
    </PlaceholderScreen>
  );
}
