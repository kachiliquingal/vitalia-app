import type { NavigatorScreenParams } from '@react-navigation/native';
import type {
  NativeStackNavigationProp,
  NativeStackScreenProps,
} from '@react-navigation/native-stack';

/**
 * Pestañas principales de la barra inferior (Figma V3).
 * - Agenda: Pantalla 06 · Inicio · Agenda del día
 * - Kinti: Pantalla 11 · Kinti en reposo
 * - Ajustes: Pantalla 21 · Configuración y voz
 */
export type MainTabParamList = {
  Agenda: undefined;
  Kinti: undefined;
  Ajustes: undefined;
};

/**
 * Rutas completas de VITALIA+ (22 pantallas + 3 modales).
 * Vive en `@shared/navigation` para que las pantallas de cada Bounded Context
 * puedan navegar con tipado estricto sin acoplar contextos ni importar `@app`.
 */
export type RootStackParamList = {
  // Cuenta y Plan (01–05)
  Splash: undefined;
  Login: undefined;
  RegistroMedico: undefined;
  RegistroVoz: undefined;
  HuellaVocalLista: undefined;

  // Navegador con pestañas (06 Agenda · 11 Kinti · 21 Ajustes)
  Main: NavigatorScreenParams<MainTabParamList> | undefined;

  // Pacientes y Agenda (07–09)
  NuevoPacienteDatos: undefined;
  NuevoPacienteConsentimiento: undefined;
  ExpedientePaciente: { pacienteId?: string } | undefined;

  // Signos Vitales (10, 15)
  SensoresMedicos: undefined;
  SignosVitalesManuales: { consultaId?: string } | undefined;

  // Asistencia Kinti (12–14, 16)
  ConsultaMismoIdioma: { consultaId?: string } | undefined;
  ConsultaInterprete: { consultaId?: string } | undefined;
  TranscripcionRapida: { consultaId?: string } | undefined;
  DialogoCierre: { consultaId?: string } | undefined;

  // Atención Clínica (17–20)
  ResumenClinico: { consultaId?: string } | undefined;
  RecetaIndicaciones: { consultaId?: string } | undefined;
  EntregaHablada: { consultaId?: string } | undefined;
  ConsultaGuardada: { consultaId?: string } | undefined;

  // Transversal (22)
  SinConexion: undefined;

  // Modales (A, B, C)
  PlanYBloqueoModal: { motivo?: 'planes' | 'bloqueo' } | undefined;
  AgregarMedicamentoModal: { consultaId?: string } | undefined;
  ConfirmarFinalizarModal: { consultaId?: string } | undefined;
};

export type AppNavigationProp = NativeStackNavigationProp<RootStackParamList>;

export type AppScreenProps<TRoute extends keyof RootStackParamList> = NativeStackScreenProps<
  RootStackParamList,
  TRoute
>;

declare global {
  namespace ReactNavigation {
    // eslint-disable-next-line @typescript-eslint/no-empty-object-type
    interface RootParamList extends RootStackParamList {}
  }
}
