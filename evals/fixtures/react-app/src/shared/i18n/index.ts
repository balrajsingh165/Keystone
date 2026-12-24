import en from "./en.json";

/** Translation lookup. All user-facing text comes from the translation files. */
export type TranslationKey = keyof typeof en;

const catalogues: Record<string, Record<TranslationKey, string>> = { en };

export function t(key: TranslationKey, language: string = "en"): string {
  return (catalogues[language] ?? en)[key] ?? key;
}
