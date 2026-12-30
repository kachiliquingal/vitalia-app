import './global.css';

import { NavigationContainer } from '@react-navigation/native';
import { StatusBar } from 'expo-status-bar';
import { SafeAreaProvider } from 'react-native-safe-area-context';

import { buildNavigationTheme } from '@app/navigation/navigationTheme';
import { RootNavigator } from '@app/navigation/RootNavigator';
import { MEDICO_MOCK, SESION_AUTH_MOCK } from '@contexts/cuenta-plan/infrastructure';
import { CuentaPlanProvider } from '@contexts/cuenta-plan/presentation/CuentaPlanProvider';
import { useAppTheme } from '@shared/theme';

export default function App() {
  const { isDark } = useAppTheme();

  return (
    <SafeAreaProvider>
      <CuentaPlanProvider medicoInicial={MEDICO_MOCK} emailInicial={SESION_AUTH_MOCK.email}>
        <NavigationContainer theme={buildNavigationTheme(isDark)}>
          <RootNavigator />
        </NavigationContainer>
      </CuentaPlanProvider>
      <StatusBar style={isDark ? 'light' : 'dark'} />
    </SafeAreaProvider>
  );
}
