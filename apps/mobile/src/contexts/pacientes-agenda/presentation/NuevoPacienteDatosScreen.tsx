import { useNavigation } from '@react-navigation/native';
import { useCallback, useMemo, useState } from 'react';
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
  DATOS_DICTADO_PASO_1_SIMULADO,
  validarDatosBasicosPaciente,
} from '@contexts/pacientes-agenda/application/validarPaciente';
import type { SexoTipo } from '@contexts/pacientes-agenda/domain';
import { usePacientes } from '@contexts/pacientes-agenda/presentation/PacientesProvider';
import type { IdiomaTipo } from '@shared/kernel';
import type { AppNavigationProp } from '@shared/navigation';
import { useAppTheme } from '@shared/theme';
import { PrimaryButton } from '@shared/ui/atoms/PrimaryButton';
import { BotonDictado, EstadoDictadoBanner, useDictadoSimulado } from '@shared/ui/molecules';

const OPCIONES_SEXO: readonly { readonly valor: SexoTipo; readonly etiqueta: string }[] = [
  { valor: 'femenino', etiqueta: 'Femenino' },
  { valor: 'masculino', etiqueta: 'Masculino' },
  { valor: 'otro', etiqueta: 'Otro' },
];

const OPCIONES_IDIOMA: readonly {
  readonly valor: IdiomaTipo;
  readonly etiqueta: string;
  readonly esPro?: boolean;
}[] = [
  { valor: 'espanol', etiqueta: 'Español' },
  { valor: 'kichwa', etiqueta: 'Kichwa' },
  { valor: 'ingles', etiqueta: 'Inglés · PRO', esPro: true },
];

function formatearEntradaFecha(texto: string): string {
  const digitos = texto.replace(/\D/g, '').slice(0, 8);
  if (digitos.length <= 2) {
    return digitos;
  }
  if (digitos.length <= 4) {
    return `${digitos.slice(0, 2)}/${digitos.slice(2)}`;
  }
  return `${digitos.slice(0, 2)}/${digitos.slice(2, 4)}/${digitos.slice(4)}`;
}

/**
 * Pantalla 07 · Nuevo paciente (1 de 2 · Datos del Paciente).
 * Diseño fiel a `Prototipo/07 · Nuevo paciente · 1 de 3.png` con dictado simulado (PF-32).
 */
export function NuevoPacienteDatosScreen() {
  const navigation = useNavigation<AppNavigationProp>();
  const { colors } = useAppTheme();
  const { expedientes, borradorRegistro, actualizarBorrador } = usePacientes();
  const [errorValidacion, setErrorValidacion] = useState<string | null>(null);

  const cedulasRegistradas = useMemo(
    () =>
      expedientes
        .filter((item) => item.paciente.id !== borradorRegistro.editandoPacienteId)
        .map((item) => item.paciente.cedula),
    [borradorRegistro.editandoPacienteId, expedientes],
  );

  const aplicarDictado = useCallback(() => {
    setErrorValidacion(null);
    actualizarBorrador({
      nombres: borradorRegistro.nombres.trim()
        ? borradorRegistro.nombres
        : (DATOS_DICTADO_PASO_1_SIMULADO.nombres ?? ''),
      cedula: borradorRegistro.cedula.trim()
        ? borradorRegistro.cedula
        : (DATOS_DICTADO_PASO_1_SIMULADO.cedula ?? ''),
      fechaNacimientoTexto: borradorRegistro.fechaNacimientoTexto.trim()
        ? borradorRegistro.fechaNacimientoTexto
        : (DATOS_DICTADO_PASO_1_SIMULADO.fechaNacimientoTexto ?? ''),
      telefonoEmergencia: borradorRegistro.telefonoEmergencia.trim()
        ? borradorRegistro.telefonoEmergencia
        : (DATOS_DICTADO_PASO_1_SIMULADO.telefonoEmergencia ?? ''),
      sexo: DATOS_DICTADO_PASO_1_SIMULADO.sexo ?? borradorRegistro.sexo,
      idioma: DATOS_DICTADO_PASO_1_SIMULADO.idioma ?? borradorRegistro.idioma,
    });
  }, [actualizarBorrador, borradorRegistro]);

  const dictado = useDictadoSimulado({
    textoSimulado: DATOS_DICTADO_PASO_1_SIMULADO.nombres ?? '',
    onTextoDictado: aplicarDictado,
  });

  const handleContinuar = () => {
    const resultado = validarDatosBasicosPaciente(borradorRegistro, cedulasRegistradas);
    if (!resultado.valido) {
      setErrorValidacion(resultado.mensajeError);
      return;
    }
    setErrorValidacion(null);
    dictado.cancelar();
    navigation.navigate('NuevoPacienteConsentimiento');
  };

  return (
    <SafeAreaView edges={['left', 'right', 'bottom']} className="flex-1 bg-canvas">
      <KeyboardAvoidingView
        behavior={Platform.OS === 'ios' ? 'padding' : undefined}
        className="flex-1"
      >
        <ScrollView
          contentContainerStyle={{ flexGrow: 1, paddingHorizontal: 20, paddingVertical: 16 }}
          keyboardShouldPersistTaps="handled"
          showsVerticalScrollIndicator={false}
        >
          <View className="mx-auto w-full max-w-md flex-1 justify-between gap-6">
            <View className="gap-4">
              {/* Indicador 1 de 2 + dictado + barra de progreso */}
              <View className="gap-2.5">
                <View className="flex-row items-center justify-between">
                  <Text className="text-xs font-medium text-ink-muted">Paso 1 de 2</Text>
                  <BotonDictado
                    estado={dictado.estado}
                    onPress={dictado.alternarDictado}
                    variante="compacto"
                    etiquetaAccesible="Dictar datos del paciente por voz"
                  />
                </View>
                <View className="flex-row gap-2">
                  <View className="h-1.5 flex-1 rounded-full bg-brand" />
                  <View className="h-1.5 flex-1 rounded-full bg-edge" />
                </View>
              </View>

              <EstadoDictadoBanner
                estado={dictado.estado}
                textoInsertadoReciente={dictado.textoInsertadoReciente}
                onDetener={dictado.alternarDictado}
              />

              <Text className="text-2xl font-bold text-ink">Datos del paciente</Text>

              <View className="gap-4 rounded-card border border-edge bg-surface p-5">
                <View className="gap-1.5">
                  <Text className="text-xs font-medium text-ink-muted">Nombres y apellidos *</Text>
                  <TextInput
                    value={borradorRegistro.nombres}
                    onChangeText={(valor) => {
                      actualizarBorrador({ nombres: valor });
                      setErrorValidacion(null);
                    }}
                    placeholder="Carlos Andrés Andrade Mera"
                    placeholderTextColor={colors.textMuted}
                    className="rounded-row border border-edge bg-surface px-4 py-3 text-base text-ink"
                  />
                </View>

                <View className="flex-row gap-3">
                  <View className="flex-1 gap-1.5">
                    <Text className="text-xs font-medium text-ink-muted">Cédula *</Text>
                    <TextInput
                      value={borradorRegistro.cedula}
                      onChangeText={(valor) => {
                        actualizarBorrador({ cedula: valor.replace(/\D/g, '').slice(0, 10) });
                        setErrorValidacion(null);
                      }}
                      placeholder="1710034065"
                      placeholderTextColor={colors.textMuted}
                      keyboardType="number-pad"
                      maxLength={10}
                      className="rounded-row border border-edge bg-surface px-4 py-3 text-base text-ink"
                    />
                  </View>

                  <View className="flex-1 gap-1.5">
                    <Text className="text-xs font-medium text-ink-muted">Fecha nacimiento *</Text>
                    <TextInput
                      value={borradorRegistro.fechaNacimientoTexto}
                      onChangeText={(valor) => {
                        actualizarBorrador({ fechaNacimientoTexto: formatearEntradaFecha(valor) });
                        setErrorValidacion(null);
                      }}
                      placeholder="14/05/1994"
                      placeholderTextColor={colors.textMuted}
                      keyboardType="number-pad"
                      maxLength={10}
                      className="rounded-row border border-edge bg-surface px-4 py-3 text-base text-ink"
                    />
                  </View>
                </View>

                <View className="gap-1.5">
                  <Text className="text-xs font-medium text-ink-muted">Sexo biológico *</Text>
                  <View className="flex-row gap-2">
                    {OPCIONES_SEXO.map((opcion) => {
                      const activo = borradorRegistro.sexo === opcion.valor;
                      return (
                        <Pressable
                          key={opcion.valor}
                          accessibilityRole="radio"
                          accessibilityState={{ checked: activo }}
                          onPress={() => actualizarBorrador({ sexo: opcion.valor })}
                          className={
                            activo
                              ? 'min-h-11 flex-1 items-center justify-center rounded-row border-2 border-brand bg-surface-elevated px-2 py-2.5'
                              : 'min-h-11 flex-1 items-center justify-center rounded-row border border-edge bg-surface px-2 py-2.5'
                          }
                        >
                          <Text
                            className={
                              activo
                                ? 'text-sm font-semibold text-brand'
                                : 'text-sm font-medium text-ink'
                            }
                          >
                            {opcion.etiqueta}
                          </Text>
                        </Pressable>
                      );
                    })}
                  </View>
                </View>

                <View className="gap-1.5">
                  <Text className="text-xs font-medium text-ink-muted">Teléfono / Emergencia</Text>
                  <TextInput
                    value={borradorRegistro.telefonoEmergencia}
                    onChangeText={(valor) => actualizarBorrador({ telefonoEmergencia: valor })}
                    placeholder="099 482 1103"
                    placeholderTextColor={colors.textMuted}
                    keyboardType="phone-pad"
                    className="rounded-row border border-edge bg-surface px-4 py-3 text-base text-ink"
                  />
                </View>

                <View className="h-px bg-edge" />

                <View className="gap-1.5">
                  <Text className="text-xs font-medium text-ink-muted">Idioma del paciente *</Text>
                  <View className="flex-row gap-2">
                    {OPCIONES_IDIOMA.map((opcion) => {
                      const activo = borradorRegistro.idioma === opcion.valor;
                      return (
                        <Pressable
                          key={opcion.valor}
                          accessibilityRole="radio"
                          accessibilityState={{ checked: activo }}
                          onPress={() => actualizarBorrador({ idioma: opcion.valor })}
                          className={
                            activo
                              ? 'min-h-11 flex-1 items-center justify-center rounded-row border-2 border-brand bg-surface-elevated px-2 py-2.5'
                              : 'min-h-11 flex-1 items-center justify-center rounded-row border border-edge bg-surface px-2 py-2.5'
                          }
                        >
                          <Text
                            className={
                              activo
                                ? 'text-sm font-semibold text-brand'
                                : opcion.esPro
                                  ? 'text-sm font-semibold text-pro'
                                  : 'text-sm font-medium text-ink'
                            }
                            numberOfLines={1}
                          >
                            {opcion.etiqueta}
                          </Text>
                        </Pressable>
                      );
                    })}
                  </View>
                </View>

                {errorValidacion ? (
                  <View className="rounded-row border border-critical/30 bg-critical-soft px-3.5 py-2.5">
                    <Text className="text-xs font-medium text-critical">{errorValidacion}</Text>
                  </View>
                ) : null}
              </View>
            </View>

            <View className="pb-2">
              <PrimaryButton label="Continuar a antecedentes" onPress={handleContinuar} />
            </View>
          </View>
        </ScrollView>
      </KeyboardAvoidingView>
    </SafeAreaView>
  );
}
