import { readFileSync } from 'node:fs';

export const catalog = JSON.parse(readFileSync(new URL('../catalog.json', import.meta.url), 'utf8'));
export const CLIP_IDS = new Set(catalog.clips.map(c => c.clip_id));
export const FALLBACK = catalog.fallback_clip_id;

// LLM yerine geçen sahte seçici: çağrıları sayar, verilen cevabı döndürür.
export function fakeLlm(answer) {
  const fn = async (query, clips) => {
    fn.calls.push({ query, clips });
    if (answer instanceof Error) throw answer;
    return typeof answer === 'function' ? answer(query, clips) : answer;
  };
  fn.calls = [];
  return fn;
}
