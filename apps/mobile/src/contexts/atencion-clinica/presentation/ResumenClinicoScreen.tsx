import { useNavigation } from '@react-navigation/native';

import { CONTEXTO_ATENCION_CLINICA } from '@contexts/atencion-clinica/domain';
import type { AppNavigationProp } from '@shared/navigation';
import { PrimaryButton } from '@shared/ui/atoms/PrimaryButton';
import { PlaceholderScreen } from '@shared/ui/templates/PlaceholderScreen';

/** Pantalla 17 · Resumen final y Validación Médica (2 pasos obligatorios). */
export function ResumenClinicoScreen() {
  const navigation = useNavigation<AppNavigationProp>();

  return (
    <PlaceholderScreen
      screenCode="17 · Resumen"
      title="Resumen final"
      description="Lecturas de Signos con alerta, motivo y síntomas, Diagnóstico (CIE-10) y Validación Médica en 2 pasos obligatorios (resumen + signos, y alergias)."
      boundedContext={CONTEXTO_ATENCION_CLINICA}
    >
      <PrimaryButton
        label="Continuar a receta"
        onPress={() => navigation.navigate('RecetaIndicaciones')}
      />
      <PrimaryButton
        label="Volver a dialogar con Kinti"
        variant="neutral"
        onPress={() => navigation.navigate('DialogoCierre')}
      />
    </PlaceholderScreen>
  );
}
