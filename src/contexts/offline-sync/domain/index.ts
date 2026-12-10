/**
 * Contexto delimitado · Sincronización Offline-First (Supporting).
 * RN-04: ningún flujo crítico puede depender de una respuesta HTTP para ejecutarse.
 */
import type { Id } from '@shared/kernel';

export type SyncOperationId = Id<'SyncOperation'>;

export type SyncStatus = 'pending' | 'synced' | 'failed';

/** Operación local pendiente de enviar al repositorio remoto. */
export interface SyncOperation {
  readonly id: SyncOperationId;
  /** Contexto que originó el cambio (p. ej. 'clinical-care'). */
  readonly sourceContext: string;
  readonly payload: unknown;
  readonly createdAt: Date;
  readonly status: SyncStatus;
}

/** Puerto de repositorio · Cola de sincronización. */
export interface IOfflineSyncRepository {
  enqueue(operation: SyncOperation): Promise<void>;
  pending(): Promise<readonly SyncOperation[]>;
  markAsSynced(id: SyncOperationId): Promise<void>;
}
