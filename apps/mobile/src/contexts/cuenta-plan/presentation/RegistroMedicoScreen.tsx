import { useNavigation } from '@react-navigation/native';
import { ChevronDown } from 'lucide-react-native';
import { useState } from 'react';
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
  ESPECIALIDADES_MEDICAS,
  validarPerfilMedico,
} from '@contexts/cuenta-plan/application/validarCuentaMedico';
import { BarraProgresoPasos } from '@contexts/cuenta-plan/presentation/BarraProgresoPasos';
import { useCuentaPlan } from '@contexts/cuenta-plan/presentation/CuentaPlanProvider';
import type { AppNavigationProp } from '@shared/navigation';
import { useAppTheme } from '@shared/theme';
import { PrimaryButton } from '@shared/ui/atoms/PrimaryButton';

/**
 * Pantalla 03 · Registro del Médico (1 de 3 · Perfil profesional).
 * Diseño fiel a `Prototipo/03 · Registro del médico.png` con validación de cédula ecuatoriana.
 */
export function RegistroMedicoScreen() {
  const navigation = useNavigation<AppNavigationProp>();
  const { colors } = useAppTheme();
  const { medico, email: emailActual, guardarPerfilProfesional } = useCuentaPlan();

  const [nombres, setNombres] = useState(medico.nombres);
  const [cedula, setCedula] = useState(medico.cedula);
  const [registroMsp, setRegistroMsp] = useState(medico.registro_msp);
  const [especialidad, setEspecialidad] = useState(medico.especialidad);
  const [selectorEspecialidadAbierto, setSelectorEspecialidadAbierto] = useState(false);
  const [centroSalud, setCentroSalud] = useState(medico.centro_salud);
  const [correo, setCorreo] = useState(emailActual);
  const [errorValidacion, setErrorValidacion] = useState<string | null>(null);

  const handleContinuar = () => {
    const datos = {
      nombres,
      cedula,
      registro_msp: registroMsp,
      especialidad,
      centro_salud: centroSalud,
      email: correo,
    };
    const resultado = validarPerfilMedico(datos);
    if (!resultado.valido) {
      setErrorValidacion(resultado.mensajeError);
      return;
    }

    setErrorValidacion(null);
    guardarPerfilProfesional(datos);
    navigation.navigate('RegistroVoz');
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
            <View className="gap-5">
              <BarraProgresoPasos pasoActual={1} />

              <View className="gap-1">
                <Text className="text-2xl font-bold text-ink">Perfil profesional</Text>
                <Text className="text-sm text-ink-muted">
                  Solo los datos esenciales para firmar tus recetas.
                </Text>
              </View>

              <View className="gap-4 rounded-card border border-edge bg-surface p-5">
                <View className="gap-1.5">
                  <Text className="text-xs font-medium text-ink-muted">Nombres y apellidos *</Text>
                  <TextInput
                    value={nombres}
                    onChangeText={(valor) => {
                      setNombres(valor);
                      setErrorValidacion(null);
                    }}
                    placeholder="Dra. María Elena Quishpe"
                    placeholderTextColor={colors.textMuted}
                    className="rounded-row border border-edge bg-surface px-4 py-3 text-base text-ink"
                  />
                </View>

                <View className="flex-row gap-3">
                  <View className="flex-1 gap-1.5">
                    <Text className="text-xs font-medium text-ink-muted">Cédula *</Text>
                    <TextInput
                      value={cedula}
                      onChangeText={(valor) => {
                        setCedula(valor.replace(/\D/g, '').slice(0, 10));
                        setErrorValidacion(null);
                      }}
                      placeholder="1718293044"
                      placeholderTextColor={colors.textMuted}
                      keyboardType="number-pad"
                      maxLength={10}
                      className="rounded-row border border-edge bg-surface px-4 py-3 text-base text-ink"
                    />
                  </View>

                  <View className="flex-1 gap-1.5">
                    <Text className="text-xs font-medium text-ink-muted">Registro MSP *</Text>
                    <TextInput
                      value={registroMsp}
                      onChangeText={(valor) => {
                        setRegistroMsp(valor);
                        setErrorValidacion(null);
                      }}
                      placeholder="MSP-EC-10492"
                      placeholderTextColor={colors.textMuted}
                      autoCapitalize="characters"
                      className="rounded-row border border-edge bg-surface px-4 py-3 text-base text-ink"
                    />
                  </View>
                </View>

                <View className="gap-1.5">
                  <Text className="text-xs font-medium text-ink-muted">Especialidad *</Text>
                  <Pressable
                    accessibilityRole="button"
                    accessibilityLabel="Seleccionar especialidad médica"
                    onPress={() => setSelectorEspecialidadAbierto((prev) => !prev)}
                    className="flex-row items-center justify-between rounded-row border border-edge bg-surface px-4 py-3"
                  >
                    <Text className="text-base text-ink" numberOfLines={1}>
                      {especialidad}
                    </Text>
                    <ChevronDown color={colors.textMuted} size={18} />
                  </Pressable>
                </View>

                {selectorEspecialidadAbierto ? (
                  <View className="flex-row flex-wrap gap-2 rounded-row border border-edge bg-canvas p-2.5">
                    {ESPECIALIDADES_MEDICAS.map((opcion) => {
                      const seleccionada = opcion === especialidad;
                      return (
                        <Pressable
                          key={opcion}
                          accessibilityRole="button"
                          onPress={() => {
                            setEspecialidad(opcion);
                            setSelectorEspecialidadAbierto(false);
                            setErrorValidacion(null);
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

                <View className="gap-1.5">
                  <Text className="text-xs font-medium text-ink-muted">
                    Consultorio / Centro de salud *
                  </Text>
                  <TextInput
                    value={centroSalud}
                    onChangeText={(valor) => {
                      setCentroSalud(valor);
                      setErrorValidacion(null);
                    }}
                    placeholder="Subcentro de Salud Cayambe"
                    placeholderTextColor={colors.textMuted}
                    className="rounded-row border border-edge bg-surface px-4 py-3 text-base text-ink"
                  />
                </View>

                <View className="gap-1.5">
                  <Text className="text-xs font-medium text-ink-muted">Correo profesional *</Text>
                  <TextInput
                    value={correo}
                    onChangeText={(valor) => {
                      setCorreo(valor);
                      setErrorValidacion(null);
                    }}
                    placeholder="maria.quishpe@vitalia.ec"
                    placeholderTextColor={colors.textMuted}
                    keyboardType="email-address"
                    autoCapitalize="none"
                    autoCorrect={false}
                    className="rounded-row border border-edge bg-surface px-4 py-3 text-base text-ink"
                  />
                </View>

                {errorValidacion ? (
                  <View className="rounded-row border border-critical/30 bg-critical-soft px-3.5 py-2.5">
                    <Text className="text-xs font-medium text-critical">{errorValidacion}</Text>
                  </View>
                ) : null}
              </View>
            </View>

            <View className="pb-2">
              <PrimaryButton label="Continuar a huella de voz" onPress={handleContinuar} />
            </View>
          </View>
        </ScrollView>
      </KeyboardAvoidingView>
    </SafeAreaView>
  );
}
