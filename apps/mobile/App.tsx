import './global.css';

import { NavigationContainer } from '@react-navigation/native';
import { StatusBar } from 'expo-status-bar';
import { useMemo, type ReactNode } from 'react';
import { SafeAreaProvider } from 'react-native-safe-area-context';

import { buildNavigationTheme } from '@app/navigation/navigationTheme';
import { RootNavigator } from '@app/navigation/RootNavigator';
import {
  GET_CUOTA_ESCENARIOS_MOCK,
  GET_CUOTA_MOCK,
  MEDICO_MOCK,
  SESION_AUTH_MOCK,
} from '@contexts/cuenta-plan/infrastructure';
import {
  CuentaPlanProvider,
  useCuentaPlan,
} from '@contexts/cuenta-plan/presentation/CuentaPlanProvider';
import { calcularEdad } from '@contexts/pacientes-agenda/domain';
import { ANTECEDENTES_MOCK, PACIENTES_MOCK } from '@contexts/pacientes-agenda/infrastructure';
import {
  PacientesProvider,
  usePacientes,
} from '@contexts/pacientes-agenda/presentation/PacientesProvider';
import {
  SesionClinicaProvider,
  type EstadoSesionClinica,
  type ResumenPacienteSesion,
} from '@shared/session';
import { useAppTheme } from '@shared/theme';

/**
 * Puente en la Composition Root: proyecta Cuenta y Plan + Pacientes hacia `@shared/session`
 * para compartir el contador único de Cuota Diaria sin acoplar contextos entre sí.
 */
function PuenteSesionClinica({ children }: { readonly children: ReactNode }) {
  const { medico, cuota, aplicarEscenarioCuota, cambiarPlanSimulado } = useCuentaPlan();
  const { expedientes, pacienteSeleccionadoId, seleccionarPaciente } = usePacientes();

  const pacientesDisponibles = useMemo<readonly ResumenPacienteSesion[]>(
    () =>
      expedientes.map((exp) => ({
        id: exp.paciente.id,
        numeroHc: exp.paciente.numero_hc,
        nombres: exp.paciente.nombres,
        edad: calcularEdad(exp.paciente.fecha_nacimiento),
        idioma: exp.paciente.idioma,
        consentimientoAudio: exp.paciente.consentimiento_audio,
        alergias: exp.alergias.map((item) => item.descripcion),
      })),
    [expedientes],
  );

  const pacienteActivo = useMemo(
    () =>
      pacientesDisponibles.find((item) => item.id === pacienteSeleccionadoId) ??
      pacientesDisponibles[0] ??
      null,
    [pacienteSeleccionadoId, pacientesDisponibles],
  );

  const value = useMemo<EstadoSesionClinica>(
    () => ({
      medico: {
        nombres: medico.nombres,
        centroSalud: medico.centro_salud,
        especialidad: medico.especialidad,
        plan: medico.plan,
        pausaSilencioSeg: medico.pausa_silencio_seg,
      },
      cuota,
      pacienteActivo,
      pacientesDisponibles,
      seleccionarPacienteActivo: seleccionarPaciente,
      aplicarEscenarioCuota,
      cambiarPlanSimulado,
    }),
    [
      aplicarEscenarioCuota,
      cambiarPlanSimulado,
      cuota,
      medico.centro_salud,
      medico.especialidad,
      medico.nombres,
      medico.pausa_silencio_seg,
      medico.plan,
      pacienteActivo,
      pacientesDisponibles,
      seleccionarPaciente,
    ],
  );

  return <SesionClinicaProvider value={value}>{children}</SesionClinicaProvider>;
}

export default function App() {
  const { isDark } = useAppTheme();

  return (
    <SafeAreaProvider>
      <CuentaPlanProvider
        medicoInicial={MEDICO_MOCK}
        emailInicial={SESION_AUTH_MOCK.email}
        cuotaInicial={GET_CUOTA_MOCK}
        escenariosCuota={GET_CUOTA_ESCENARIOS_MOCK}
      >
        <PacientesProvider
          medicoId={MEDICO_MOCK.id}
          pacientesIniciales={PACIENTES_MOCK}
          antecedentesIniciales={ANTECEDENTES_MOCK}
        >
          <PuenteSesionClinica>
            <NavigationContainer theme={buildNavigationTheme(isDark)}>
              <RootNavigator />
            </NavigationContainer>
          </PuenteSesionClinica>
        </PacientesProvider>
      </CuentaPlanProvider>
      <StatusBar style={isDark ? 'light' : 'dark'} />
    </SafeAreaProvider>
  );
}
