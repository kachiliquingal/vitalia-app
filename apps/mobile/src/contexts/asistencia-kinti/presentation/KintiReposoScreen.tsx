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
      screenCode="Pantalla 11"
      title="Kinti en reposo"
      description="Inicio de Sesión de Escucha, selector de Modo de Consulta y contador único de Cuota Diaria."
      boundedContext={CONTEXTO_ASISTENCIA_KINTI}
    >
      <PrimaryButton
        label="Iniciar Consulta · Mismo idioma (12)"
        onPress={() => navigation.navigate('ConsultaMismoIdioma')}
      />
      <PrimaryButton
        label="Iniciar Consulta · Intérprete Kichwa (13)"
        variant="neutral"
        onPress={() => navigation.navigate('ConsultaInterprete')}
      />
      <PrimaryButton
        label="Ver Transcripción rápida por Turnos (14)"
        variant="neutral"
        onPress={() => navigation.navigate('TranscripcionRapida')}
      />
      <PrimaryButton
        label="Ver Cuota Diaria / Bloqueo (Modal A)"
        variant="neutral"
        onPress={() => navigation.navigate('PlanYBloqueoModal', { motivo: 'bloqueo' })}
      />
    </PlaceholderScreen>
  );
}
