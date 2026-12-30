import { useNavigation } from '@react-navigation/native';
import { AlertCircle, Check, ChevronDown } from 'lucide-react-native';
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
  ALERGIAS_COMUNES,
  ENFERMEDADES_CRONICAS_COMUNES,
  GRUPOS_SANGUINEOS,
  MENSAJE_CONSENTIMIENTO_OBLIGATORIO,
  TEXTO_DICTADO_PASO_2_SIMULADO,
  validarAntecedentesYConsentimiento,
} from '@contexts/pacientes-agenda/application/validarPaciente';
import { usePacientes } from '@contexts/pacientes-agenda/presentation/PacientesProvider';
import type { AppNavigationProp } from '@shared/navigation';
import { useAppTheme } from '@shared/theme';
import { BotonDictado, EstadoDictadoBanner, useDictadoSimulado } from '@shared/ui/molecules';

/**
 * Pantalla 08 · Antecedentes (2 de 2 · Alergias y Consentimiento de Audio LOPDP obligatorio).
 * Diseño fiel a `Prototipo/08 · Nuevo paciente · 2 de 3.png` + ajuste obligatorio Acta 03:
 * sin Consentimiento de Audio no se guarda el Paciente ni se inicia Consulta.
 */
export function NuevoPacienteConsentimientoScreen() {
  const navigation = useNavigation<AppNavigationProp>();
  const { colors } = useAppTheme();
  const { borradorRegistro, actualizarBorrador, guardarPacienteDesdeBorrador } = usePacientes();

  const [selectorGrupoAbierto, setSelectorGrupoAbierto] = useState(false);
  const [mostrandoOtraAlergia, setMostrandoOtraAlergia] = useState(false);
  const [otraAlergiaTexto, setOtraAlergiaTexto] = useState('');
  const [mostrandoOtraCronica, setMostrandoOtraCronica] = useState(false);
  const [otraCronicaTexto, setOtraCronicaTexto] = useState('');
  const [errorValidacion, setErrorValidacion] = useState<string | null>(null);

  const aplicarDictado = useCallback(
    (texto: string) => {
      setErrorValidacion(null);
      const actual = borradorRegistro.medicacionHabitual.trim();
      const siguienteMedicacion =
        !actual || actual === texto
          ? texto
          : actual.includes(texto)
            ? actual
            : `${actual}, ${texto}`;

      actualizarBorrador({
        medicacionHabitual: siguienteMedicacion,
      });
    },
    [actualizarBorrador, borradorRegistro.medicacionHabitual],
  );

  const dictado = useDictadoSimulado({
    textoSimulado: TEXTO_DICTADO_PASO_2_SIMULADO,
    onTextoDictado: aplicarDictado,
  });

  const alternarAlergia = (nombre: string) => {
    setErrorValidacion(null);
    const existe = borradorRegistro.alergias.includes(nombre);
    const siguientes = existe
      ? borradorRegistro.alergias.filter((item) => item !== nombre)
      : [...borradorRegistro.alergias, nombre];
    actualizarBorrador({ alergias: siguientes, sinAlergias: false });
  };

  const agregarOtraAlergia = () => {
    const limpio = otraAlergiaTexto.trim();
    if (!limpio) {
      return;
    }
    if (!borradorRegistro.alergias.includes(limpio)) {
      actualizarBorrador({
        alergias: [...borradorRegistro.alergias, limpio],
        sinAlergias: false,
      });
    }
    setOtraAlergiaTexto('');
    setMostrandoOtraAlergia(false);
    setErrorValidacion(null);
  };

  const alternarCronica = (nombre: string) => {
    const existe = borradorRegistro.enfermedadesCronicas.includes(nombre);
    const siguientes = existe
      ? borradorRegistro.enfermedadesCronicas.filter((item) => item !== nombre)
      : [...borradorRegistro.enfermedadesCronicas, nombre];
    actualizarBorrador({
      enfermedadesCronicas: siguientes,
      sinEnfermedadesCronicas: false,
    });
  };

  const agregarOtraCronica = () => {
    const limpio = otraCronicaTexto.trim();
    if (!limpio) {
      return;
    }
    if (!borradorRegistro.enfermedadesCronicas.includes(limpio)) {
      actualizarBorrador({
        enfermedadesCronicas: [...borradorRegistro.enfermedadesCronicas, limpio],
        sinEnfermedadesCronicas: false,
      });
    }
    setOtraCronicaTexto('');
    setMostrandoOtraCronica(false);
  };

  const handleGuardar = () => {
    const resultado = validarAntecedentesYConsentimiento(borradorRegistro);
    if (!resultado.valido) {
      setErrorValidacion(resultado.mensajeError);
      return;
    }

    const pacienteId = guardarPacienteDesdeBorrador();
    if (!pacienteId) {
      setErrorValidacion(MENSAJE_CONSENTIMIENTO_OBLIGATORIO);
      return;
    }

    setErrorValidacion(null);
    dictado.cancelar();
    navigation.replace('ExpedientePaciente', { pacienteId });
  };

  const alergiasMostradas = Array.from(
    new Set([...ALERGIAS_COMUNES, ...borradorRegistro.alergias]),
  );
  const cronicasMostradas = Array.from(
    new Set([...ENFERMEDADES_CRONICAS_COMUNES, ...borradorRegistro.enfermedadesCronicas]),
  );
  const consentimientoActivo = borradorRegistro.consentimientoAudio;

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
          <View className="mx-auto w-full max-w-md flex-1 justify-between gap-5">
            <View className="gap-4">
              {/* Indicador 2 de 2 + dictado + barra completa */}
              <View className="gap-2.5">
                <View className="flex-row items-center justify-between">
                  <Text className="text-xs font-medium text-ink-muted">Paso 2 de 2</Text>
                  <BotonDictado
                    estado={dictado.estado}
                    onPress={dictado.alternarDictado}
                    variante="compacto"
                    etiquetaAccesible="Dictar antecedentes o medicación habitual por voz"
                  />
                </View>
                <View className="flex-row gap-2">
                  <View className="h-1.5 flex-1 rounded-full bg-brand" />
                  <View className="h-1.5 flex-1 rounded-full bg-brand" />
                </View>
              </View>

              <EstadoDictadoBanner
                estado={dictado.estado}
                textoInsertadoReciente={dictado.textoInsertadoReciente}
                onDetener={dictado.alternarDictado}
              />

              {/* Tarjeta principal de antecedentes */}
              <View className="gap-4 rounded-card border border-edge bg-surface p-5">
                {/* Grupo sanguíneo + Peso / Talla */}
                <View className="flex-row gap-3">
                  <View className="w-28 gap-1.5">
                    <Text className="text-xs font-medium text-ink-muted">Grupo sang.</Text>
                    <Pressable
                      accessibilityRole="button"
                      accessibilityLabel="Seleccionar grupo sanguíneo"
                      onPress={() => setSelectorGrupoAbierto((prev) => !prev)}
                      className="flex-row items-center justify-between rounded-row border border-edge bg-surface px-3.5 py-3"
                    >
                      <Text className="text-base text-ink" numberOfLines={1}>
                        {borradorRegistro.grupoSanguineo || 'Sin reg.'}
                      </Text>
                      <ChevronDown color={colors.textMuted} size={18} />
                    </Pressable>
                  </View>

                  <View className="flex-1 gap-1.5">
                    <Text className="text-xs font-medium text-ink-muted">Peso (kg)</Text>
                    <TextInput
                      value={borradorRegistro.pesoKgTexto}
                      onChangeText={(valor) => {
                        actualizarBorrador({ pesoKgTexto: valor });
                        setErrorValidacion(null);
                      }}
                      placeholder="72"
                      placeholderTextColor={colors.textMuted}
                      keyboardType="decimal-pad"
                      className="rounded-row border border-edge bg-surface px-3.5 py-3 text-base text-ink"
                    />
                  </View>

                  <View className="flex-1 gap-1.5">
                    <Text className="text-xs font-medium text-ink-muted">Talla (m)</Text>
                    <TextInput
                      value={borradorRegistro.tallaMTexto}
                      onChangeText={(valor) => {
                        actualizarBorrador({ tallaMTexto: valor });
                        setErrorValidacion(null);
                      }}
                      placeholder="1.71"
                      placeholderTextColor={colors.textMuted}
                      keyboardType="decimal-pad"
                      className="rounded-row border border-edge bg-surface px-3.5 py-3 text-base text-ink"
                    />
                  </View>
                </View>

                {selectorGrupoAbierto ? (
                  <View className="flex-row flex-wrap gap-2 rounded-row border border-edge bg-canvas p-2.5">
                    {GRUPOS_SANGUINEOS.map((grupo) => {
                      const valor = grupo === 'Sin registro' ? '' : grupo;
                      const activo = valor === borradorRegistro.grupoSanguineo;
                      return (
                        <Pressable
                          key={grupo}
                          accessibilityRole="button"
                          onPress={() => {
                            actualizarBorrador({ grupoSanguineo: valor });
                            setSelectorGrupoAbierto(false);
                          }}
                          className={
                            activo
                              ? 'rounded-full border border-brand bg-surface-elevated px-3.5 py-1.5'
                              : 'rounded-full border border-edge bg-surface px-3.5 py-1.5'
                          }
                        >
                          <Text
                            className={
                              activo
                                ? 'text-xs font-semibold text-brand'
                                : 'text-xs font-medium text-ink-muted'
                            }
                          >
                            {grupo}
                          </Text>
                        </Pressable>
                      );
                    })}
                  </View>
                ) : null}

                {/* Alergias conocidas * */}
                <View className="gap-2">
                  <Text className="text-xs font-medium text-ink-muted">Alergias conocidas *</Text>
                  <View className="flex-row flex-wrap gap-2">
                    {alergiasMostradas.map((alergia) => {
                      const activa =
                        !borradorRegistro.sinAlergias &&
                        borradorRegistro.alergias.includes(alergia);
                      return (
                        <Pressable
                          key={alergia}
                          accessibilityRole="checkbox"
                          accessibilityState={{ checked: activa }}
                          onPress={() => alternarAlergia(alergia)}
                          className={
                            activa
                              ? 'min-h-11 items-center justify-center rounded-row border-2 border-brand bg-surface-elevated px-4 py-2'
                              : 'min-h-11 items-center justify-center rounded-row border border-edge bg-surface px-4 py-2'
                          }
                        >
                          <Text
                            className={
                              activa
                                ? 'text-sm font-semibold text-brand'
                                : 'text-sm font-medium text-ink'
                            }
                          >
                            {alergia}
                          </Text>
                        </Pressable>
                      );
                    })}

                    <Pressable
                      accessibilityRole="checkbox"
                      accessibilityState={{ checked: borradorRegistro.sinAlergias }}
                      onPress={() => {
                        setErrorValidacion(null);
                        actualizarBorrador({
                          sinAlergias: !borradorRegistro.sinAlergias,
                          alergias: !borradorRegistro.sinAlergias ? [] : borradorRegistro.alergias,
                        });
                      }}
                      className={
                        borradorRegistro.sinAlergias
                          ? 'min-h-11 items-center justify-center rounded-row border-2 border-brand bg-surface-elevated px-4 py-2'
                          : 'min-h-11 items-center justify-center rounded-row border border-edge bg-surface px-4 py-2'
                      }
                    >
                      <Text
                        className={
                          borradorRegistro.sinAlergias
                            ? 'text-sm font-semibold text-brand'
                            : 'text-sm font-medium text-ink'
                        }
                      >
                        Ninguna
                      </Text>
                    </Pressable>

                    <Pressable
                      accessibilityRole="button"
                      onPress={() => setMostrandoOtraAlergia((prev) => !prev)}
                      className="min-h-11 items-center justify-center rounded-row border border-edge bg-surface px-4 py-2"
                    >
                      <Text className="text-sm font-medium text-ink">+ Otra</Text>
                    </Pressable>
                  </View>

                  {mostrandoOtraAlergia ? (
                    <View className="flex-row items-center gap-2 pt-1">
                      <TextInput
                        value={otraAlergiaTexto}
                        onChangeText={setOtraAlergiaTexto}
                        placeholder="Ej. Sulfonamidas, Ibuprofeno…"
                        placeholderTextColor={colors.textMuted}
                        className="flex-1 rounded-row border border-edge bg-canvas px-3.5 py-2.5 text-sm text-ink"
                      />
                      <Pressable
                        accessibilityRole="button"
                        onPress={agregarOtraAlergia}
                        className="min-h-11 items-center justify-center rounded-row bg-cta px-4 py-2.5"
                      >
                        <Text className="text-sm font-semibold text-on-cta">Añadir</Text>
                      </Pressable>
                    </View>
                  ) : null}
                </View>

                <View className="h-px bg-edge" />

                {/* Enfermedades crónicas */}
                <View className="gap-2">
                  <Text className="text-xs font-medium text-ink-muted">Enfermedades crónicas</Text>
                  <View className="flex-row flex-wrap gap-2">
                    {cronicasMostradas.map((enfermedad) => {
                      const activa =
                        !borradorRegistro.sinEnfermedadesCronicas &&
                        borradorRegistro.enfermedadesCronicas.includes(enfermedad);
                      return (
                        <Pressable
                          key={enfermedad}
                          accessibilityRole="checkbox"
                          accessibilityState={{ checked: activa }}
                          onPress={() => alternarCronica(enfermedad)}
                          className={
                            activa
                              ? 'min-h-11 items-center justify-center rounded-row border-2 border-brand bg-surface-elevated px-4 py-2'
                              : 'min-h-11 items-center justify-center rounded-row border border-edge bg-surface px-4 py-2'
                          }
                        >
                          <Text
                            className={
                              activa
                                ? 'text-sm font-semibold text-brand'
                                : 'text-sm font-medium text-ink'
                            }
                          >
                            {enfermedad}
                          </Text>
                        </Pressable>
                      );
                    })}

                    <Pressable
                      accessibilityRole="checkbox"
                      accessibilityState={{ checked: borradorRegistro.sinEnfermedadesCronicas }}
                      onPress={() =>
                        actualizarBorrador({
                          sinEnfermedadesCronicas: !borradorRegistro.sinEnfermedadesCronicas,
                          enfermedadesCronicas: !borradorRegistro.sinEnfermedadesCronicas
                            ? []
                            : borradorRegistro.enfermedadesCronicas,
                        })
                      }
                      className={
                        borradorRegistro.sinEnfermedadesCronicas
                          ? 'min-h-11 items-center justify-center rounded-row border-2 border-brand bg-surface-elevated px-4 py-2'
                          : 'min-h-11 items-center justify-center rounded-row border border-edge bg-surface px-4 py-2'
                      }
                    >
                      <Text
                        className={
                          borradorRegistro.sinEnfermedadesCronicas
                            ? 'text-sm font-semibold text-brand'
                            : 'text-sm font-medium text-ink'
                        }
                      >
                        Ninguna
                      </Text>
                    </Pressable>

                    <Pressable
                      accessibilityRole="button"
                      onPress={() => setMostrandoOtraCronica((prev) => !prev)}
                      className="min-h-11 items-center justify-center rounded-row border border-edge bg-surface px-4 py-2"
                    >
                      <Text className="text-sm font-medium text-ink">+ Otra</Text>
                    </Pressable>
                  </View>

                  {mostrandoOtraCronica ? (
                    <View className="flex-row items-center gap-2 pt-1">
                      <TextInput
                        value={otraCronicaTexto}
                        onChangeText={setOtraCronicaTexto}
                        placeholder="Ej. Gastritis crónica…"
                        placeholderTextColor={colors.textMuted}
                        className="flex-1 rounded-row border border-edge bg-canvas px-3.5 py-2.5 text-sm text-ink"
                      />
                      <Pressable
                        accessibilityRole="button"
                        onPress={agregarOtraCronica}
                        className="min-h-11 items-center justify-center rounded-row bg-cta px-4 py-2.5"
                      >
                        <Text className="text-sm font-semibold text-on-cta">Añadir</Text>
                      </Pressable>
                    </View>
                  ) : null}
                </View>

                {/* Medicación habitual */}
                <View className="gap-1.5">
                  <Text className="text-xs font-medium text-ink-muted">Medicación habitual</Text>
                  <TextInput
                    value={borradorRegistro.medicacionHabitual}
                    onChangeText={(valor) => actualizarBorrador({ medicacionHabitual: valor })}
                    placeholder="Salbutamol inhalador (SOS)"
                    placeholderTextColor={colors.textMuted}
                    multiline
                    numberOfLines={2}
                    textAlignVertical="top"
                    className="min-h-16 rounded-row border border-edge bg-surface px-4 py-3 text-base text-ink"
                  />
                </View>
              </View>

              {/* Tarjeta obligatoria de Consentimiento de Audio (LOPDP · Acta 03) */}
              <View
                className={
                  consentimientoActivo
                    ? 'gap-2.5 rounded-card border border-brand/40 bg-surface p-4'
                    : 'gap-2.5 rounded-card border border-critical/40 bg-surface p-4'
                }
              >
                <Pressable
                  accessibilityRole="checkbox"
                  accessibilityState={{ checked: consentimientoActivo }}
                  onPress={() => {
                    actualizarBorrador({ consentimientoAudio: !consentimientoActivo });
                    setErrorValidacion(null);
                  }}
                  className="flex-row items-start gap-3"
                >
                  <View
                    className={
                      consentimientoActivo
                        ? 'mt-0.5 h-6 w-6 items-center justify-center rounded-md bg-cta'
                        : 'mt-0.5 h-6 w-6 items-center justify-center rounded-md border-2 border-edge bg-canvas'
                    }
                  >
                    {consentimientoActivo ? <Check color={colors.onCta} size={16} /> : null}
                  </View>
                  <View className="flex-1 gap-0.5">
                    <Text className="text-sm font-bold text-ink">
                      Consentimiento de audio (LOPDP) *
                    </Text>
                    <Text className="text-xs leading-4 text-ink-muted">
                      El paciente autoriza escucha y traducción clínica. El audio es temporal y no
                      se almacena.
                    </Text>
                  </View>
                </Pressable>

                {!consentimientoActivo ? (
                  <View className="flex-row items-center gap-2 rounded-row border border-critical/30 bg-critical-soft px-3 py-2">
                    <AlertCircle color={colors.critical} size={16} />
                    <Text className="flex-1 text-xs font-semibold text-critical">
                      {MENSAJE_CONSENTIMIENTO_OBLIGATORIO}
                    </Text>
                  </View>
                ) : null}
              </View>

              {errorValidacion ? (
                <View className="rounded-row border border-critical/30 bg-critical-soft px-3.5 py-2.5">
                  <Text className="text-xs font-medium text-critical">{errorValidacion}</Text>
                </View>
              ) : null}
            </View>

            <View className="pb-2">
              <Pressable
                accessibilityRole="button"
                accessibilityState={{ disabled: !consentimientoActivo }}
                onPress={handleGuardar}
                className={
                  consentimientoActivo
                    ? 'min-h-12 items-center justify-center rounded-button bg-cta px-6 py-3.5 active:opacity-85'
                    : 'min-h-12 items-center justify-center rounded-button bg-cta/40 px-6 py-3.5'
                }
              >
                <Text className="text-center text-base font-semibold text-on-cta">
                  Guardar y abrir expediente
                </Text>
              </Pressable>
            </View>
          </View>
        </ScrollView>
      </KeyboardAvoidingView>
    </SafeAreaView>
  );
}
