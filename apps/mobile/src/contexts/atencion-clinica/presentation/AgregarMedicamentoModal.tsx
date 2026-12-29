import { useNavigation } from '@react-navigation/native';
import { ChevronDown, X } from 'lucide-react-native';
import { useCallback, useState } from 'react';
import {
  KeyboardAvoidingView,
  Platform,
  Pressable,
  ScrollView,
  Text,
  TextInput,
  View,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import {
  TEXTO_DICTADO_MEDICAMENTO_SIMULADO,
  VALORES_DICTADO_MEDICAMENTO_SIMULADO,
  validarFormularioMedicamento,
  VIAS_ADMINISTRACION,
  type ViaAdministracion,
} from '@contexts/atencion-clinica/application/validarFormularioMedicamento';
import type { AppNavigationProp } from '@shared/navigation';
import { useAppTheme } from '@shared/theme';
import { BotonDictado, EstadoDictadoBanner, useDictadoSimulado } from '@shared/ui/molecules';

/**
 * Modal B · Agregar medicamento (Línea de Receta).
 * Diseño fiel a `Prototipo/Modal B · Agregar medicamento.png` con NativeWind
 * y componente reutilizable de dictado simulado editable (sin captura de audio).
 */
export function AgregarMedicamentoModal() {
  const navigation = useNavigation<AppNavigationProp>();
  const { colors } = useAppTheme();

  const [medicamento, setMedicamento] = useState('');
  const [concentracion, setConcentracion] = useState('');
  const [via, setVia] = useState<ViaAdministracion>('Vía oral');
  const [selectorViaAbierto, setSelectorViaAbierto] = useState(false);
  const [frecuencia, setFrecuencia] = useState('');
  const [duracion, setDuracion] = useState('');
  const [indicacion, setIndicacion] = useState('');
  const [errorValidacion, setErrorValidacion] = useState<string | null>(null);

  const aplicarTextoDictado = useCallback((texto: string) => {
    setErrorValidacion(null);
    setMedicamento((prev) =>
      prev.trim() ? prev : VALORES_DICTADO_MEDICAMENTO_SIMULADO.medicamento,
    );
    setConcentracion((prev) =>
      prev.trim() ? prev : VALORES_DICTADO_MEDICAMENTO_SIMULADO.concentracion,
    );
    setFrecuencia((prev) => (prev.trim() ? prev : VALORES_DICTADO_MEDICAMENTO_SIMULADO.frecuencia));
    setDuracion((prev) => (prev.trim() ? prev : VALORES_DICTADO_MEDICAMENTO_SIMULADO.duracion));
    setIndicacion((prev) => {
      const actual = prev.trim();
      if (!actual || actual === texto) {
        return texto;
      }
      return actual.includes(texto) ? actual : `${actual} ${texto}`;
    });
  }, []);

  const dictado = useDictadoSimulado({
    textoSimulado: TEXTO_DICTADO_MEDICAMENTO_SIMULADO,
    onTextoDictado: aplicarTextoDictado,
  });

  const cerrarModal = () => {
    dictado.cancelar();
    navigation.goBack();
  };

  const handleGuardar = () => {
    const resultado = validarFormularioMedicamento({
      medicamento,
      concentracion,
      via,
      frecuencia,
      duracion,
      indicacion,
    });
    if (!resultado.valido) {
      setErrorValidacion(resultado.mensajeError);
      return;
    }
    setErrorValidacion(null);
    dictado.cancelar();
    navigation.goBack();
  };

  return (
    <SafeAreaView className="flex-1 bg-canvas">
      <KeyboardAvoidingView
        behavior={Platform.OS === 'ios' ? 'padding' : undefined}
        className="flex-1"
      >
        <ScrollView
          contentContainerStyle={{ flexGrow: 1, justifyContent: 'center', padding: 20 }}
          keyboardShouldPersistTaps="handled"
          showsVerticalScrollIndicator={false}
        >
          <View className="mx-auto w-full max-w-md rounded-card border border-edge bg-surface">
            {/* Cabecera fiel a Modal B: título + BotonDictado + botón cerrar */}
            <View className="flex-row items-center justify-between gap-3 border-b border-edge px-5 py-4">
              <Text className="flex-1 text-lg font-bold text-ink" numberOfLines={1}>
                Agregar medicamento
              </Text>
              <View className="flex-row items-center gap-2.5">
                <BotonDictado
                  estado={dictado.estado}
                  onPress={dictado.alternarDictado}
                  variante="compacto"
                  etiquetaAccesible="Dictar medicamento por voz"
                />
                <Pressable
                  accessibilityRole="button"
                  accessibilityLabel="Cerrar modal"
                  onPress={cerrarModal}
                  hitSlop={6}
                  className="h-11 w-11 items-center justify-center rounded-full bg-canvas"
                >
                  <X color={colors.textMuted} size={20} />
                </Pressable>
              </View>
            </View>

            <View className="gap-4 px-5 py-5">
              <EstadoDictadoBanner
                estado={dictado.estado}
                textoInsertadoReciente={dictado.textoInsertadoReciente}
                onDetener={dictado.alternarDictado}
              />

              {/* Medicamento * */}
              <View className="gap-1.5">
                <Text className="text-xs font-medium text-ink-muted">Medicamento *</Text>
                <TextInput
                  value={medicamento}
                  onChangeText={(valor) => {
                    setMedicamento(valor);
                    setErrorValidacion(null);
                  }}
                  placeholder="Paracetamol"
                  placeholderTextColor={colors.textMuted}
                  className="rounded-row border border-edge bg-surface px-4 py-3 text-base text-ink"
                />
              </View>

              {/* Concentración * + Vía */}
              <View className="flex-row gap-3">
                <View className="flex-1 gap-1.5">
                  <Text className="text-xs font-medium text-ink-muted">Concentración *</Text>
                  <TextInput
                    value={concentracion}
                    onChangeText={(valor) => {
                      setConcentracion(valor);
                      setErrorValidacion(null);
                    }}
                    placeholder="500 mg"
                    placeholderTextColor={colors.textMuted}
                    className="rounded-row border border-edge bg-surface px-4 py-3 text-base text-ink"
                  />
                </View>

                <View className="flex-1 gap-1.5">
                  <Text className="text-xs font-medium text-ink-muted">Vía</Text>
                  <Pressable
                    accessibilityRole="button"
                    accessibilityLabel="Seleccionar vía de administración"
                    onPress={() => setSelectorViaAbierto((prev) => !prev)}
                    className="flex-row items-center justify-between rounded-row border border-edge bg-surface px-4 py-3"
                  >
                    <Text className="text-base text-ink" numberOfLines={1}>
                      {via}
                    </Text>
                    <ChevronDown color={colors.textMuted} size={18} />
                  </Pressable>
                </View>
              </View>

              {selectorViaAbierto ? (
                <View className="flex-row flex-wrap gap-2 rounded-row border border-edge bg-canvas p-2.5">
                  {VIAS_ADMINISTRACION.map((opcion) => {
                    const seleccionada = opcion === via;
                    return (
                      <Pressable
                        key={opcion}
                        accessibilityRole="button"
                        onPress={() => {
                          setVia(opcion);
                          setSelectorViaAbierto(false);
                        }}
                        className={
                          seleccionada
                            ? 'rounded-full border border-brand bg-surface-elevated px-3 py-1.5'
                            : 'rounded-full border border-edge bg-surface px-3 py-1.5'
                        }
                      >
                        <Text
                          className={
                            seleccionada
                              ? 'text-xs font-semibold text-brand'
                              : 'text-xs font-medium text-ink-muted'
                          }
                        >
                          {opcion}
                        </Text>
                      </Pressable>
                    );
                  })}
                </View>
              ) : null}

              {/* Frecuencia * + Duración * */}
              <View className="flex-row gap-3">
                <View className="flex-1 gap-1.5">
                  <Text className="text-xs font-medium text-ink-muted">Frecuencia *</Text>
                  <TextInput
                    value={frecuencia}
                    onChangeText={(valor) => {
                      setFrecuencia(valor);
                      setErrorValidacion(null);
                    }}
                    placeholder="Cada 8 h"
                    placeholderTextColor={colors.textMuted}
                    className="rounded-row border border-edge bg-surface px-4 py-3 text-base text-ink"
                  />
                </View>

                <View className="flex-1 gap-1.5">
                  <Text className="text-xs font-medium text-ink-muted">Duración *</Text>
                  <TextInput
                    value={duracion}
                    onChangeText={(valor) => {
                      setDuracion(valor);
                      setErrorValidacion(null);
                    }}
                    placeholder="3 días"
                    placeholderTextColor={colors.textMuted}
                    className="rounded-row border border-edge bg-surface px-4 py-3 text-base text-ink"
                  />
                </View>
              </View>

              {/* Indicación breve (opcional) */}
              <View className="gap-1.5">
                <Text className="text-xs font-medium text-ink-muted">
                  Indicación breve (opcional)
                </Text>
                <TextInput
                  value={indicacion}
                  onChangeText={setIndicacion}
                  placeholder="Tomar después de comidas"
                  placeholderTextColor={colors.textMuted}
                  multiline
                  numberOfLines={3}
                  textAlignVertical="top"
                  className="min-h-20 rounded-row border border-edge bg-surface px-4 py-3 text-base text-ink"
                />
              </View>

              {errorValidacion ? (
                <View className="rounded-row border border-critical/30 bg-critical-soft px-3.5 py-2.5">
                  <Text className="text-xs font-medium text-critical">{errorValidacion}</Text>
                </View>
              ) : null}

              {/* Botón primario y Cancelar */}
              <View className="mt-2 gap-2">
                <Pressable
                  accessibilityRole="button"
                  onPress={handleGuardar}
                  className="min-h-12 items-center justify-center rounded-button bg-cta px-6 py-3.5 active:opacity-85"
                >
                  <Text className="text-base font-semibold text-on-cta">Añadir a la receta</Text>
                </Pressable>

                <Pressable
                  accessibilityRole="button"
                  onPress={cerrarModal}
                  className="min-h-11 items-center justify-center rounded-button py-2.5 active:opacity-70"
                >
                  <Text className="text-base font-medium text-ink-muted">Cancelar</Text>
                </Pressable>
              </View>
            </View>
          </View>
        </ScrollView>
      </KeyboardAvoidingView>
    </SafeAreaView>
  );
}
