/**
 * Contexto delimitado · Monitoreo de Cadena de Frío (Core Domain).
 * Modelo táctico según Confluence «2.2 Diseño Táctico y Reglas de Negocio».
 *
 * Este archivo define SOLO tipos, interfaces y los umbrales documentados.
 * La evaluación de reglas (RN-02, RN-05, RN-06) se implementa en las tareas de desarrollo.
 */
import type { Id } from '@shared/kernel';

export type SensorId = Id<'ThermalSensor'>;

/** Compartimento o insumo monitoreado. */
export type Compartment = 'vaccines' | 'insulin' | 'medicines' | 'samples';

/** Umbrales documentados en las reglas de negocio (°C y %). */
export const COLD_CHAIN_THRESHOLDS = {
  /** RN-02 · Rango seguro: fuera de él hay alerta crítica. */
  minSafe: 2.0,
  maxSafe: 8.0,
  /** RN-05 · Desde este valor se activa el estado preventivo. */
  preventiveFrom: 7.0,
  /** RN-06 · Batería del sensor por debajo de este porcentaje. */
  lowBatteryPercent: 20,
} as const;

/** Value Object · Lectura térmica inmutable. */
export interface TemperatureReading {
  readonly sensorId: SensorId;
  readonly celsius: number;
  readonly compartment: Compartment;
  readonly capturedAt: Date;
}

/** Estado térmico resultante de evaluar una lectura. */
export type ThermalStatus = 'stable' | 'preventive' | 'critical';

/** Entity · Sensor ESP32 que reporta telemetría. */
export interface ThermalSensor {
  readonly id: SensorId;
  readonly compartment: Compartment;
  readonly batteryPercent: number;
  readonly lastReading?: TemperatureReading;
}

/** Servicio de dominio · Evaluación de umbrales térmicos. */
export interface ColdChainRuleService {
  evaluate(reading: TemperatureReading): ThermalStatus;
}

/** Puerto de repositorio · Lecturas y eventos térmicos. */
export interface IThermalTelemetryRepository {
  saveReading(reading: TemperatureReading): Promise<void>;
  latestBySensor(sensorId: SensorId): Promise<TemperatureReading | null>;
}
