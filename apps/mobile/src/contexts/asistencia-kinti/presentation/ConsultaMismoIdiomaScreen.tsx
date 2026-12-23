import { useNavigation } from '@react-navigation/native';

import { CONTEXTO_ASISTENCIA_KINTI } from '@contexts/asistencia-kinti/domain';
import type { AppNavigationProp } from '@shared/navigation';
import { PrimaryButton } from '@shared/ui/atoms/PrimaryButton';
import { PlaceholderScreen } from '@shared/ui/templates/PlaceholderScreen';

/** Pantalla 12 · Consulta · Mismo idioma (escucha silenciosa en español). */
export function ConsultaMismoIdiomaScreen() {
  const navigation = useNavigation<AppNavigationProp>();

  return (
    <PlaceholderScreen
      screenCode="12 · Consulta"
      title="Tú conecta, Kinti documenta"
      description="Modo de Consulta mismo_idioma: tarjeta superior de Lecturas de Signos, estado «Español · Escuchando» / «Kinti está procesando», pausa y finalizar."
      boundedContext={CONTEXTO_ASISTENCIA_KINTI}
    >
      <PrimaryButton
        label="Ver Transcripción en vivo (14)"
        onPress={() => navigation.navigate('TranscripcionRapida')}
      />
      <PrimaryButton
        label="Ingresar Signos vitales manuales (15)"
        variant="neutral"
        onPress={() => navigation.navigate('SignosVitalesManuales')}
      />
      <PrimaryButton
        label="Detener y finalizar consulta (Modal C)"
        variant="danger"
        onPress={() => navigation.navigate('ConfirmarFinalizarModal')}
      />
    </PlaceholderScreen>
  );
}
