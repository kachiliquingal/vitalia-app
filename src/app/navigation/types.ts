import type { NavigatorScreenParams } from '@react-navigation/native';

/** Pestañas principales (diseño v4: Kinti · Resumen · Frío). */
export type MainTabParamList = {
  Kinti: undefined;
  Summary: undefined;
  ColdChain: undefined;
};

/** Pila raíz: Splash → Login → App principal (pestañas) + Configuración. */
export type RootStackParamList = {
  Splash: undefined;
  Login: undefined;
  Main: NavigatorScreenParams<MainTabParamList>;
  Settings: undefined;
};

declare global {
  namespace ReactNavigation {
    // eslint-disable-next-line @typescript-eslint/no-empty-object-type
    interface RootParamList extends RootStackParamList {}
  }
}
