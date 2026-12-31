import { useNavigation } from '@react-navigation/native';
import { AlertCircle, ChevronRight, Plus, Search, Wifi, X } from 'lucide-react-native';
import { useMemo, useState } from 'react';
import { Pressable, ScrollView, Text, TextInput, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import { obtenerInicialesPaciente } from '@contexts/pacientes-agenda/application/validarPaciente';
import { calcularEdad } from '@contexts/pacientes-agenda/domain';
import { usePacientes } from '@contexts/pacientes-agenda/presentation/PacientesProvider';
import type { IdiomaTipo } from '@shared/kernel';
import type { AppNavigationProp } from '@shared/navigation';
import {
  formatearContadorCuotaCompacto,
  MENSAJE_BLOQUEO_CUOTA,
  useSesionClinica,
} from '@shared/session';
import { useAppTheme } from '@shared/theme';
import { VitaliaLogo } from '@shared/ui/atoms/VitaliaLogo';

const HORARIOS_DEMO = ['09:30', '10:00', '10:30', '11:15', '11:45', '12:15'] as const;

const BADGE_IDIOMA: Readonly<
  Record<
    IdiomaTipo,
    { readonly etiqueta: string; readonly contenedor: string; readonly texto: string }
  >
> = {
  kichwa: {
    etiqueta: 'Kichwa',
    contenedor: 'bg-surface-elevated border border-brand/20',
    texto: 'text-brand',
  },
  espanol: {
    etiqueta: 'Español',
    contenedor: 'bg-canvas border border-edge',
    texto: 'text-ink-muted',
  },
  ingles: {
    etiqueta: 'PRO',
    contenedor: 'bg-pro-soft border border-pro/25',
    texto: 'text-pro',
  },
};

function normalizarBusqueda(texto: string): string {
  return texto
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .toLowerCase()
    .trim();
}

/**
 * Pantalla 06 · Inicio · Agenda del día (pestaña Agenda).
 * Diseño fiel a `Prototipo/06 · Inicio · Agenda del día.png` con buscador
 * y contador único de Cuota Diaria sincronizado con `GET /cuota` (PF-35).
 */
export function AgendaDiaScreen() {
  const navigation = useNavigation<AppNavigationProp>();
  const { colors } = useAppTheme();
  const { medico, cuota } = useSesionClinica();
  const { expedientes, pacienteSeleccionadoId, seleccionarPaciente, reiniciarBorrador } =
    usePacientes();

  const [busqueda, setBusqueda] = useState('');

  const expedientesFiltrados = useMemo(() => {
    const termino = normalizarBusqueda(busqueda);
    if (!termino) {
      return expedientes;
    }
    return expedientes.filter(({ paciente }) => {
      const nombre = normalizarBusqueda(paciente.nombres);
      const hc = normalizarBusqueda(paciente.numero_hc);
      return nombre.includes(termino) || paciente.cedula.includes(termino) || hc.includes(termino);
    });
  }, [busqueda, expedientes]);

  const abrirNuevoPaciente = () => {
    reiniciarBorrador();
    navigation.navigate('NuevoPacienteDatos');
  };

  const abrirModalCuota = () => {
    navigation.navigate('PlanYBloqueoModal', {
      motivo: cuota.bloqueada ? 'bloqueo' : 'planes',
    });
  };

  const etiquetaCuota = formatearContadorCuotaCompacto(cuota);

  return (
    <SafeAreaView edges={['top', 'left', 'right']} className="flex-1 bg-canvas">
      {/* Cabecera propia fiel al prototipo: Logo · En línea · Contador único de Cuota */}
      <View className="border-b border-edge/70 bg-surface px-5 py-3">
        <View className="mx-auto w-full max-w-md flex-row items-center justify-between gap-2">
          <VitaliaLogo size="sm" />

          <View className="flex-row items-center gap-2">
            <View className="flex-row items-center gap-1.5 rounded-full border border-brand/25 bg-surface-elevated px-3 py-1.5">
              <Wifi color={colors.primary} size={13} />
              <Text className="text-xs font-semibold text-brand">En línea</Text>
            </View>

            <Pressable
              accessibilityRole="button"
              accessibilityLabel={`Cuota diaria: ${etiquetaCuota}`}
              onPress={abrirModalCuota}
              className={
                cuota.bloqueada
                  ? 'rounded-full border border-critical/35 bg-critical-soft px-3 py-1.5 active:opacity-80'
                  : 'rounded-full border border-pro/25 bg-pro-soft px-3 py-1.5 active:opacity-80'
              }
            >
              <Text
                className={
                  cuota.bloqueada ? 'text-xs font-bold text-critical' : 'text-xs font-bold text-pro'
                }
              >
                {etiquetaCuota}
              </Text>
            </Pressable>
          </View>
        </View>
      </View>

      <ScrollView
        contentContainerStyle={{ flexGrow: 1, paddingHorizontal: 20, paddingVertical: 16 }}
        keyboardShouldPersistTaps="handled"
        showsVerticalScrollIndicator={false}
      >
        <View className="mx-auto w-full max-w-md gap-4">
          {/* Tarjeta destacada del Médico + botón Nuevo Paciente + estado sensores */}
          <View className="gap-3.5 rounded-card bg-brand-dark p-5">
            <View className="flex-row items-start justify-between gap-3">
              <View className="flex-1 gap-1">
                <Text
                  className="text-xs font-semibold uppercase tracking-wider text-on-cta/75"
                  numberOfLines={1}
                >
                  {medico.centroSalud} · Hoy
                </Text>
                <Text className="text-2xl font-bold text-on-cta" numberOfLines={2}>
                  {medico.nombres}
                </Text>
              </View>

              <Pressable
                accessibilityRole="button"
                accessibilityLabel="Registrar nuevo Paciente"
                onPress={abrirNuevoPaciente}
                className="h-12 w-12 items-center justify-center rounded-row bg-surface active:opacity-85"
              >
                <Plus color={colors.primary} size={24} />
              </Pressable>
            </View>

            <Pressable
              accessibilityRole="button"
              onPress={() => navigation.navigate('SensoresMedicos')}
              className="flex-row items-center gap-2 self-start rounded-full bg-on-cta/15 px-3.5 py-2 active:opacity-80"
            >
              <View className="h-2 w-2 rounded-full bg-on-cta" />
              <Text className="text-xs font-medium text-on-cta">
                Sensores · Termómetro y SpO₂ listos
              </Text>
            </Pressable>
          </View>

          {/* Aviso visible si la cuota diaria llegó al límite */}
          {cuota.bloqueada ? (
            <Pressable
              accessibilityRole="button"
              onPress={abrirModalCuota}
              className="flex-row items-center gap-2.5 rounded-row border border-critical/35 bg-critical-soft px-4 py-3 active:opacity-80"
            >
              <AlertCircle color={colors.critical} size={18} />
              <Text className="flex-1 text-xs font-semibold text-critical">
                {MENSAJE_BLOQUEO_CUOTA}
              </Text>
              <ChevronRight color={colors.critical} size={16} />
            </Pressable>
          ) : null}

          {/* Buscador de Paciente por nombre, cédula o HC */}
          <View className="flex-row items-center gap-2.5 rounded-row border border-edge bg-surface px-4 py-2.5">
            <Search color={colors.primary} size={18} />
            <TextInput
              value={busqueda}
              onChangeText={setBusqueda}
              placeholder="Buscar paciente o cédula..."
              placeholderTextColor={colors.textMuted}
              className="flex-1 py-1 text-sm text-ink"
            />
            {busqueda.length > 0 ? (
              <Pressable
                accessibilityRole="button"
                accessibilityLabel="Limpiar búsqueda"
                onPress={() => setBusqueda('')}
                hitSlop={8}
              >
                <X color={colors.textMuted} size={16} />
              </Pressable>
            ) : null}
          </View>

          {/* Lista de Consultas de hoy */}
          <View className="gap-2.5">
            <Text className="text-xs font-bold uppercase tracking-wider text-brand">
              Consultas de hoy ({expedientesFiltrados.length})
            </Text>

            <View className="overflow-hidden rounded-card border border-edge bg-surface">
              {expedientesFiltrados.length > 0 ? (
                expedientesFiltrados.map(({ paciente, alergias }, index) => {
                  const edad = calcularEdad(paciente.fecha_nacimiento);
                  const iniciales = obtenerInicialesPaciente(paciente.nombres);
                  const esActivo =
                    paciente.id === pacienteSeleccionadoId ||
                    (index === 0 && !pacienteSeleccionadoId);
                  const horario = HORARIOS_DEMO[index % HORARIOS_DEMO.length];
                  const badge = BADGE_IDIOMA[paciente.idioma];

                  return (
                    <Pressable
                      key={paciente.id}
                      accessibilityRole="button"
                      onPress={() => {
                        seleccionarPaciente(paciente.id);
                        navigation.navigate('ExpedientePaciente', { pacienteId: paciente.id });
                      }}
                      className={
                        index > 0
                          ? 'flex-row items-center gap-3 border-t border-edge px-4 py-4 active:opacity-75'
                          : 'flex-row items-center gap-3 px-4 py-4 active:opacity-75'
                      }
                    >
                      {/* Acento izquierdo en el Paciente seleccionado */}
                      <View
                        className={
                          esActivo
                            ? 'h-10 w-1 rounded-full bg-brand'
                            : 'h-10 w-1 rounded-full bg-transparent'
                        }
                      />

                      <View
                        className={
                          esActivo
                            ? 'h-12 w-12 items-center justify-center rounded-full bg-brand'
                            : 'h-12 w-12 items-center justify-center rounded-full border border-edge bg-canvas'
                        }
                      >
                        <Text
                          className={
                            esActivo
                              ? 'text-sm font-bold text-on-cta'
                              : 'text-sm font-bold text-ink-muted'
                          }
                        >
                          {iniciales}
                        </Text>
                      </View>

                      <View className="flex-1 gap-0.5">
                        <Text className="text-base font-bold text-ink" numberOfLines={1}>
                          {paciente.nombres}
                        </Text>
                        <Text className="text-xs text-ink-muted" numberOfLines={1}>
                          {horario} · {edad} años · {paciente.numero_hc}
                          {alergias.length > 0 ? ' · Alergia' : ''}
                        </Text>
                      </View>

                      <View className={`rounded-row px-3 py-1 ${badge.contenedor}`}>
                        <Text className={`text-xs font-semibold ${badge.texto}`}>
                          {badge.etiqueta}
                        </Text>
                      </View>

                      <ChevronRight color={colors.textMuted} size={18} />
                    </Pressable>
                  );
                })
              ) : (
                <View className="items-center gap-3 px-5 py-8">
                  <Text className="text-center text-sm text-ink-muted">
                    No se encontraron Pacientes para «{busqueda}».
                  </Text>
                  <Pressable
                    accessibilityRole="button"
                    onPress={abrirNuevoPaciente}
                    className="rounded-button bg-cta px-4 py-2.5"
                  >
                    <Text className="text-xs font-semibold text-on-cta">
                      Registrar nuevo Paciente
                    </Text>
                  </Pressable>
                </View>
              )}
            </View>
          </View>
        </View>
      </ScrollView>
    </SafeAreaView>
  );
}
