import { useNavigation } from '@react-navigation/native';

import { CONTEXTO_CUENTA_PLAN } from '@contexts/cuenta-plan/domain';
import type { AppNavigationProp } from '@shared/navigation';
import { PrimaryButton } from '@shared/ui/atoms/PrimaryButton';
import { PlaceholderScreen } from '@shared/ui/templates/PlaceholderScreen';

/** Pantalla 21 · Configuración (pestaña Ajustes). */
export function ConfiguracionScreen() {
  const navigation = useNavigation<AppNavigationProp>();

  return (
    <PlaceholderScreen
      screenCode="21 · Ajustes"
      title="Configuración"
      description="Perfil del Médico, Huella Vocal, Pausa de Silencio (2 s, 3 s o 5 s), sensores médicos, apariencia y Plan Esencial / PRO."
      boundedContext={CONTEXTO_CUENTA_PLAN}
    >
      <PrimaryButton
        label="Mejorar a VITALIA+ PRO (Modal A)"
        onPress={() => navigation.navigate('PlanYBloqueoModal', { motivo: 'planes' })}
      />
      <PrimaryButton
        label="Recalibrar Huella Vocal (04)"
        variant="neutral"
        onPress={() => navigation.navigate('RegistroVoz')}
      />
      <PrimaryButton
        label="Sensores médicos (10)"
        variant="neutral"
        onPress={() => navigation.navigate('SensoresMedicos')}
      />
      <PrimaryButton
        label="Simular Bloqueo por Cuota (Modal A)"
        variant="neutral"
        onPress={() => navigation.navigate('PlanYBloqueoModal', { motivo: 'bloqueo' })}
      />
      <PrimaryButton
        label="Ver aviso Sin conexión (22)"
        variant="neutral"
        onPress={() => navigation.navigate('SinConexion')}
      />
      <PrimaryButton
        label="Cerrar sesión"
        variant="danger"
        onPress={() => navigation.reset({ index: 0, routes: [{ name: 'Login' }] })}
      />
    </PlaceholderScreen>
  );
}
