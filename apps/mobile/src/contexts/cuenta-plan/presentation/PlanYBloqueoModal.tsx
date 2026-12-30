import { useNavigation, useRoute, type RouteProp } from '@react-navigation/native';
import { Check, Clock, Sparkles, X } from 'lucide-react-native';
import { useState } from 'react';
import { Pressable, ScrollView, Text, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import { PRECIOS_PLAN_USD, type PlanTipo } from '@contexts/cuenta-plan/domain';
import {
  useCuentaPlan,
  type EscenarioCuotaCuenta,
} from '@contexts/cuenta-plan/presentation/CuentaPlanProvider';
import type { AppNavigationProp, RootStackParamList } from '@shared/navigation';
import { MENSAJE_BLOQUEO_CUOTA } from '@shared/session';
import { useAppTheme } from '@shared/theme';

type ModalARouteProp = RouteProp<RootStackParamList, 'PlanYBloqueoModal'>;
type PlanPagoSeleccionado = Exclude<PlanTipo, 'esencial'>;

const BENEFICIOS_PRO: readonly string[] = [
  'Consultas ilimitadas todos los días',
  'Intérprete Inglés ↔ Español en vivo',
  'Entrega Hablada en Español, Kichwa e Inglés',
];

const OPCIONES_ESCENARIO_QA: readonly {
  readonly id: EscenarioCuotaCuenta;
  readonly etiqueta: string;
}[] = [
  { id: 'normal', etiqueta: '7/10 Normal' },
  { id: 'conPremio', etiqueta: '10/11 +1 Extra' },
  { id: 'bloqueada', etiqueta: '11/11 Bloqueada' },
];

function formatearPrecioUsd(valor: number): string {
  return `$${valor.toFixed(2).replace('.', ',')}`;
}

/**
 * Modal A · Planes VITALIA+ ($3,99 Ilimitado / $4,99 PRO) y Bloqueo por Cuota Diaria.
 * Fiel a `Prototipo/Modal A · Plan VITALIA+ PRO.png` con ajustes aprobados del Acta 03:
 * sin exportación PDF, Kichwa 100 % gratuito por accesibilidad y reutilización como Bloqueo.
 */
export function PlanYBloqueoModal() {
  const navigation = useNavigation<AppNavigationProp>();
  const route = useRoute<ModalARouteProp>();
  const { colors } = useAppTheme();
  const { cuota, aplicarEscenarioCuota, cambiarPlanSimulado } = useCuentaPlan();

  const [planSeleccionado, setPlanSeleccionado] = useState<PlanPagoSeleccionado>(() =>
    cuota.plan === 'ilimitado' ? 'ilimitado' : 'pro',
  );
  const [avisoSimulacion, setAvisoSimulacion] = useState<string | null>(null);

  const esBloqueo = route.params?.motivo === 'bloqueo' || cuota.bloqueada;
  const precioPro = formatearPrecioUsd(PRECIOS_PLAN_USD.pro);
  const precioIlimitado = formatearPrecioUsd(PRECIOS_PLAN_USD.ilimitado);
  const planSeleccionadoYaActivo = cuota.plan === planSeleccionado;

  const escenarioActivo: EscenarioCuotaCuenta | null =
    cuota.plan !== 'esencial'
      ? null
      : cuota.bloqueada
        ? 'bloqueada'
        : cuota.premio_otorgado
          ? 'conPremio'
          : 'normal';

  const handleActivarPlanSimulado = () => {
    cambiarPlanSimulado(planSeleccionado);
    const nombrePlan = planSeleccionado === 'pro' ? 'Plan PRO' : 'Consultas Ilimitadas';
    setAvisoSimulacion(
      `${nombrePlan} activado en modo simulación local (sin pasarela de pago en el prototipo).`,
    );
  };

  const handleCambiarEscenario = (escenario: EscenarioCuotaCuenta) => {
    aplicarEscenarioCuota(escenario);
    setAvisoSimulacion(null);
  };

  const restantesHoy = cuota.consultas_restantes ?? 0;
  const etiquetaSeguirGratis = esBloqueo
    ? 'Entendido, volver'
    : cuota.plan === 'esencial'
      ? `Seguir gratis (${restantesHoy} ${restantesHoy === 1 ? 'consulta restante' : 'consultas restantes'} hoy)`
      : 'Cerrar y continuar';

  return (
    <SafeAreaView className="flex-1 bg-canvas">
      <ScrollView
        contentContainerStyle={{ flexGrow: 1, justifyContent: 'center', padding: 20 }}
        showsVerticalScrollIndicator={false}
      >
        <View className="mx-auto w-full max-w-md overflow-hidden rounded-card border border-edge bg-surface">
          {/* Cabecera morada fiel a Modal A */}
          <View className="bg-pro px-5 pb-5 pt-5">
            <View className="flex-row items-start justify-between gap-3">
              <View className="flex-1">
                <Text className="text-[11px] font-semibold uppercase tracking-wider text-on-cta/80">
                  {esBloqueo
                    ? 'CUOTA DIARIA AGOTADA · REINICIO 00:00'
                    : cuota.plan === 'esencial'
                      ? 'PLANES VITALIA+ · ACCESIBILIDAD CLÍNICA'
                      : `PLAN ACTIVO · ${cuota.plan === 'pro' ? 'VITALIA+ PRO' : 'ILIMITADO'}`}
                </Text>
                <Text className="mt-1 text-2xl font-extrabold text-on-cta">
                  {esBloqueo ? 'Cuota Diaria alcanzada' : 'VITALIA+ PRO'}
                </Text>
                <Text className="mt-1 text-sm leading-5 text-on-cta/90">
                  {esBloqueo
                    ? 'Continúa mañana a las 00:00 o simula un plan ilimitado para seguir atendiendo.'
                    : 'Sin límites diarios y traducción clínica avanzada.'}
                </Text>
              </View>

              <Pressable
                accessibilityRole="button"
                accessibilityLabel="Cerrar modal de planes"
                onPress={() => navigation.goBack()}
                hitSlop={6}
                className="h-10 w-10 items-center justify-center rounded-full bg-surface active:opacity-80"
              >
                <X color={colors.pro} size={20} />
              </Pressable>
            </View>
          </View>

          <View className="gap-4 px-5 py-5">
            {/* Banner obligatorio cuando Modal A se reutiliza como Bloqueo */}
            {esBloqueo ? (
              <View className="flex-row items-start gap-3 rounded-row border border-critical/30 bg-critical-soft px-4 py-3">
                <Clock color={colors.critical} size={18} />
                <View className="flex-1">
                  <Text className="text-sm font-bold text-critical">{MENSAJE_BLOQUEO_CUOTA}</Text>
                  <Text className="mt-0.5 text-xs leading-4 text-ink-muted">
                    Completaste {cuota.consultas_completadas}/{cuota.limite_diario ?? 11} consultas
                    de hoy (incluye tu +1 Consulta Extra del Plan Esencial).
                  </Text>
                </View>
              </View>
            ) : null}

            {/* Pastilla de accesibilidad Kichwa */}
            <View className="flex-row items-center gap-2.5 rounded-row border border-brand/20 bg-surface-elevated px-4 py-3">
              <Check color={colors.success} size={18} />
              <Text className="flex-1 text-sm font-semibold text-brand">
                Kichwa ↔ Español es siempre 100 % gratuito
              </Text>
            </View>

            {/* Tarjeta Plan PRO Completo ($4,99 / mes) · Sin exportación PDF */}
            <Pressable
              accessibilityRole="button"
              accessibilityState={{ selected: planSeleccionado === 'pro' }}
              onPress={() => {
                setPlanSeleccionado('pro');
                setAvisoSimulacion(null);
              }}
              className={
                planSeleccionado === 'pro'
                  ? 'rounded-card border-2 border-pro bg-pro-soft p-4 active:opacity-90'
                  : 'rounded-card border border-edge bg-surface p-4 active:opacity-90'
              }
            >
              <View className="flex-row items-center justify-between gap-2">
                <Text className="text-base font-bold text-ink">Plan PRO Completo</Text>
                <View className="rounded-full bg-pro px-2.5 py-1">
                  <Text className="text-[11px] font-bold text-on-cta">SOLO +$1 · PRO</Text>
                </View>
              </View>

              <Text className="mt-1.5 text-2xl font-extrabold text-pro">{precioPro} / mes</Text>

              <View className="mt-3 gap-1.5">
                {BENEFICIOS_PRO.map((beneficio) => (
                  <View key={beneficio} className="flex-row items-center gap-2">
                    <Check color={colors.pro} size={15} />
                    <Text className="flex-1 text-xs font-medium text-ink-muted">{beneficio}</Text>
                  </View>
                ))}
              </View>
            </Pressable>

            {/* Tarjeta Consultas Ilimitadas ($3,99 / mes) */}
            <Pressable
              accessibilityRole="button"
              accessibilityState={{ selected: planSeleccionado === 'ilimitado' }}
              onPress={() => {
                setPlanSeleccionado('ilimitado');
                setAvisoSimulacion(null);
              }}
              className={
                planSeleccionado === 'ilimitado'
                  ? 'rounded-card border-2 border-brand bg-surface-elevated p-4 active:opacity-90'
                  : 'rounded-card border border-edge bg-surface p-4 active:opacity-90'
              }
            >
              <View className="flex-row items-baseline justify-between gap-2">
                <Text className="text-base font-bold text-ink">Consultas Ilimitadas</Text>
                <Text className="text-lg font-extrabold text-brand">{precioIlimitado} / mes</Text>
              </View>

              <Text className="mt-1.5 text-xs leading-5 text-ink-muted">
                Consultas ilimitadas en Español y Kichwa. Ideal si no necesitas idiomas adicionales.
              </Text>
            </Pressable>

            {/* Aviso de simulación local al cambiar de plan */}
            {avisoSimulacion ? (
              <View className="flex-row items-start gap-2 rounded-row border border-brand/25 bg-surface-elevated px-3.5 py-2.5">
                <Sparkles color={colors.primary} size={16} />
                <Text className="flex-1 text-xs font-medium text-ink">{avisoSimulacion}</Text>
              </View>
            ) : null}

            {/* Botón CTA principal */}
            <Pressable
              accessibilityRole="button"
              disabled={planSeleccionadoYaActivo}
              onPress={handleActivarPlanSimulado}
              className={
                planSeleccionadoYaActivo
                  ? 'min-h-12 items-center justify-center rounded-button border border-edge bg-canvas px-5 py-3.5'
                  : planSeleccionado === 'pro'
                    ? 'min-h-12 items-center justify-center rounded-button bg-pro px-5 py-3.5 active:opacity-85'
                    : 'min-h-12 items-center justify-center rounded-button bg-cta px-5 py-3.5 active:opacity-85'
              }
            >
              <Text
                className={
                  planSeleccionadoYaActivo
                    ? 'text-sm font-bold text-ink-muted'
                    : 'text-sm font-bold tracking-wide text-on-cta'
                }
              >
                {planSeleccionadoYaActivo
                  ? `PLAN ${planSeleccionado === 'pro' ? 'PRO' : 'ILIMITADO'} ACTIVO (SIMULADO)`
                  : planSeleccionado === 'pro'
                    ? `ACTIVAR PRO · ${precioPro}/MES`
                    : `ACTIVAR ILIMITADO · ${precioIlimitado}/MES`}
              </Text>
            </Pressable>

            {/* Botón secundario */}
            <Pressable
              accessibilityRole="button"
              onPress={() => navigation.goBack()}
              className="min-h-11 items-center justify-center rounded-button py-2 active:opacity-70"
            >
              <Text className="text-sm font-semibold text-ink-muted">{etiquetaSeguirGratis}</Text>
            </Pressable>

            <Text className="text-center text-xs text-ink-muted">
              Cancela cuando quieras · Sin pasarela de pago en el prototipo
            </Text>

            {/* Selector discreto QA para probar el contador único en 06, 11 y Modal A */}
            <View className="mt-1 border-t border-edge pt-3.5">
              <Text className="text-[11px] font-semibold uppercase tracking-wide text-ink-muted">
                Simulación QA · Cuota Diaria (GET /cuota)
              </Text>
              <View className="mt-2 flex-row flex-wrap gap-2">
                {OPCIONES_ESCENARIO_QA.map((opcion) => {
                  const activo = escenarioActivo === opcion.id;
                  return (
                    <Pressable
                      key={opcion.id}
                      accessibilityRole="button"
                      onPress={() => handleCambiarEscenario(opcion.id)}
                      className={
                        activo
                          ? 'rounded-full border border-brand bg-surface-elevated px-3 py-1.5 active:opacity-80'
                          : 'rounded-full border border-edge bg-canvas px-3 py-1.5 active:opacity-80'
                      }
                    >
                      <Text
                        className={
                          activo
                            ? 'text-xs font-semibold text-brand'
                            : 'text-xs font-medium text-ink-muted'
                        }
                      >
                        {opcion.etiqueta}
                      </Text>
                    </Pressable>
                  );
                })}
              </View>
            </View>
          </View>
        </View>
      </ScrollView>
    </SafeAreaView>
  );
}
