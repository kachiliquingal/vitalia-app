import { useNavigation } from '@react-navigation/native';

import { CONTEXTO_ATENCION_CLINICA } from '@contexts/atencion-clinica/domain';
import type { AppNavigationProp } from '@shared/navigation';
import { PrimaryButton } from '@shared/ui/atoms/PrimaryButton';
import { PlaceholderScreen } from '@shared/ui/templates/PlaceholderScreen';

/** Pantalla 19 · Receta al paciente (Entrega Hablada en el idioma del Paciente). */
export function EntregaHabladaScreen() {
  const navigation = useNavigation<AppNavigationProp>();

  return (
    <PlaceholderScreen
      screenCode="19 · Entrega"
      title="Receta al paciente"
      description="Entrega Hablada de las Indicaciones por Kinti en Kichwa, Español o Inglés PRO con controles de repetir y pausar (se guarda solo texto)."
      boundedContext={CONTEXTO_ATENCION_CLINICA}
    >
      <PrimaryButton
        label="Finalizar y guardar"
        onPress={() => navigation.navigate('ConsultaGuardada')}
      />
      <PrimaryButton label="Volver" variant="neutral" onPress={() => navigation.goBack()} />
    </PlaceholderScreen>
  );
}
