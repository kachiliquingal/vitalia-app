import { useNavigation } from '@react-navigation/native';
import { Image, Text, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import type { AppNavigationProp } from '@shared/navigation';
import { PrimaryButton } from '@shared/ui/atoms/PrimaryButton';
import { VitaliaLogo } from '@shared/ui/atoms/VitaliaLogo';

const AVATAR_KINTI_REPOSO = require('../../../../assets/brand/avatar_reposo.png');

/**
 * Pantalla 01 · Splash · Inicio.
 * Diseño fiel a `Prototipo/01 · Splash · Inicio.png` con NativeWind y tokens del tema.
 */
export function SplashScreen() {
  const navigation = useNavigation<AppNavigationProp>();

  return (
    <SafeAreaView className="flex-1 bg-surface">
      <View className="mx-auto w-full max-w-md flex-1 justify-between px-6 py-8">
        <View className="flex-1 items-center justify-center">
          {/* Anillos concéntricos con avatar oficial de Kinti */}
          <View className="h-64 w-64 items-center justify-center rounded-full border border-edge/60 bg-canvas/30">
            <View className="h-48 w-48 items-center justify-center rounded-full border border-edge bg-canvas/70">
              <View className="h-36 w-36 items-center justify-center overflow-hidden rounded-full border-2 border-surface-elevated bg-surface">
                <Image
                  source={AVATAR_KINTI_REPOSO}
                  style={{ width: 128, height: 128 }}
                  resizeMode="contain"
                  accessibilityLabel="Avatar de Kinti en reposo"
                  accessibilityIgnoresInvertColors
                />
              </View>
            </View>
          </View>

          <View className="mt-4 items-center gap-2.5">
            <VitaliaLogo size="md" />
            <Text className="mt-1 text-center text-2xl font-bold text-ink">
              Tú conecta, Kinti documenta.
            </Text>
            <Text className="max-w-xs text-center text-sm leading-5 text-ink-muted">
              Asistente clínico por voz, sensores médicos e intérprete intercultural en tiempo real.
            </Text>
          </View>
        </View>

        <View className="gap-3 pb-2">
          <PrimaryButton label="Comenzar" onPress={() => navigation.replace('Login')} />
          <Text className="text-center text-xs text-ink-muted">
            Cumplimiento LOPDP · Datos clínicos cifrados
          </Text>
        </View>
      </View>
    </SafeAreaView>
  );
}
