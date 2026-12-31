import { createContext, useContext, type ReactNode } from 'react';

import type { IdiomaTipo, IsoDateString, IsoTimestampString, PacienteId } from '@shared/kernel';

export type PlanResumen = 'esencial' | 'ilimitado' | 'pro';
export type EscenarioCuotaDemo = 'normal' | 'conPremio' | 'bloqueada';

/** Mensaje obligatorio de bloqueo por Cuota Diaria (Acta 03 / PF-35). */
export const MENSAJE_BLOQUEO_CUOTA = 'Alcanzaste tus consultas de hoy; se reinicia a las 00:00';

/** Proyección de solo lectura del Médico activo para cabeceras transversales. */
export interface ResumenMedicoSesion {
  readonly nombres: string;
  readonly centroSalud: string;
  readonly especialidad: string;
  readonly plan: PlanResumen;
  readonly pausaSilencioSeg: 2 | 3 | 5;
}

/**
 * Proyección única de `GET /cuota` compartida entre Pantalla 06, Pantalla 11 y Modal A.
 * Evita duplicar contadores y mantiene desacoplados los Bounded Contexts.
 */
export interface ResumenCuotaSesion {
  readonly fecha: IsoDateString;
  readonly plan: PlanResumen;
  readonly consultas_completadas: number;
  readonly limite_diario: number | null;
  readonly consultas_restantes: number | null;
  readonly premio_otorgado: boolean;
  readonly bloqueada: boolean;
  readonly se_reinicia_en: IsoTimestampString;
}

/** Proyección de solo lectura del Paciente activo para Kinti en reposo (11) y Consulta. */
export interface ResumenPacienteSesion {
  readonly id: PacienteId;
  readonly numeroHc: string;
  readonly nombres: string;
  readonly edad: number;
  readonly idioma: IdiomaTipo;
  readonly consentimientoAudio: boolean;
  readonly alergias: readonly string[];
}

export interface EstadoSesionClinica {
  readonly medico: ResumenMedicoSesion;
  readonly cuota: ResumenCuotaSesion;
  readonly pacienteActivo: ResumenPacienteSesion | null;
  readonly pacientesDisponibles: readonly ResumenPacienteSesion[];
  readonly seleccionarPacienteActivo: (pacienteId: PacienteId) => void;
  readonly aplicarEscenarioCuota: (escenario: EscenarioCuotaDemo) => void;
  readonly cambiarPlanSimulado: (plan: PlanResumen) => void;
}

const SesionClinicaContext = createContext<EstadoSesionClinica | null>(null);

export interface SesionClinicaProviderProps {
  readonly value: EstadoSesionClinica;
  readonly children: ReactNode;
}

/** Proveedor compartido alimentado desde la Composition Root (`App.tsx`). */
export function SesionClinicaProvider({ value, children }: SesionClinicaProviderProps) {
  return <SesionClinicaContext.Provider value={value}>{children}</SesionClinicaContext.Provider>;
}

/** Hook de acceso a la proyección única de Cuota Diaria, Médico y Paciente activo. */
export function useSesionClinica(): EstadoSesionClinica {
  const ctx = useContext(SesionClinicaContext);
  if (!ctx) {
    throw new Error('useSesionClinica debe usarse dentro de SesionClinicaProvider.');
  }
  return ctx;
}

/** Etiqueta compacta del contador único para la cabecera de Agenda (`06`). */
export function formatearContadorCuotaCompacto(cuota: ResumenCuotaSesion): string {
  if (cuota.plan === 'pro') {
    return 'Ilimitado · PRO';
  }
  if (cuota.plan === 'ilimitado') {
    return 'Ilimitado';
  }
  const limite = cuota.limite_diario ?? 10;
  if (cuota.bloqueada) {
    return `${cuota.consultas_completadas}/${limite} · Bloqueo`;
  }
  if (cuota.premio_otorgado) {
    return `${cuota.consultas_completadas}/${limite} · +1`;
  }
  return `${cuota.consultas_completadas}/${limite} · PRO`;
}

/** Etiqueta descriptiva del mismo contador único para Kinti en reposo (`11`). */
export function formatearContadorCuotaDetalle(cuota: ResumenCuotaSesion): string {
  if (cuota.plan === 'pro') {
    return 'Plan PRO · Consultas ilimitadas hoy';
  }
  if (cuota.plan === 'ilimitado') {
    return 'Plan Ilimitado · Español y Kichwa sin límite';
  }
  const limite = cuota.limite_diario ?? 10;
  if (cuota.bloqueada) {
    return `${cuota.consultas_completadas} / ${limite} · Cuota agotada hasta las 00:00`;
  }
  if (cuota.premio_otorgado) {
    return `${cuota.consultas_completadas} / ${limite} consultas (+1 Consulta Extra)`;
  }
  return `${cuota.consultas_completadas} / ${limite} consultas gratis hoy`;
}
