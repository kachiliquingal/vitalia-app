import { useNavigation } from '@react-navigation/native';

import { CONTEXTO_ATENCION_CLINICA } from '@contexts/atencion-clinica/domain';
import type { AppNavigationProp } from '@shared/navigation';
import { PrimaryButton } from '@shared/ui/atoms/PrimaryButton';
import { PlaceholderScreen } from '@shared/ui/templates/PlaceholderScreen';

/** Pantalla 18 · Receta e indicaciones (Líneas de Receta, alergias e Idioma de Entrega). */
export function RecetaIndicacionesScreen() {
  const navigation = useNavigation<AppNavigationProp>();

  return (
    <PlaceholderScreen
      screenCode="18 · Receta"
      title="Receta e indicaciones"
      description="Prescripción por Líneas de Receta con cruce de alergias, indicaciones con dictado por voz y selector de Idioma de Entrega por Kinti."
      boundedContext={CONTEXTO_ATENCION_CLINICA}
    >
      <PrimaryButton
        label="Guardar y enviar consulta"
        onPress={() => navigation.navigate('EntregaHablada')}
      />
      <PrimaryButton
        label="Agregar medicamento (Modal B)"
        variant="neutral"
        onPress={() => navigation.navigate('AgregarMedicamentoModal')}
      />
    </PlaceholderScreen>
  );
}
