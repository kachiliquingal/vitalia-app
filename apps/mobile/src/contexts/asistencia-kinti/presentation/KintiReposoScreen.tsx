import { useNavigation } from '@react-navigation/native';
import { AlertCircle, ArrowLeftRight, Wifi } from 'lucide-react-native';
import { useState } from 'react';
import { Image, Pressable, ScrollView, Text, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import type { ModoConsulta } from '@contexts/asistencia-kinti/domain';
import type { IdiomaTipo } from '@shared/kernel';
import type { AppNavigationProp } from '@shared/navigation';
import {
  formatearContadorCuotaDetalle,
  MENSAJE_BLOQUEO_CUOTA,
  useSesionClinica,
} from '@shared/session';
import { useAppTheme } from '@shared/theme';
import { VitaliaLogo } from '@shared/ui/atoms/VitaliaLogo';

const AVATAR_KINTI_DORMIDO = require('../../../../assets/brand/avatar_dormido.png');

const NOMBRE_IDIOMA: Readonly<Record<IdiomaTipo, string>> = {
  espanol: 'Español',
  kichwa: 'Kichwa',
  ingles: 'Inglés · PRO',
};

function inicialesDeNombre(nombres: string): string {
  const partes = nombres.trim().split(/\s+/).filter(Boolean);
  if (partes.length === 0) {
    return 'PA';
  }
  if (partes.length === 1) {
    return partes[0].slice(0, 2).toUpperCase();
  }
  return `${partes[0][0]}${partes[partes.length - 1][0]}`.toUpperCase();
}

/**
 * Pantalla 11 · Kinti en reposo (pestaña Kinti).
 * Diseño fiel a `Prototipo/11 · Kinti en reposo.png` con el mismo contador único
 * de Cuota Diaria (`GET /cuota`) que Pantalla 06 y bloqueo reutilizando Modal A (PF-35).
 */
export function KintiReposoScreen() {
  const navigation = useNavigation<AppNavigationProp>();
  const { colors } = useAppTheme();
  const { cuota, pacienteActivo, pacientesDisponibles, seleccionarPacienteActivo } =
    useSesionClinica();

  const [modoManual, setModoManual] = useState<{
    readonly pacienteId: string;
    readonly modo: ModoConsulta;
  } | null>(null);
  const [avisoLopdpPacienteId, setAvisoLopdpPacienteId] = useState<string | null>(null);

  const modoPorDefecto: ModoConsulta =
    pacienteActivo?.idioma === 'espanol' ? 'mismo_idioma' : 'interprete';
  const modoConsulta: ModoConsulta =
    pacienteActivo && modoManual?.pacienteId === pacienteActivo.id
      ? modoManual.modo
      : modoPorDefecto;
  const avisoLopdp =
    Boolean(pacienteActivo) &&
    !pacienteActivo?.consentimientoAudio &&
    avisoLopdpPacienteId === pacienteActivo?.id;

  const alternarPaciente = () => {
    if (pacientesDisponibles.length <= 1 || !pacienteActivo) {
      return;
    }
    const indiceActual = pacientesDisponibles.findIndex((item) => item.id === pacienteActivo.id);
    const siguiente = pacientesDisponibles[(indiceActual + 1) % pacientesDisponibles.length];
    if (siguiente) {
      seleccionarPacienteActivo(siguiente.id);
    }
  };

  const abrirModalCuota = () => {
    navigation.navigate('PlanYBloqueoModal', {
      motivo: cuota.bloqueada ? 'bloqueo' : 'planes',
    });
  };

  const handleDespertarKinti = () => {
    if (cuota.bloqueada) {
      navigation.navigate('PlanYBloqueoModal', { motivo: 'bloqueo' });
      return;
    }
    if (pacienteActivo && !pacienteActivo.consentimientoAudio) {
      setAvisoLopdpPacienteId(pacienteActivo.id);
      return;
    }
    setAvisoLopdpPacienteId(null);
    if (modoConsulta === 'interprete') {
      navigation.navigate('ConsultaInterprete');
      return;
    }
    navigation.navigate('ConsultaMismoIdioma');
  };

  const textoModo =
    modoConsulta === 'interprete'
      ? pacienteActivo?.idioma === 'ingles'
        ? 'Auto · Inglés ↔ Esp'
        : 'Auto · Kichwa ↔ Esp'
      : 'Mismo idioma · Español';

  return (
    <SafeAreaView edges={['top', 'left', 'right']} className="flex-1 bg-canvas">
      {/* Cabecera propia fiel al prototipo */}
      <View className="border-b border-edge/70 bg-surface px-5 py-3">
        <View className="mx-auto w-full max-w-md flex-row items-center justify-between gap-2">
          <VitaliaLogo size="sm" />
          <View className="flex-row items-center gap-1.5 rounded-full border border-brand/25 bg-surface-elevated px-3 py-1.5">
            <Wifi color={colors.primary} size={13} />
            <Text className="text-xs font-semibold text-brand">En línea</Text>
          </View>
        </View>
      </View>

      <ScrollView
        contentContainerStyle={{ flexGrow: 1, paddingHorizontal: 20, paddingVertical: 16 }}
        showsVerticalScrollIndicator={false}
      >
        <View className="mx-auto w-full max-w-md flex-1 justify-between gap-4">
          <View className="gap-3">
            {/* Tarjeta del Paciente seleccionado con botón rápido de cambio */}
            {pacienteActivo ? (
              <View className="flex-row items-center gap-3 rounded-card border border-edge bg-surface px-4 py-3.5">
                <View className="h-11 w-11 items-center justify-center rounded-full bg-brand">
                  <Text className="text-sm font-bold text-on-cta">
                    {inicialesDeNombre(pacienteActivo.nombres)}
                  </Text>
                </View>

                <View className="flex-1 gap-0.5">
                  <Text className="text-base font-bold text-ink" numberOfLines={1}>
                    {pacienteActivo.nombres}
                  </Text>
                  <Text className="text-xs text-ink-muted" numberOfLines={1}>
                    {pacienteActivo.edad} años · {NOMBRE_IDIOMA[pacienteActivo.idioma]}
                  </Text>
                </View>

                <Pressable
                  accessibilityRole="button"
                  accessibilityLabel="Cambiar Paciente activo"
                  onPress={alternarPaciente}
                  className="h-10 w-10 items-center justify-center rounded-row border border-brand/20 bg-surface-elevated active:opacity-80"
                >
                  <ArrowLeftRight color={colors.primary} size={18} />
                </Pressable>
              </View>
            ) : null}

            {/* Barra del contador único de Cuota Diaria (sincronizada con Pantalla 06) */}
            <View
              className={
                cuota.bloqueada
                  ? 'flex-row items-center justify-between gap-2 rounded-row border border-critical/35 bg-critical-soft px-4 py-2.5'
                  : 'flex-row items-center justify-between gap-2 rounded-row border border-edge bg-surface px-4 py-2.5'
              }
            >
              <Text
                className={
                  cuota.bloqueada
                    ? 'flex-1 text-xs font-semibold text-critical'
                    : 'flex-1 text-xs font-medium text-ink-muted'
                }
              >
                {formatearContadorCuotaDetalle(cuota)}
              </Text>

              <Pressable
                accessibilityRole="button"
                accessibilityLabel="Ver planes y Cuota Diaria"
                onPress={abrirModalCuota}
                className="rounded-button bg-pro px-3.5 py-1.5 active:opacity-85"
              >
                <Text className="text-xs font-bold text-on-cta">
                  {cuota.bloqueada ? 'Ver planes' : 'PRO'}
                </Text>
              </Pressable>
            </View>

            {avisoLopdp ? (
              <View className="flex-row items-center gap-2 rounded-row border border-critical/35 bg-critical-soft px-3.5 py-2.5">
                <AlertCircle color={colors.critical} size={16} />
                <Text className="flex-1 text-xs font-semibold text-critical">
                  Sin esta autorización no se puede usar VITALIA+
                </Text>
              </View>
            ) : null}
          </View>

          {/* Núcleo interactivo: Avatar de Kinti dormido + Despierta a Kinti */}
          <View className="items-center justify-center py-4">
            <Pressable
              accessibilityRole="button"
              accessibilityLabel={
                cuota.bloqueada
                  ? 'Cuota diaria agotada, abrir información de bloqueo'
                  : 'Despertar a Kinti e iniciar Consulta'
              }
              onPress={handleDespertarKinti}
              className="items-center active:opacity-85"
            >
              <View className="h-64 w-64 items-center justify-center rounded-full border border-brand/15 bg-surface-elevated/40">
                <View className="h-52 w-52 items-center justify-center rounded-full border border-brand/50 bg-surface">
                  <View className="h-40 w-40 items-center justify-center overflow-hidden rounded-full bg-surface">
                    <Image
                      source={AVATAR_KINTI_DORMIDO}
                      style={{ width: 152, height: 152 }}
                      resizeMode="contain"
                      accessibilityLabel="Kinti en reposo"
                      accessibilityIgnoresInvertColors
                    />
                  </View>
                </View>
              </View>

              <Text className="mt-5 text-center text-2xl font-bold text-ink">
                {cuota.bloqueada ? 'Cuota diaria agotada' : 'Despierta a Kinti'}
              </Text>
              <Text className="mt-1 max-w-xs text-center text-sm text-ink-muted">
                {cuota.bloqueada ? MENSAJE_BLOQUEO_CUOTA : 'Tú conecta, Kinti documenta.'}
              </Text>
            </Pressable>
          </View>

          {/* Selector inferior de Modo de Consulta */}
          <View className="items-center pb-2">
            <Pressable
              accessibilityRole="button"
              accessibilityLabel="Cambiar Modo de Consulta"
              onPress={() => {
                const siguienteModo: ModoConsulta =
                  modoConsulta === 'interprete' ? 'mismo_idioma' : 'interprete';
                if (pacienteActivo) {
                  setModoManual({ pacienteId: pacienteActivo.id, modo: siguienteModo });
                }
              }}
              className="flex-row items-center gap-2 rounded-full border border-edge bg-surface px-5 py-3 active:opacity-80"
            >
              <ArrowLeftRight color={colors.primary} size={16} />
              <Text className="text-sm font-semibold text-ink">{textoModo}</Text>
            </Pressable>
          </View>
        </View>
      </ScrollView>
    </SafeAreaView>
  );
}
