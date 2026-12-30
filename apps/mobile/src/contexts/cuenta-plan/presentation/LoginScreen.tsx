import { useNavigation } from '@react-navigation/native';
import { Eye, EyeOff, Shield } from 'lucide-react-native';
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

import { validarCredencialesAcceso } from '@contexts/cuenta-plan/application/validarCuentaMedico';
import { useCuentaPlan } from '@contexts/cuenta-plan/presentation/CuentaPlanProvider';
import type { AppNavigationProp } from '@shared/navigation';
import { useAppTheme } from '@shared/theme';
import { PrimaryButton } from '@shared/ui/atoms/PrimaryButton';
import { VitaliaLogo } from '@shared/ui/atoms/VitaliaLogo';

/**
 * Pantalla 02 · Acceso profesional (Iniciar sesión del Médico).
 * Diseño fiel a `Prototipo/02 · Iniciar sesión.png` con estado local (sin backend).
 */
export function LoginScreen() {
  const navigation = useNavigation<AppNavigationProp>();
  const { colors } = useAppTheme();
  const { email: emailGuardado, iniciarSesion } = useCuentaPlan();

  const [correo, setCorreo] = useState(emailGuardado);
  const [password, setPassword] = useState('Vitalia2026!');
  const [mostrarPassword, setMostrarPassword] = useState(false);
  const [errorValidacion, setErrorValidacion] = useState<string | null>(null);
  const [avisoRecuperacion, setAvisoRecuperacion] = useState(false);

  const handleIniciarSesion = () => {
    const resultado = validarCredencialesAcceso(correo, password);
    if (!resultado.valido) {
      setErrorValidacion(resultado.mensajeError);
      return;
    }
    setErrorValidacion(null);
    iniciarSesion(correo);
    navigation.replace('Main', { screen: 'Agenda' });
  };

  return (
    <SafeAreaView className="flex-1 bg-canvas">
      <KeyboardAvoidingView
        behavior={Platform.OS === 'ios' ? 'padding' : undefined}
        className="flex-1"
      >
        <ScrollView
          contentContainerStyle={{ flexGrow: 1, paddingHorizontal: 20, paddingVertical: 24 }}
          keyboardShouldPersistTaps="handled"
          showsVerticalScrollIndicator={false}
        >
          <View className="mx-auto w-full max-w-md flex-1 justify-between">
            <View>
              <VitaliaLogo size="sm" />

              <View className="mt-6 gap-1">
                <Text className="text-3xl font-bold text-ink">Acceso profesional</Text>
                <Text className="text-base text-ink-muted">Ingresa con tu cuenta médica.</Text>
              </View>

              {/* Tarjeta principal de credenciales */}
              <View className="mt-6 gap-4 rounded-card border border-edge bg-surface p-5">
                <View className="gap-1.5">
                  <Text className="text-xs font-medium text-ink-muted">
                    Correo profesional o institucional
                  </Text>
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

                <View className="gap-1.5">
                  <Text className="text-xs font-medium text-ink-muted">Contraseña</Text>
                  <View className="flex-row items-center rounded-row border border-edge bg-surface px-4">
                    <TextInput
                      value={password}
                      onChangeText={(valor) => {
                        setPassword(valor);
                        setErrorValidacion(null);
                      }}
                      placeholder="Ingresa tu contraseña"
                      placeholderTextColor={colors.textMuted}
                      secureTextEntry={!mostrarPassword}
                      autoCapitalize="none"
                      className="flex-1 py-3 text-base text-ink"
                    />
                    <Pressable
                      accessibilityRole="button"
                      accessibilityLabel={
                        mostrarPassword ? 'Ocultar contraseña' : 'Mostrar contraseña'
                      }
                      onPress={() => setMostrarPassword((prev) => !prev)}
                      hitSlop={8}
                      className="pl-2"
                    >
                      {mostrarPassword ? (
                        <EyeOff color={colors.textMuted} size={20} />
                      ) : (
                        <Eye color={colors.textMuted} size={20} />
                      )}
                    </Pressable>
                  </View>
                </View>

                <View className="items-end">
                  <Pressable
                    accessibilityRole="button"
                    onPress={() => setAvisoRecuperacion((prev) => !prev)}
                    hitSlop={6}
                  >
                    <Text className="text-sm font-semibold text-brand">
                      ¿Olvidaste tu contraseña?
                    </Text>
                  </Pressable>
                </View>

                {avisoRecuperacion ? (
                  <View className="rounded-row border border-brand/25 bg-surface-elevated px-3.5 py-2.5">
                    <Text className="text-xs leading-4 text-ink">
                      En modo prototipo puedes ingresar con las credenciales precargadas. La
                      recuperación por correo se habilitará al conectar con el servidor.
                    </Text>
                  </View>
                ) : null}

                {errorValidacion ? (
                  <View className="rounded-row border border-critical/30 bg-critical-soft px-3.5 py-2.5">
                    <Text className="text-xs font-medium text-critical">{errorValidacion}</Text>
                  </View>
                ) : null}

                <View className="pt-1">
                  <PrimaryButton label="Iniciar sesión" onPress={handleIniciarSesion} />
                </View>
              </View>

              {/* Separador y registro de nueva cuenta médica */}
              <View className="my-5 flex-row items-center gap-3">
                <View className="h-px flex-1 bg-edge" />
                <Text className="text-xs font-medium text-ink-muted">o</Text>
                <View className="h-px flex-1 bg-edge" />
              </View>

              <PrimaryButton
                label="Registrar nueva cuenta médica"
                variant="neutral"
                onPress={() => navigation.navigate('RegistroMedico')}
              />
            </View>

            {/* Tarjeta inferior de seguridad y privacidad */}
            <View className="mt-6 flex-row items-start gap-3 rounded-row border border-edge bg-surface p-4">
              <View className="pt-0.5">
                <Shield color={colors.textMuted} size={20} />
              </View>
              <View className="flex-1 gap-0.5">
                <Text className="text-sm font-semibold text-ink">Conexión segura en la nube</Text>
                <Text className="text-xs leading-4 text-ink-muted">
                  Tus consultas y recetas se guardan de forma segura en la nube. El audio temporal
                  nunca se almacena.
                </Text>
              </View>
            </View>
          </View>
        </ScrollView>
      </KeyboardAvoidingView>
    </SafeAreaView>
  );
}
