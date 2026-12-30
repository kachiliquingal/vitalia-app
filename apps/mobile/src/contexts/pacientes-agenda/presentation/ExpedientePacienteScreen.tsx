import { useNavigation, useRoute, type RouteProp } from '@react-navigation/native';
import { AlertCircle, CheckCircle2, ChevronRight, ShieldAlert } from 'lucide-react-native';
import { useState } from 'react';
import { Pressable, ScrollView, Text, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import {
  MENSAJE_CONSENTIMIENTO_OBLIGATORIO,
  obtenerInicialesPaciente,
} from '@contexts/pacientes-agenda/application/validarPaciente';
import {
  calcularEdad,
  tieneConsentimientoAudio,
  type SexoTipo,
} from '@contexts/pacientes-agenda/domain';
import { usePacientes } from '@contexts/pacientes-agenda/presentation/PacientesProvider';
import type { IdiomaTipo } from '@shared/kernel';
import type { AppNavigationProp, RootStackParamList } from '@shared/navigation';
import { useAppTheme } from '@shared/theme';

type ExpedienteRouteProp = RouteProp<RootStackParamList, 'ExpedientePaciente'>;

const ETIQUETA_SEXO: Readonly<Record<SexoTipo, string>> = {
  femenino: 'Femenino',
  masculino: 'Masculino',
  otro: 'Otro',
};

const ETIQUETA_IDIOMA: Readonly<Record<IdiomaTipo, string>> = {
  espanol: 'Español',
  kichwa: 'Kichwa · Gratis',
  ingles: 'Inglés · PRO',
};

/**
 * Pantalla 09 · Expediente (HC) del Paciente.
 * Diseño fiel a `Prototipo/09 · Ficha del paciente.png` usando Lenguaje Ubicuo («Expediente»)
 * y bloqueo obligatorio LOPDP si falta el Consentimiento de Audio.
 */
export function ExpedientePacienteScreen() {
  const navigation = useNavigation<AppNavigationProp>();
  const route = useRoute<ExpedienteRouteProp>();
  const { colors } = useAppTheme();
  const {
    expedientes,
    obtenerExpediente,
    obtenerHistorialConsultas,
    seleccionarPaciente,
    cargarPacienteEnBorrador,
    actualizarConsentimientoPaciente,
  } = usePacientes();

  const [pacienteActivoId, setPacienteActivoId] = useState<string | null>(
    route.params?.pacienteId ?? null,
  );
  const [errorInicioConsulta, setErrorInicioConsulta] = useState<string | null>(null);

  const expediente = obtenerExpediente(pacienteActivoId);

  if (!expediente) {
    return (
      <SafeAreaView className="flex-1 items-center justify-center bg-canvas p-6">
        <Text className="text-base text-ink-muted">No hay Pacientes registrados todavía.</Text>
      </SafeAreaView>
    );
  }

  const { paciente, antecedentes, alergias } = expediente;
  const edad = calcularEdad(paciente.fecha_nacimiento);
  const iniciales = obtenerInicialesPaciente(paciente.nombres);
  const historial = obtenerHistorialConsultas(paciente.id);
  const autorizadoAudio = tieneConsentimientoAudio(paciente);

  const enfermedadesCronicas = antecedentes
    .filter((item) => item.tipo === 'enfermedad_cronica')
    .map((item) => item.descripcion);
  const medicacionHabitual = antecedentes
    .filter((item) => item.tipo === 'medicacion_habitual')
    .map((item) => item.descripcion);

  const handleEditar = () => {
    cargarPacienteEnBorrador(paciente.id);
    navigation.navigate('NuevoPacienteDatos');
  };

  const handleIniciarConsulta = () => {
    if (!tieneConsentimientoAudio(paciente)) {
      setErrorInicioConsulta(MENSAJE_CONSENTIMIENTO_OBLIGATORIO);
      return;
    }
    setErrorInicioConsulta(null);
    seleccionarPaciente(paciente.id);
    navigation.navigate('Main', { screen: 'Kinti' });
  };

  return (
    <SafeAreaView edges={['left', 'right', 'bottom']} className="flex-1 bg-canvas">
      <ScrollView
        contentContainerStyle={{ flexGrow: 1, paddingHorizontal: 20, paddingVertical: 16 }}
        showsVerticalScrollIndicator={false}
      >
        <View className="mx-auto w-full max-w-md flex-1 justify-between gap-5">
          <View className="gap-4">
            {/* Selector rápido de Pacientes registrados + botón Editar */}
            <View className="flex-row items-center justify-between gap-2">
              <ScrollView
                horizontal
                showsHorizontalScrollIndicator={false}
                contentContainerStyle={{ gap: 8 }}
                className="flex-1"
              >
                {expedientes.map((item) => {
                  const activo = item.paciente.id === paciente.id;
                  return (
                    <Pressable
                      key={item.paciente.id}
                      accessibilityRole="button"
                      onPress={() => {
                        setPacienteActivoId(item.paciente.id);
                        seleccionarPaciente(item.paciente.id);
                        setErrorInicioConsulta(null);
                      }}
                      className={
                        activo
                          ? 'rounded-full border border-brand bg-surface-elevated px-3 py-1.5'
                          : 'rounded-full border border-edge bg-surface px-3 py-1.5'
                      }
                    >
                      <Text
                        className={
                          activo
                            ? 'text-xs font-semibold text-brand'
                            : 'text-xs font-medium text-ink-muted'
                        }
                      >
                        {item.paciente.numero_hc} · {item.paciente.nombres.split(' ')[0]}
                      </Text>
                    </Pressable>
                  );
                })}
              </ScrollView>

              <Pressable
                accessibilityRole="button"
                onPress={handleEditar}
                hitSlop={8}
                className="px-2 py-1"
              >
                <Text className="text-sm font-semibold text-brand">Editar</Text>
              </Pressable>
            </View>

            {/* Tarjeta 1: Identidad del Paciente y HC */}
            <View className="gap-3.5 rounded-card border border-edge bg-surface p-5">
              <View className="flex-row items-center gap-3.5">
                <View className="h-14 w-14 items-center justify-center rounded-full border border-brand/20 bg-surface-elevated">
                  <Text className="text-lg font-bold text-brand">{iniciales}</Text>
                </View>
                <View className="flex-1 gap-0.5">
                  <Text className="text-lg font-bold text-ink">{paciente.nombres}</Text>
                  <Text className="text-xs text-ink-muted">
                    {edad} años · {ETIQUETA_SEXO[paciente.sexo]} · CI {paciente.cedula}
                  </Text>
                </View>
              </View>

              <View className="flex-row flex-wrap items-center gap-2">
                <View
                  className={
                    paciente.idioma === 'ingles'
                      ? 'rounded-row bg-pro-soft px-3.5 py-1.5'
                      : 'rounded-row bg-surface-elevated px-3.5 py-1.5'
                  }
                >
                  <Text
                    className={
                      paciente.idioma === 'ingles'
                        ? 'text-xs font-semibold text-pro'
                        : 'text-xs font-semibold text-brand'
                    }
                  >
                    {ETIQUETA_IDIOMA[paciente.idioma]}
                  </Text>
                </View>

                <View className="rounded-row border border-edge bg-canvas px-3.5 py-1.5">
                  <Text className="text-xs font-semibold text-ink-muted">{paciente.numero_hc}</Text>
                </View>
              </View>
            </View>

            {/* Tarjeta 2: Alergias y Antecedentes */}
            <View className="gap-3 rounded-card border border-edge bg-surface p-5">
              <Text className="text-xs font-semibold uppercase tracking-wider text-ink-muted">
                Alergias y antecedentes
              </Text>

              {alergias.length > 0 ? (
                <View className="flex-row flex-wrap gap-2">
                  {alergias.map((alergia) => (
                    <View
                      key={alergia.id}
                      className="flex-row items-center gap-1.5 rounded-row border border-critical/30 bg-critical-soft px-3 py-1.5"
                    >
                      <AlertCircle color={colors.critical} size={14} />
                      <Text className="text-xs font-semibold text-critical">
                        Alergia: {alergia.descripcion}
                        {alergia.severidad ? ` (${alergia.severidad})` : ''}
                      </Text>
                    </View>
                  ))}
                </View>
              ) : (
                <View className="self-start rounded-row border border-brand/25 bg-surface-elevated px-3.5 py-1.5">
                  <Text className="text-xs font-semibold text-brand">Sin alergias conocidas</Text>
                </View>
              )}

              <Text className="text-xs leading-5 text-ink-muted">
                Grupo {paciente.grupo_sanguineo ?? 'No registrado'}
                {paciente.peso_kg !== null ? ` · ${paciente.peso_kg} kg` : ''}
                {paciente.talla_m !== null ? ` · ${paciente.talla_m} m` : ''}
                {' · '}
                {enfermedadesCronicas.length > 0
                  ? enfermedadesCronicas.join(', ')
                  : 'Sin enfermedades crónicas'}
              </Text>

              {medicacionHabitual.length > 0 ? (
                <Text className="text-xs leading-4 text-ink-muted">
                  Medicación habitual: {medicacionHabitual.join(', ')}
                </Text>
              ) : null}
            </View>

            {/* Estado de Consentimiento de Audio (LOPDP) con verificación interactiva */}
            <View
              className={
                autorizadoAudio
                  ? 'gap-2 rounded-card border border-edge bg-surface p-4'
                  : 'gap-2.5 rounded-card border border-critical/40 bg-surface p-4'
              }
            >
              <View className="flex-row items-center justify-between gap-2">
                <View className="flex-1 flex-row items-center gap-2">
                  {autorizadoAudio ? (
                    <CheckCircle2 color={colors.success} size={18} />
                  ) : (
                    <ShieldAlert color={colors.critical} size={18} />
                  )}
                  <Text className="flex-1 text-xs font-semibold text-ink">
                    {autorizadoAudio
                      ? 'Consentimiento de Audio (LOPDP) activo'
                      : 'Consentimiento de Audio (LOPDP) pendiente'}
                  </Text>
                </View>

                <Pressable
                  accessibilityRole="button"
                  onPress={() => {
                    actualizarConsentimientoPaciente(paciente.id, !autorizadoAudio);
                    setErrorInicioConsulta(null);
                  }}
                  hitSlop={6}
                >
                  <Text className="text-xs font-semibold text-brand">
                    {autorizadoAudio ? 'Simular revocar' : 'Autorizar'}
                  </Text>
                </Pressable>
              </View>

              {!autorizadoAudio ? (
                <View className="rounded-row border border-critical/30 bg-critical-soft px-3 py-2">
                  <Text className="text-xs font-semibold text-critical">
                    {MENSAJE_CONSENTIMIENTO_OBLIGATORIO}
                  </Text>
                </View>
              ) : null}
            </View>

            {/* Tarjeta 3: Historial de Consultas */}
            <View className="gap-2">
              <Text className="text-xs font-semibold uppercase tracking-wider text-ink-muted">
                Historial de consultas ({historial.length})
              </Text>

              <View className="overflow-hidden rounded-card border border-edge bg-surface">
                {historial.length > 0 ? (
                  historial.map((consulta, index) => (
                    <Pressable
                      key={consulta.id}
                      accessibilityRole="button"
                      onPress={() => navigation.navigate('ResumenClinico')}
                      className={
                        index > 0
                          ? 'flex-row items-center justify-between gap-3 border-t border-edge px-5 py-4 active:opacity-75'
                          : 'flex-row items-center justify-between gap-3 px-5 py-4 active:opacity-75'
                      }
                    >
                      <View className="flex-1 gap-0.5">
                        <Text className="text-xs text-ink-muted">{consulta.fechaTexto}</Text>
                        <Text className="text-sm font-bold text-ink">{consulta.titulo}</Text>
                        <Text className="text-xs text-ink-muted">
                          {consulta.tratamientoResumen}
                        </Text>
                      </View>
                      <ChevronRight color={colors.textMuted} size={18} />
                    </Pressable>
                  ))
                ) : (
                  <View className="px-5 py-4">
                    <Text className="text-xs text-ink-muted">
                      Aún no existen Consultas registradas para este Expediente.
                    </Text>
                  </View>
                )}
              </View>
            </View>

            {errorInicioConsulta ? (
              <View className="rounded-row border border-critical/30 bg-critical-soft px-3.5 py-2.5">
                <Text className="text-xs font-semibold text-critical">{errorInicioConsulta}</Text>
              </View>
            ) : null}
          </View>

          <View className="pb-2">
            <Pressable
              accessibilityRole="button"
              accessibilityState={{ disabled: !autorizadoAudio }}
              onPress={handleIniciarConsulta}
              className={
                autorizadoAudio
                  ? 'min-h-12 items-center justify-center rounded-button bg-cta px-6 py-3.5 active:opacity-85'
                  : 'min-h-12 items-center justify-center rounded-button bg-cta/40 px-6 py-3.5'
              }
            >
              <Text className="text-center text-base font-semibold text-on-cta">
                Iniciar consulta con Kinti
              </Text>
            </Pressable>
          </View>
        </View>
      </ScrollView>
    </SafeAreaView>
  );
}
