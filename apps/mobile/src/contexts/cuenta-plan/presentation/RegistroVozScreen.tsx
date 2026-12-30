import { useNavigation } from '@react-navigation/native';
import { useCallback, useMemo, useState } from 'react';
import { Image, Pressable, ScrollView, Text, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import { construirFrasesHuellaVocal } from '@contexts/cuenta-plan/application/validarCuentaMedico';
import { BarraProgresoPasos } from '@contexts/cuenta-plan/presentation/BarraProgresoPasos';
import { useCuentaPlan } from '@contexts/cuenta-plan/presentation/CuentaPlanProvider';
import type { AppNavigationProp } from '@shared/navigation';
import { BotonDictado, useDictadoSimulado } from '@shared/ui/molecules';

const AVATAR_KINTI_ESCUCHANDO = require('../../../../assets/brand/avatar_escuchando.png');

const ALTURAS_ONDA = [10, 16, 22, 14, 28, 36, 20, 32, 24, 38, 26, 30, 18, 12, 8] as const;

/**
 * Pantalla 04 · Registra tu voz (2 de 3 · Huella Vocal del Médico · P1 simulado).
 * Diseño fiel a `Prototipo/04 · Registro de voz · 1 de 4.png` sin captura de audio real.
 */
export function RegistroVozScreen() {
  const navigation = useNavigation<AppNavigationProp>();
  const { medico, registrarFraseVoz, omitirHuellaVocal } = useCuentaPlan();

  const frases = useMemo(() => construirFrasesHuellaVocal(medico.nombres), [medico.nombres]);
  const [indiceFrase, setIndiceFrase] = useState<0 | 1 | 2>(0);

  const alCompletarFrase = useCallback(() => {
    const completadas = (indiceFrase + 1) as 1 | 2 | 3;
    registrarFraseVoz(completadas);

    if (indiceFrase < 2) {
      setIndiceFrase((indiceFrase + 1) as 1 | 2);
      return;
    }

    navigation.navigate('HuellaVocalLista');
  }, [indiceFrase, navigation, registrarFraseVoz]);

  const dictado = useDictadoSimulado({
    textoSimulado: frases[indiceFrase],
    onTextoDictado: alCompletarFrase,
    duracionEscuchaMs: 1600,
    duracionProcesadoMs: 600,
  });

  const tiempoVisual =
    dictado.estado === 'escuchando' ? '00:02' : dictado.estado === 'procesando' ? '00:03' : '00:00';

  const textoAccion =
    dictado.estado === 'escuchando'
      ? 'Toca para pausar · escuchando muestra simulada'
      : dictado.estado === 'procesando'
        ? 'Procesando frase vocal…'
        : 'Toca el micrófono para leer la frase';

  const handleOmitir = () => {
    dictado.cancelar();
    omitirHuellaVocal();
    navigation.navigate('HuellaVocalLista');
  };

  return (
    <SafeAreaView edges={['left', 'right', 'bottom']} className="flex-1 bg-canvas">
      <ScrollView
        contentContainerStyle={{ flexGrow: 1, paddingHorizontal: 20, paddingVertical: 16 }}
        showsVerticalScrollIndicator={false}
      >
        <View className="mx-auto w-full max-w-md flex-1 justify-between gap-5">
          <View className="gap-5">
            <BarraProgresoPasos pasoActual={2} />

            <View className="gap-1">
              <Text className="text-2xl font-bold text-ink">Kinti reconocerá tu voz</Text>
              <Text className="text-sm leading-5 text-ink-muted">
                Para diferenciar automáticamente cuando habla el paciente o tú.
              </Text>
            </View>

            {/* Avatar de Kinti */}
            <View className="items-center py-1">
              <View className="h-24 w-24 items-center justify-center overflow-hidden rounded-full border-2 border-edge bg-surface">
                <Image
                  source={AVATAR_KINTI_ESCUCHANDO}
                  style={{ width: 88, height: 88 }}
                  resizeMode="contain"
                  accessibilityLabel="Avatar de Kinti escuchando"
                  accessibilityIgnoresInvertColors
                />
              </View>
            </View>

            {/* Tarjeta de frase a leer */}
            <View className="gap-2.5 rounded-card border border-edge bg-surface p-5">
              <Text className="text-xs font-semibold uppercase tracking-wider text-ink-muted">
                Lee en voz alta · Frase {indiceFrase + 1} de 3
              </Text>
              <Text className="text-xl font-bold leading-7 text-ink">{frases[indiceFrase]}</Text>
              <Text className="text-xs leading-4 text-ink-muted">
                Habla a tu ritmo normal de consulta, sin acercar demasiado el teléfono.
              </Text>
            </View>

            {/* Indicador visual de onda y contador simulado */}
            <View className="items-center gap-2 pt-1">
              <View className="h-12 flex-row items-center justify-center gap-1.5">
                {ALTURAS_ONDA.map((altura, idx) => {
                  const activa =
                    dictado.estado === 'escuchando'
                      ? idx >= 2 && idx <= 12
                      : dictado.estado === 'procesando'
                        ? idx >= 4 && idx <= 10
                        : idx >= 5 && idx <= 9;
                  return (
                    <View
                      key={idx}
                      style={{ height: altura }}
                      className={activa ? 'w-1 rounded-full bg-brand' : 'w-1 rounded-full bg-edge'}
                    />
                  );
                })}
              </View>
              <Text className="text-sm font-semibold text-brand">{tiempoVisual}</Text>
            </View>
          </View>

          {/* Control central y omitir */}
          <View className="items-center gap-3 pb-2">
            <BotonDictado
              estado={dictado.estado}
              onPress={dictado.alternarDictado}
              variante="prominente"
              etiquetaAccesible={`Registrar frase ${indiceFrase + 1} de 3`}
            />
            <Text className="text-xs text-ink-muted">{textoAccion}</Text>

            <Pressable
              accessibilityRole="button"
              onPress={handleOmitir}
              hitSlop={8}
              className="mt-1 py-2"
            >
              <Text className="text-sm font-semibold text-ink">Configurar más tarde</Text>
            </Pressable>
          </View>
        </View>
      </ScrollView>
    </SafeAreaView>
  );
}
