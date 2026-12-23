import { useNavigation } from '@react-navigation/native';

import { CONTEXTO_ATENCION_CLINICA } from '@contexts/atencion-clinica/domain';
import type { AppNavigationProp } from '@shared/navigation';
import { PrimaryButton } from '@shared/ui/atoms/PrimaryButton';
import { PlaceholderScreen } from '@shared/ui/templates/PlaceholderScreen';

/** Modal B · Agregar medicamento (Línea de Receta + botón de dictado en PF-32). */
export function AgregarMedicamentoModal() {
  const navigation = useNavigation<AppNavigationProp>();

  return (
    <PlaceholderScreen
      screenCode="Modal B"
      title="Agregar medicamento"
      description="Medicamento, concentración, vía, frecuencia, duración e indicación breve con botón de dictado por voz (se integra en PF-32)."
      boundedContext={CONTEXTO_ATENCION_CLINICA}
    >
      <PrimaryButton label="Añadir a la receta" onPress={() => navigation.goBack()} />
      <PrimaryButton label="Cancelar" variant="neutral" onPress={() => navigation.goBack()} />
    </PlaceholderScreen>
  );
}
