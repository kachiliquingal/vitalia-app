import { useNavigation } from '@react-navigation/native';

import { CONTEXTO_ASISTENCIA_KINTI } from '@contexts/asistencia-kinti/domain';
import type { AppNavigationProp } from '@shared/navigation';
import { PrimaryButton } from '@shared/ui/atoms/PrimaryButton';
import { PlaceholderScreen } from '@shared/ui/templates/PlaceholderScreen';

/** Pantalla 11 · Kinti en reposo (pestaña Kinti). */
export function KintiReposoScreen() {
  const navigation = useNavigation<AppNavigationProp>();

  return (
    <PlaceholderScreen
      screenCode="11 · Kinti"
      title="Despierta a Kinti"
      description="Paciente seleccionado, contador único de Cuota Diaria, botón central para iniciar Sesión de Escucha y selector de Modo de Consulta."
      boundedContext={CONTEXTO_ASISTENCIA_KINTI}
    >
      <PrimaryButton
        label="Despertar · Mismo idioma (12)"
        onPress={() => navigation.navigate('ConsultaMismoIdioma')}
      />
      <PrimaryButton
        label="Despertar · Intérprete Kichwa ↔ Esp (13)"
        variant="neutral"
        onPress={() => navigation.navigate('ConsultaInterprete')}
      />
      <PrimaryButton
        label="Cuota Diaria / Bloqueo (Modal A)"
        variant="neutral"
        onPress={() => navigation.navigate('PlanYBloqueoModal', { motivo: 'bloqueo' })}
      />
    </PlaceholderScreen>
  );
}
