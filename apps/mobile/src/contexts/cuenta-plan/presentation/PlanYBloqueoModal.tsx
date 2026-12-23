import { useNavigation, useRoute, type RouteProp } from '@react-navigation/native';

import { CONTEXTO_CUENTA_PLAN } from '@contexts/cuenta-plan/domain';
import type { AppNavigationProp, RootStackParamList } from '@shared/navigation';
import { PrimaryButton } from '@shared/ui/atoms/PrimaryButton';
import { PlaceholderScreen } from '@shared/ui/templates/PlaceholderScreen';

type ModalARouteProp = RouteProp<RootStackParamList, 'PlanYBloqueoModal'>;

/** Modal A · Planes VITALIA+ ($3,99 Ilimitado / $4,99 PRO) y Bloqueo por Cuota Diaria. */
export function PlanYBloqueoModal() {
  const navigation = useNavigation<AppNavigationProp>();
  const route = useRoute<ModalARouteProp>();
  const esBloqueo = route.params?.motivo === 'bloqueo';

  return (
    <PlaceholderScreen
      screenCode="Modal A"
      title={esBloqueo ? 'Cuota Diaria agotada' : 'Planes VITALIA+'}
      description={
        esBloqueo
          ? 'Alcanzaste tus consultas de hoy; se reinicia a las 00:00. Opciones: Ilimitado ($3,99) y PRO ($4,99). Sin exportación PDF.'
          : 'Plan Esencial (10 consultas/día + 1 Consulta Extra), Ilimitado ($3,99) y PRO ($4,99). Sin exportación PDF.'
      }
      boundedContext={CONTEXTO_CUENTA_PLAN}
    >
      <PrimaryButton label="Cerrar modal" onPress={() => navigation.goBack()} />
    </PlaceholderScreen>
  );
}
