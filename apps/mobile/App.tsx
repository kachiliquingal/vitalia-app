import './global.css';

import { NavigationContainer } from '@react-navigation/native';
import { StatusBar } from 'expo-status-bar';
import { SafeAreaProvider } from 'react-native-safe-area-context';

import { buildNavigationTheme } from '@app/navigation/navigationTheme';
import { RootNavigator } from '@app/navigation/RootNavigator';
import { useAppTheme } from '@shared/theme';

export default function App() {
  const { isDark } = useAppTheme();

  return (
    <SafeAreaProvider>
      <NavigationContainer theme={buildNavigationTheme(isDark)}>
        <RootNavigator />
      </NavigationContainer>
      <StatusBar style={isDark ? 'light' : 'dark'} />
    </SafeAreaProvider>
  );
}
