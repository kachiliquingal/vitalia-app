import { useNavigation } from '@react-navigation/native';

import { CONTEXTO_CUENTA_PLAN } from '@contexts/cuenta-plan/domain';
import type { AppNavigationProp } from '@shared/navigation';
import { PrimaryButton } from '@shared/ui/atoms/PrimaryButton';
import { PlaceholderScreen } from '@shared/ui/templates/PlaceholderScreen';

/** Pantalla 21 · Configuración y voz (pestaña Ajustes). */
export function ConfiguracionScreen() {
  const navigation = useNavigation<AppNavigationProp>();

  return (
    <PlaceholderScreen
      screenCode="Pantalla 21"
      title="Configuración y voz"
      description="Perfil del Médico, Pausa de Silencio (2, 3 o 5 s), Huella Vocal (P1), Plan activo y estado de conexión."
      boundedContext={CONTEXTO_CUENTA_PLAN}
    >
      <PrimaryButton
        label="Ver Planes y Cuota Diaria (Modal A)"
        onPress={() => navigation.navigate('PlanYBloqueoModal', { motivo: 'planes' })}
      />
      <PrimaryButton
        label="Simular Bloqueo por Cuota (Modal A)"
        variant="neutral"
        onPress={() => navigation.navigate('PlanYBloqueoModal', { motivo: 'bloqueo' })}
      />
      <PrimaryButton
        label="Sensores médicos (10)"
        variant="neutral"
        onPress={() => navigation.navigate('SensoresMedicos')}
      />
      <PrimaryButton
        label="Configurar voz (04)"
        variant="neutral"
        onPress={() => navigation.navigate('RegistroVoz')}
      />
      <PrimaryButton
        label="Ver pantalla Sin conexión (22)"
        variant="neutral"
        onPress={() => navigation.navigate('SinConexion')}
      />
      <PrimaryButton
        label="Cerrar sesión (02)"
        variant="neutral"
        onPress={() => navigation.reset({ index: 0, routes: [{ name: 'Login' }] })}
      />
    </PlaceholderScreen>
  );
}
