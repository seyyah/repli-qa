// Akor yazımı normalleştirme ve majör/minör karışmama (SPEC.md §3, §5 "akor karışıklığı = %0").
// TDD: önce it.fails ile commit'lendi, kod commit'inde it yapıldı. Bugün de geçenler düz it (regresyon koruması).
import { describe, it, expect, vi } from 'vitest';
import { parseChords } from '../src/engine/chords.js';
import { decide } from '../src/engine/decide.js';
import catalog from '../catalog.json' with { type: 'json' };

const FALLBACK = catalog.fallback_clip_id;

describe('parseChords(): farklı yazımlar aynı akor', () => {
  it.each([
    ['la minör nasıl basılır', ['Am']],
    ['La Minor', ['Am']],
    ['Am akoru', ['Am']],
    ['am akoru', ['Am']],
    ['AM nasıl basılır', ['Am']],
    ['a minör', ['Am']],
    ['A-minör', ['Am']],
    ['do majör', ['C']],
    ['C major', ['C']],
    ['C akoru', ['C']],
    ['c akoru nasil', ['C']],
    ['do nasıl basılır', ['C']],
    ['sol majör', ['G']],
    ['G nasıl basılır', ['G']],
    ['la majör', ['A']],
    ['A akoru', ['A']],
    ['mi minör', ['Em']],
    ['Em', ['Em']],
    ['F#m', ['F#m']],
    ['fa diyez minör', ['F#m']],
    ['si bemol majör', ['Bb']],
    ['Am ile C arasında geçiş', ['Am', 'C']],
  ])('%j -> %j', (q, beklenen) => {
    expect(parseChords(q)).toEqual(beklenen);
  });

  it.each([
    ['ama nasıl çalarım'],
    ['çalmak istiyorum'],
    ['sol elimin parmakları acıyor'],
    ['bu doğru mu mi'],
    ['e peki ne yapayım'],
    ['pena nasıl tutulur'],
  ])('%j içinde akor yok', (q) => {
    expect(parseChords(q)).toEqual([]);
  });
});

describe('decide(): akor yazımları ve karışmama', () => {
  const llmSpy = (clip_id) => vi.fn(async () => ({ clip_id, confidence: 0.9, reason: 'llm' }));

  it.each([
    ['Am', 'AKOR_AM_01'],
    ['AM nasıl basılır', 'AKOR_AM_01'],
    ['C nasıl basılır', 'AKOR_C_01'],
    ['do nasıl basılır', 'AKOR_C_01'],
    ['G', 'AKOR_G_01'],
    ['la majör', 'AKOR_A_01'], // la majör sorusuna la minör (AKOR_AM_01) gelmemeli
    ['A akoru nasıl basılır', 'AKOR_A_01'],
  ])('%j -> %s (keyword, LLM yok)', async (q, beklenen) => {
    const llm = llmSpy('PENA_TUTUS_01');
    const r = await decide(q, { catalog, llm });
    expect(llm).not.toHaveBeenCalled();
    expect(r.clip_id).toBe(beklenen);
    expect(r.layer).toBe('keyword');
  });

  it.each([
    // Katalogda A klibi gelince eski 'A akoru'/'la majör' örnekleri E/mi majör ile değiştirildi (kullanıcı onayıyla).
    ['E akoru nasıl basılır', 'AKOR_EM_01'], // mi majör sorusuna mi minör klibi gelmemeli
    ['mi majör', 'AKOR_EM_01'],
    ['Bm nasıl basılır', 'AKOR_AM_01'], // katalogda olmayan akor
    ['Cm akoru', 'AKOR_C_01'], // do minör sorusuna do majör gelmemeli
  ])('%j: LLM yanlış akor klibi (%s) seçerse fallback', async (q, yanlis) => {
    const r = await decide(q, { catalog, llm: llmSpy(yanlis) });
    expect(r.clip_id).toBe(FALLBACK);
    expect(r.layer).toBe('fallback');
  });
});
