import { useNavigation } from '@react-navigation/native';
import { Bluetooth, Check, ChevronRight, Mic } from 'lucide-react-native';
import { Pressable, ScrollView, Text, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import { OPCIONES_PAUSA_SILENCIO } from '@contexts/cuenta-plan/application/validarCuentaMedico';
import { BarraProgresoPasos } from '@contexts/cuenta-plan/presentation/BarraProgresoPasos';
import { useCuentaPlan } from '@contexts/cuenta-plan/presentation/CuentaPlanProvider';
import type { AppNavigationProp } from '@shared/navigation';
import { useAppTheme } from '@shared/theme';
import { PrimaryButton } from '@shared/ui/atoms/PrimaryButton';

/**
 * Pantalla 05 · Perfil de voz (3 de 3 · Huella Vocal + Pausa de Silencio 2, 3 o 5 s).
 * Diseño fiel a `Prototipo/05 · Huella de voz lista.png` con 3 s seleccionado por defecto.
 */
export function HuellaVocalListaScreen() {
  const navigation = useNavigation<AppNavigationProp>();
  const { colors } = useAppTheme();
  const { medico, huellaVocalRegistrada, cambiarPausaSilencio, completarOnboarding } =
    useCuentaPlan();

  const handleIrAgenda = () => {
    completarOnboarding();
    navigation.replace('Main', { screen: 'Agenda' });
  };

  return (
    <SafeAreaView edges={['left', 'right', 'bottom']} className="flex-1 bg-canvas">
      <ScrollView
        contentContainerStyle={{ flexGrow: 1, paddingHorizontal: 20, paddingVertical: 16 }}
        showsVerticalScrollIndicator={false}
      >
        <View className="mx-auto w-full max-w-md flex-1 justify-between gap-6">
          <View className="gap-4">
            <BarraProgresoPasos pasoActual={3} />

            {/* Tarjeta 1: Estado de Huella Vocal */}
            <View className="items-center gap-2.5 rounded-card border border-edge bg-surface px-5 py-6">
              <View className="h-14 w-14 items-center justify-center rounded-full border border-brand/20 bg-surface-elevated">
                {huellaVocalRegistrada ? (
                  <Check color={colors.success} size={24} />
                ) : (
                  <Mic color={colors.primary} size={22} />
                )}
              </View>
              <Text className="text-center text-xl font-bold text-ink">
                {huellaVocalRegistrada ? 'Huella de voz registrada' : 'Perfil de voz listo'}
              </Text>
              <Text className="max-w-xs text-center text-sm leading-5 text-ink-muted">
                {huellaVocalRegistrada
                  ? 'Kinti ahora distingue tu voz de la de un paciente para traducir.'
                  : 'Dejaste la huella vocal para más tarde (opcional). Ya puedes definir tu pausa de silencio.'}
              </Text>
            </View>

            {/* Tarjeta 2: Selector P0 de Pausa de Silencio (2, 3 o 5 s; 3 s por defecto) */}
            <View className="gap-3 rounded-card border border-edge bg-surface p-5">
              <Text className="text-xs font-semibold uppercase tracking-wider text-ink-muted">
                Intérprete automático
              </Text>
              <View className="gap-1">
                <Text className="text-lg font-bold text-ink">
                  Pausa de silencio antes de traducir
                </Text>
                <Text className="text-sm leading-5 text-ink-muted">
                  Kinti espera antes de hablar en el idioma del paciente.
                </Text>
              </View>

              <View className="flex-row gap-2.5 pt-1">
                {OPCIONES_PAUSA_SILENCIO.map((segundos) => {
                  const activa = medico.pausa_silencio_seg === segundos;
                  return (
                    <Pressable
                      key={segundos}
                      accessibilityRole="radio"
                      accessibilityState={{ checked: activa }}
                      accessibilityLabel={`Pausa de silencio de ${segundos} segundos`}
                      onPress={() => cambiarPausaSilencio(segundos)}
                      className={
                        activa
                          ? 'min-h-12 flex-1 items-center justify-center rounded-button border-2 border-brand bg-surface-elevated px-3 py-3'
                          : 'min-h-12 flex-1 items-center justify-center rounded-button border border-edge bg-surface px-3 py-3'
                      }
                    >
                      <Text
                        className={
                          activa
                            ? 'text-base font-bold text-brand'
                            : 'text-base font-medium text-ink'
                        }
                      >
                        {segundos} seg
                      </Text>
                    </Pressable>
                  );
                })}
              </View>

              <Text className="text-xs text-ink-muted">
                Recomendado: 3 segundos. Seleccionado: {medico.pausa_silencio_seg} segundos.
              </Text>
            </View>

            {/* Tarjeta 3: Enlace opcional a Sensores médicos */}
            <View className="flex-row items-start gap-3.5 rounded-card border border-edge bg-surface p-5">
              <View className="h-11 w-11 items-center justify-center rounded-row bg-surface-elevated">
                <Bluetooth color={colors.primary} size={20} />
              </View>
              <View className="flex-1 gap-1">
                <Text className="text-base font-bold text-ink">Sensores médicos</Text>
                <Text className="text-xs leading-4 text-ink-muted">
                  Vincula termómetro, oxímetro o tensiómetro (opcional).
                </Text>
                <Pressable
                  accessibilityRole="button"
                  onPress={() => navigation.navigate('SensoresMedicos')}
                  hitSlop={6}
                  className="mt-1 flex-row items-center gap-0.5 self-start"
                >
                  <Text className="text-sm font-semibold text-brand">Vincular sensores</Text>
                  <ChevronRight color={colors.primary} size={16} />
                </Pressable>
              </View>
            </View>
          </View>

          <View className="pb-2">
            <PrimaryButton label="Ir a mi agenda clínica" onPress={handleIrAgenda} />
          </View>
        </View>
      </ScrollView>
    </SafeAreaView>
  );
}
