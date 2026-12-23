import { createBottomTabNavigator } from '@react-navigation/bottom-tabs';
import { Calendar, Mic, Settings } from 'lucide-react-native';

import { KintiReposoScreen } from '@contexts/asistencia-kinti/presentation/KintiReposoScreen';
import { ConfiguracionScreen } from '@contexts/cuenta-plan/presentation/ConfiguracionScreen';
import { AgendaDiaScreen } from '@contexts/pacientes-agenda/presentation/AgendaDiaScreen';
import type { MainTabParamList } from '@shared/navigation';
import { useAppTheme } from '@shared/theme';

const Tab = createBottomTabNavigator<MainTabParamList>();

/**
 * Barra inferior principal (Prototipo V3): Agenda · Kinti · Ajustes.
 */
export function MainTabs() {
  const { colors } = useAppTheme();

  return (
    <Tab.Navigator
      initialRouteName="Agenda"
      screenOptions={{
        headerStyle: { backgroundColor: colors.background },
        headerTintColor: colors.text,
        headerShadowVisible: false,
        tabBarActiveTintColor: colors.selection,
        tabBarInactiveTintColor: colors.tabInactive,
        tabBarStyle: { backgroundColor: colors.surface, borderTopColor: colors.border },
      }}
    >
      <Tab.Screen
        name="Agenda"
        component={AgendaDiaScreen}
        options={{
          title: 'Agenda',
          headerTitle: 'VITALIA+ · Agenda',
          tabBarIcon: ({ color, size }) => <Calendar color={color} size={size} />,
        }}
      />
      <Tab.Screen
        name="Kinti"
        component={KintiReposoScreen}
        options={{
          title: 'Kinti',
          headerTitle: 'VITALIA+ · Kinti',
          tabBarIcon: ({ color, size }) => <Mic color={color} size={size} />,
        }}
      />
      <Tab.Screen
        name="Ajustes"
        component={ConfiguracionScreen}
        options={{
          title: 'Ajustes',
          headerTitle: 'Configuración',
          tabBarIcon: ({ color, size }) => <Settings color={color} size={size} />,
        }}
      />
    </Tab.Navigator>
  );
}
