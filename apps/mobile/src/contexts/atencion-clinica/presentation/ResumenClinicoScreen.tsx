import { useNavigation } from '@react-navigation/native';

import { CONTEXTO_ATENCION_CLINICA } from '@contexts/atencion-clinica/domain';
import type { AppNavigationProp } from '@shared/navigation';
import { PrimaryButton } from '@shared/ui/atoms/PrimaryButton';
import { PlaceholderScreen } from '@shared/ui/templates/PlaceholderScreen';

/** Pantalla 17 · Resumen Clínico final y Validación Médica (2 pasos). */
export function ResumenClinicoScreen() {
  const navigation = useNavigation<AppNavigationProp>();

  return (
    <PlaceholderScreen
      screenCode="Pantalla 17"
      title="Resumen Clínico"
      description="Borrador de Resumen, nota clínica opcional, Diagnóstico CIE-10 y Validación Médica obligatoria en 2 pasos (resumen + signos, y alergias)."
      boundedContext={CONTEXTO_ATENCION_CLINICA}
    >
      <PrimaryButton
        label="Continuar a Receta e Indicaciones (18)"
        onPress={() => navigation.navigate('RecetaIndicaciones')}
      />
      <PrimaryButton
        label="Ajustar Lecturas manuales (15)"
        variant="neutral"
        onPress={() => navigation.navigate('SignosVitalesManuales')}
      />
    </PlaceholderScreen>
  );
}
