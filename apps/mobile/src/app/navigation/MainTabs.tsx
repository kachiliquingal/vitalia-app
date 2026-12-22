import { createBottomTabNavigator } from '@react-navigation/bottom-tabs';
import { useNavigation } from '@react-navigation/native';
import { Bird, ClipboardList, Settings, Snowflake } from 'lucide-react-native';
import { Pressable } from 'react-native';

import { KintiScreen } from '@contexts/clinical-care/presentation/KintiScreen';
import { SummaryScreen } from '@contexts/clinical-care/presentation/SummaryScreen';
import { ColdChainScreen } from '@contexts/cold-chain/presentation/ColdChainScreen';
import { useAppTheme } from '@shared/theme';

import type { MainTabParamList } from './types';

const Tab = createBottomTabNavigator<MainTabParamList>();

function SettingsButton() {
  const navigation = useNavigation();
  const { colors } = useAppTheme();

  return (
    <Pressable
      accessibilityRole="button"
      accessibilityLabel="Abrir configuración"
      hitSlop={12}
      onPress={() => navigation.navigate('Settings')}
      style={{ marginRight: 16 }}
    >
      <Settings color={colors.primary} size={24} />
    </Pressable>
  );
}

/**
 * Barra inferior de 3 pestañas (diseño v4).
 * Regla de un solo color: inactivos en tono neutro; activo en Azul selección.
 */
export function MainTabs() {
  const { colors } = useAppTheme();

  return (
    <Tab.Navigator
      screenOptions={{
        headerRight: () => <SettingsButton />,
        headerStyle: { backgroundColor: colors.background },
        headerTintColor: colors.primary,
        headerShadowVisible: false,
        tabBarActiveTintColor: colors.selection,
        tabBarInactiveTintColor: colors.tabInactive,
        tabBarStyle: { backgroundColor: colors.surface, borderTopColor: colors.border },
      }}
    >
      <Tab.Screen
        name="Kinti"
        component={KintiScreen}
        options={{
          title: 'Kinti',
          tabBarIcon: ({ color, size }) => <Bird color={color} size={size} />,
        }}
      />
      <Tab.Screen
        name="Summary"
        component={SummaryScreen}
        options={{
          title: 'Resumen',
          tabBarIcon: ({ color, size }) => <ClipboardList color={color} size={size} />,
        }}
      />
      <Tab.Screen
        name="ColdChain"
        component={ColdChainScreen}
        options={{
          title: 'Frío',
          headerTitle: 'Cadena de frío',
          tabBarIcon: ({ color, size }) => <Snowflake color={color} size={size} />,
        }}
      />
    </Tab.Navigator>
  );
}
