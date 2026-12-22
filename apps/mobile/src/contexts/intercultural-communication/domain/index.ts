/**
 * Contexto delimitado · Comunicación Intercultural Asistida (Core Domain).
 * Modelo táctico según Confluence «2.2 Diseño Táctico y Reglas de Negocio».
 *
 * La traducción es «interpretación clínica asistida»: apoyo contextual, no diagnóstico.
 */
import type { Id } from '@shared/kernel';

export type TranslationSessionId = Id<'TranslationSession'>;

/** Idiomas soportados por el selector de la pestaña Kinti (diseño v4). */
export type SupportedLanguage = 'es' | 'kichwa';

/** Value Object · Par de idiomas activo. */
export interface LanguagePair {
  readonly source: SupportedLanguage;
  readonly target: SupportedLanguage;
}

/** Frase interpretada dentro de una sesión. */
export interface TranslatedPhrase {
  readonly original: string;
  readonly translated: string;
  readonly spokenAt: Date;
}

/** Entity · Sesión de traducción intercultural. */
export interface TranslationSession {
  readonly id: TranslationSessionId;
  readonly languagePair: LanguagePair;
  readonly phrases: readonly TranslatedPhrase[];
}
