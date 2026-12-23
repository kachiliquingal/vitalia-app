import { createNativeStackNavigator } from '@react-navigation/native-stack';

import { SinConexionScreen } from '@app/screens/SinConexionScreen';
import { ConsultaInterpreteScreen } from '@contexts/asistencia-kinti/presentation/ConsultaInterpreteScreen';
import { ConsultaMismoIdiomaScreen } from '@contexts/asistencia-kinti/presentation/ConsultaMismoIdiomaScreen';
import { DialogoCierreScreen } from '@contexts/asistencia-kinti/presentation/DialogoCierreScreen';
import { TranscripcionRapidaScreen } from '@contexts/asistencia-kinti/presentation/TranscripcionRapidaScreen';
import { AgregarMedicamentoModal } from '@contexts/atencion-clinica/presentation/AgregarMedicamentoModal';
import { ConfirmarFinalizarModal } from '@contexts/atencion-clinica/presentation/ConfirmarFinalizarModal';
import { ConsultaGuardadaScreen } from '@contexts/atencion-clinica/presentation/ConsultaGuardadaScreen';
import { EntregaHabladaScreen } from '@contexts/atencion-clinica/presentation/EntregaHabladaScreen';
import { RecetaIndicacionesScreen } from '@contexts/atencion-clinica/presentation/RecetaIndicacionesScreen';
import { ResumenClinicoScreen } from '@contexts/atencion-clinica/presentation/ResumenClinicoScreen';
import { HuellaVocalListaScreen } from '@contexts/cuenta-plan/presentation/HuellaVocalListaScreen';
import { LoginScreen } from '@contexts/cuenta-plan/presentation/LoginScreen';
import { PlanYBloqueoModal } from '@contexts/cuenta-plan/presentation/PlanYBloqueoModal';
import { RegistroMedicoScreen } from '@contexts/cuenta-plan/presentation/RegistroMedicoScreen';
import { RegistroVozScreen } from '@contexts/cuenta-plan/presentation/RegistroVozScreen';
import { SplashScreen } from '@contexts/cuenta-plan/presentation/SplashScreen';
import { ExpedientePacienteScreen } from '@contexts/pacientes-agenda/presentation/ExpedientePacienteScreen';
import { NuevoPacienteConsentimientoScreen } from '@contexts/pacientes-agenda/presentation/NuevoPacienteConsentimientoScreen';
import { NuevoPacienteDatosScreen } from '@contexts/pacientes-agenda/presentation/NuevoPacienteDatosScreen';
import { SensoresMedicosScreen } from '@contexts/signos-vitales/presentation/SensoresMedicosScreen';
import { SignosVitalesManualesScreen } from '@contexts/signos-vitales/presentation/SignosVitalesManualesScreen';
import type { RootStackParamList } from '@shared/navigation';
import { useAppTheme } from '@shared/theme';

import { MainTabs } from './MainTabs';

const Stack = createNativeStackNavigator<RootStackParamList>();

/**
 * Navegación raíz de VITALIA+ · 22 pantallas y 3 modales (Prototipo V3).
 * Orquesta las pantallas de los 5 Bounded Contexts sin acoplarlos entre sí.
 */
export function RootNavigator() {
  const { colors } = useAppTheme();

  return (
    <Stack.Navigator
      initialRouteName="Splash"
      screenOptions={{
        headerStyle: { backgroundColor: colors.background },
        headerTintColor: colors.text,
        headerShadowVisible: false,
        contentStyle: { backgroundColor: colors.background },
      }}
    >
      {/* Cuenta y Plan (01–05) */}
      <Stack.Screen name="Splash" component={SplashScreen} options={{ headerShown: false }} />
      <Stack.Screen name="Login" component={LoginScreen} options={{ headerShown: false }} />
      <Stack.Screen
        name="RegistroMedico"
        component={RegistroMedicoScreen}
        options={{ title: 'Registro médico' }}
      />
      <Stack.Screen
        name="RegistroVoz"
        component={RegistroVozScreen}
        options={{ title: 'Registra tu voz' }}
      />
      <Stack.Screen
        name="HuellaVocalLista"
        component={HuellaVocalListaScreen}
        options={{ title: 'Perfil de voz' }}
      />

      {/* Pestañas principales (06 Agenda · 11 Kinti · 21 Ajustes) */}
      <Stack.Screen name="Main" component={MainTabs} options={{ headerShown: false }} />

      {/* Pacientes y Agenda (07–09) */}
      <Stack.Screen
        name="NuevoPacienteDatos"
        component={NuevoPacienteDatosScreen}
        options={{ title: 'Nuevo paciente' }}
      />
      <Stack.Screen
        name="NuevoPacienteConsentimiento"
        component={NuevoPacienteConsentimientoScreen}
        options={{ title: 'Antecedentes' }}
      />
      <Stack.Screen
        name="ExpedientePaciente"
        component={ExpedientePacienteScreen}
        options={{ title: 'Expediente' }}
      />

      {/* Signos Vitales (10, 15) */}
      <Stack.Screen
        name="SensoresMedicos"
        component={SensoresMedicosScreen}
        options={{ title: 'Sensores médicos' }}
      />
      <Stack.Screen
        name="SignosVitalesManuales"
        component={SignosVitalesManualesScreen}
        options={{ title: 'Signos vitales' }}
      />

      {/* Asistencia Kinti (12–14, 16) */}
      <Stack.Screen
        name="ConsultaMismoIdioma"
        component={ConsultaMismoIdiomaScreen}
        options={{ title: 'Consulta · Mismo idioma' }}
      />
      <Stack.Screen
        name="ConsultaInterprete"
        component={ConsultaInterpreteScreen}
        options={{ title: 'Intérprete Kichwa' }}
      />
      <Stack.Screen
        name="TranscripcionRapida"
        component={TranscripcionRapidaScreen}
        options={{ title: 'Transcripción' }}
      />
      <Stack.Screen
        name="DialogoCierre"
        component={DialogoCierreScreen}
        options={{ title: 'Diálogo con Kinti' }}
      />

      {/* Atención Clínica (17–20) */}
      <Stack.Screen
        name="ResumenClinico"
        component={ResumenClinicoScreen}
        options={{ title: 'Resumen final' }}
      />
      <Stack.Screen
        name="RecetaIndicaciones"
        component={RecetaIndicacionesScreen}
        options={{ title: 'Receta e indicaciones' }}
      />
      <Stack.Screen
        name="EntregaHablada"
        component={EntregaHabladaScreen}
        options={{ title: 'Receta al paciente' }}
      />
      <Stack.Screen
        name="ConsultaGuardada"
        component={ConsultaGuardadaScreen}
        options={{ title: 'Consulta registrada' }}
      />

      {/* Transversal (22) */}
      <Stack.Screen
        name="SinConexion"
        component={SinConexionScreen}
        options={{ title: 'Sin conexión a internet' }}
      />

      {/* Modales (A, B, C) */}
      <Stack.Group screenOptions={{ presentation: 'modal' }}>
        <Stack.Screen
          name="PlanYBloqueoModal"
          component={PlanYBloqueoModal}
          options={{ title: 'VITALIA+ PRO' }}
        />
        <Stack.Screen
          name="AgregarMedicamentoModal"
          component={AgregarMedicamentoModal}
          options={{ title: 'Agregar medicamento' }}
        />
        <Stack.Screen
          name="ConfirmarFinalizarModal"
          component={ConfirmarFinalizarModal}
          options={{ title: '¿Finalizar esta consulta?' }}
        />
      </Stack.Group>
    </Stack.Navigator>
  );
}
