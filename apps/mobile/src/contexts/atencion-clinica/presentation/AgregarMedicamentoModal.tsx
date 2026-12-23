import { useNavigation } from '@react-navigation/native';

import { CONTEXTO_ATENCION_CLINICA } from '@contexts/atencion-clinica/domain';
import type { AppNavigationProp } from '@shared/navigation';
import { PrimaryButton } from '@shared/ui/atoms/PrimaryButton';
import { PlaceholderScreen } from '@shared/ui/templates/PlaceholderScreen';

/** Modal B · Agregar Línea de Receta (integrará el componente de dictado en PF-32). */
export function AgregarMedicamentoModal() {
  const navigation = useNavigation<AppNavigationProp>();

  return (
    <PlaceholderScreen
      screenCode="Modal B"
      title="Agregar Línea de Receta"
      description="Formulario de medicamento, concentración, vía, frecuencia y duración con dictado por voz (se integra en PF-32 y PF-38)."
      boundedContext={CONTEXTO_ATENCION_CLINICA}
    >
      <PrimaryButton label="Guardar y volver" onPress={() => navigation.goBack()} />
    </PlaceholderScreen>
  );
}
