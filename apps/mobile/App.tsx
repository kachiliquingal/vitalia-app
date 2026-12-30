import './global.css';

import { NavigationContainer } from '@react-navigation/native';
import { StatusBar } from 'expo-status-bar';
import { SafeAreaProvider } from 'react-native-safe-area-context';

import { buildNavigationTheme } from '@app/navigation/navigationTheme';
import { RootNavigator } from '@app/navigation/RootNavigator';
import { MEDICO_MOCK, SESION_AUTH_MOCK } from '@contexts/cuenta-plan/infrastructure';
import { CuentaPlanProvider } from '@contexts/cuenta-plan/presentation/CuentaPlanProvider';
import { ANTECEDENTES_MOCK, PACIENTES_MOCK } from '@contexts/pacientes-agenda/infrastructure';
import { PacientesProvider } from '@contexts/pacientes-agenda/presentation/PacientesProvider';
import { useAppTheme } from '@shared/theme';

export default function App() {
  const { isDark } = useAppTheme();

  return (
    <SafeAreaProvider>
      <CuentaPlanProvider medicoInicial={MEDICO_MOCK} emailInicial={SESION_AUTH_MOCK.email}>
        <PacientesProvider
          medicoId={MEDICO_MOCK.id}
          pacientesIniciales={PACIENTES_MOCK}
          antecedentesIniciales={ANTECEDENTES_MOCK}
        >
          <NavigationContainer theme={buildNavigationTheme(isDark)}>
            <RootNavigator />
          </NavigationContainer>
        </PacientesProvider>
      </CuentaPlanProvider>
      <StatusBar style={isDark ? 'light' : 'dark'} />
    </SafeAreaProvider>
  );
}
