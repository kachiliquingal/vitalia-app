/**
 * Contexto delimitado · Atención Clínica Rural (Core Domain).
 * Modelo táctico según Confluence «2.2 Diseño Táctico y Reglas de Negocio».
 *
 * Este archivo define SOLO tipos e interfaces (contratos del dominio).
 * La lógica de negocio (RN-01, RN-03) se implementa en las tareas de desarrollo.
 */
import type { Id } from '@shared/kernel';

export type PatientId = Id<'Patient'>;
export type ConsultationId = Id<'Consultation'>;

/** Entity · Paciente comunitario atendido en brigada rural. */
export interface Patient {
  readonly id: PatientId;
  readonly fullName: string;
  readonly community?: string;
}

/** Value Object · Síntoma detectado en la consulta (sin identidad propia). */
export interface SymptomTag {
  readonly label: string;
  readonly durationDays?: number;
}

/** Value Object · Hipótesis diagnóstica sugerida por la IA (apoyo, no diagnóstico). */
export interface DiagnosticHypothesis {
  readonly condition: string;
  /** Probabilidad entre 0 y 1. */
  readonly probability: number;
}

/** Value Object · Estado de verificación de alergias (RN-03). */
export interface AllergyVerification {
  readonly confirmed: boolean;
  readonly allergies: readonly string[];
}

/** Value Object · Validación explícita del médico (RN-01). */
export interface MedicalValidation {
  readonly validatedBy: string;
  readonly validatedAt: Date;
  readonly isConfirmed: boolean;
}

/** Aggregate Root · Consulta clínica como unidad transaccional del dominio. */
export interface Consultation {
  readonly id: ConsultationId;
  readonly patientId: PatientId;
  readonly createdAt: Date;
  readonly reason: string;
  readonly symptoms: readonly SymptomTag[];
  readonly diagnoses: readonly DiagnosticHypothesis[];
  readonly allergyVerification?: AllergyVerification;
  readonly validation?: MedicalValidation;
}

/** Puerto de repositorio · Persistir y recuperar consultas validadas. */
export interface IConsultationRepository {
  save(consultation: Consultation): Promise<void>;
  findById(id: ConsultationId): Promise<Consultation | null>;
  findByPatient(patientId: PatientId): Promise<readonly Consultation[]>;
}

/** Servicio de dominio · Interpretación clínica estructurada a partir de la transcripción. */
export interface ClinicalEvaluationService {
  structure(transcript: string): Promise<Pick<Consultation, 'reason' | 'symptoms' | 'diagnoses'>>;
}
