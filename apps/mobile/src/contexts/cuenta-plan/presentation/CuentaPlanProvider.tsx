import { createContext, useCallback, useContext, useMemo, useState, type ReactNode } from 'react';

import type { DatosRegistroMedicoFormulario } from '@contexts/cuenta-plan/application/validarCuentaMedico';
import {
  PAUSA_SILENCIO_POR_DEFECTO,
  type Medico,
  type PausaSilencioSeg,
} from '@contexts/cuenta-plan/domain';

export interface EstadoCuentaPlan {
  readonly medico: Medico;
  readonly email: string;
  readonly sesionActiva: boolean;
  readonly huellaVocalRegistrada: boolean;
  readonly frasesCompletadas: 0 | 1 | 2 | 3;
  readonly iniciarSesion: (email: string) => void;
  readonly guardarPerfilProfesional: (datos: DatosRegistroMedicoFormulario) => void;
  readonly registrarFraseVoz: (frases: 0 | 1 | 2 | 3) => void;
  readonly omitirHuellaVocal: () => void;
  readonly cambiarPausaSilencio: (segundos: PausaSilencioSeg) => void;
  readonly completarOnboarding: () => void;
  readonly cerrarSesion: () => void;
}

const CuentaPlanContext = createContext<EstadoCuentaPlan | null>(null);

export interface CuentaPlanProviderProps {
  readonly medicoInicial: Medico;
  readonly emailInicial: string;
  readonly children: ReactNode;
}

/**
 * Proveedor de estado local de Cuenta y Plan (Sprint 1 sin backend).
 * Recibe los datos iniciales por inyección desde `App.tsx` respetando `eslint-plugin-boundaries`.
 */
export function CuentaPlanProvider({
  medicoInicial,
  emailInicial,
  children,
}: CuentaPlanProviderProps) {
  const [medico, setMedico] = useState<Medico>(() => ({
    ...medicoInicial,
    pausa_silencio_seg: medicoInicial.pausa_silencio_seg ?? PAUSA_SILENCIO_POR_DEFECTO,
  }));
  const [email, setEmail] = useState(emailInicial);
  const [sesionActiva, setSesionActiva] = useState(false);
  const [huellaVocalRegistrada, setHuellaVocalRegistrada] = useState(false);
  const [frasesCompletadas, setFrasesCompletadas] = useState<0 | 1 | 2 | 3>(0);

  const iniciarSesion = useCallback((correo: string) => {
    setEmail(correo.trim());
    setSesionActiva(true);
  }, []);

  const guardarPerfilProfesional = useCallback((datos: DatosRegistroMedicoFormulario) => {
    setMedico((prev) => ({
      ...prev,
      nombres: datos.nombres.trim(),
      cedula: datos.cedula.trim(),
      registro_msp: datos.registro_msp.trim(),
      especialidad: datos.especialidad.trim(),
      centro_salud: datos.centro_salud.trim(),
    }));
    setEmail(datos.email.trim());
    setSesionActiva(true);
  }, []);

  const registrarFraseVoz = useCallback((frases: 0 | 1 | 2 | 3) => {
    setFrasesCompletadas(frases);
    setHuellaVocalRegistrada(frases === 3);
  }, []);

  const omitirHuellaVocal = useCallback(() => {
    setHuellaVocalRegistrada(false);
  }, []);

  const cambiarPausaSilencio = useCallback((segundos: PausaSilencioSeg) => {
    setMedico((prev) => ({
      ...prev,
      pausa_silencio_seg: segundos,
    }));
  }, []);

  const completarOnboarding = useCallback(() => {
    setMedico((prev) => ({
      ...prev,
      onboarding_completo: true,
    }));
    setSesionActiva(true);
  }, []);

  const cerrarSesion = useCallback(() => {
    setSesionActiva(false);
  }, []);

  const value = useMemo<EstadoCuentaPlan>(
    () => ({
      medico,
      email,
      sesionActiva,
      huellaVocalRegistrada,
      frasesCompletadas,
      iniciarSesion,
      guardarPerfilProfesional,
      registrarFraseVoz,
      omitirHuellaVocal,
      cambiarPausaSilencio,
      completarOnboarding,
      cerrarSesion,
    }),
    [
      cambiarPausaSilencio,
      cerrarSesion,
      completarOnboarding,
      email,
      frasesCompletadas,
      guardarPerfilProfesional,
      huellaVocalRegistrada,
      iniciarSesion,
      medico,
      omitirHuellaVocal,
      registrarFraseVoz,
      sesionActiva,
    ],
  );

  return <CuentaPlanContext.Provider value={value}>{children}</CuentaPlanContext.Provider>;
}

/** Hook de acceso al estado local de Cuenta y Plan del Médico. */
export function useCuentaPlan(): EstadoCuentaPlan {
  const ctx = useContext(CuentaPlanContext);
  if (!ctx) {
    throw new Error('useCuentaPlan debe usarse dentro de CuentaPlanProvider.');
  }
  return ctx;
}
