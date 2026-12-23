import { useNavigation } from '@react-navigation/native';

import { CONTEXTO_ATENCION_CLINICA } from '@contexts/atencion-clinica/domain';
import type { AppNavigationProp } from '@shared/navigation';
import { PrimaryButton } from '@shared/ui/atoms/PrimaryButton';
import { PlaceholderScreen } from '@shared/ui/templates/PlaceholderScreen';

/** Pantalla 18 · Receta e Indicaciones (Líneas de Receta + alerta de alergias). */
export function RecetaIndicacionesScreen() {
  const navigation = useNavigation<AppNavigationProp>();

  return (
    <PlaceholderScreen
      screenCode="Pantalla 18"
      title="Receta e Indicaciones"
      description="Líneas de Receta dentro del Resumen Clínico, contraste con alergias del Paciente y dictado por voz. Sin exportación PDF."
      boundedContext={CONTEXTO_ATENCION_CLINICA}
    >
      <PrimaryButton
        label="Agregar Línea de Receta (Modal B)"
        onPress={() => navigation.navigate('AgregarMedicamentoModal')}
      />
      <PrimaryButton
        label="Continuar a Entrega Hablada (19)"
        variant="neutral"
        onPress={() => navigation.navigate('EntregaHablada')}
      />
    </PlaceholderScreen>
  );
}
