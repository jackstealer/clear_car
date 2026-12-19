import { hi } from './hi.ts';

export type Lang = 'en' | 'hi';
type Values = Record<string, string | number>;

/** English text is the key, so a missing translation shows English instead of breaking. */
export function translate(lang: Lang, text: string, values: Values = {}) {
  const line = lang === 'hi' ? hi[text] ?? text : text;
  return line.replace(/\{(\w+)\}/g, (match, name) => String(values[name] ?? match));
}
