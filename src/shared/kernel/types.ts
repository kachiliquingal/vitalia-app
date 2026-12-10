/**
 * Núcleo compartido (Shared Kernel).
 * Tipos mínimos que pueden usar todos los contextos delimitados.
 * Mantener este módulo pequeño: lo que pertenezca a un solo contexto va en ese contexto.
 */

/** Identificador tipado para evitar mezclar ids de distintas entidades. */
export type Id<TBrand extends string> = string & { readonly __brand: TBrand };

/** Error de dominio: una regla de negocio (RN-XX) no se cumple. */
export class DomainError extends Error {
  constructor(
    public readonly ruleCode: string,
    message: string,
  ) {
    super(`${ruleCode}: ${message}`);
    this.name = 'DomainError';
  }
}
