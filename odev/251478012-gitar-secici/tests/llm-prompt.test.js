// Aşama 2'ye giden veri: YALNIZCA soru + [clip_id, title, tags]. Çıktı enum ile sınırlı.
// TDD: önce it.fails ile commit'lendi, kod commit'inde it yapıldı.
import { describe, it, expect } from 'vitest';
import { buildPrompt, buildSchema } from '../src/engine/llm-prompt.js';
import catalog from '../catalog.json' with { type: 'json' };

const IDS = catalog.clips.map((c) => c.clip_id);

describe('LLM istemi ve şeması', () => {
  it('istem soruyu ve her klibin yalnızca clip_id, title, tags alanlarını içerir', () => {
    const p = buildPrompt('la minör nasıl basılır', catalog);
    expect(p).toContain('la minör nasıl basılır');
    for (const c of catalog.clips) {
      expect(p).toContain(c.clip_id);
      expect(p).toContain(c.title);
      for (const t of c.tags) expect(p).toContain(t);
      // transcript, source_url, kanal adı gibi alanlar LLM'e gitmez
      expect(p).not.toContain(c.source_url);
      expect(p).not.toContain(c.transcript.slice(0, 40));
      expect(p).not.toContain(c.source_title);
    }
  });

  it('şemadaki clip_id enum\'u katalogdaki ID\'lerle (fallback dahil) birebir aynı', () => {
    const s = buildSchema(catalog);
    expect(s.type).toBe('object');
    expect(s.properties.clip_id.type).toBe('string');
    expect([...s.properties.clip_id.enum].sort()).toEqual([...IDS].sort());
    expect(s.properties.clip_id.enum).toContain(catalog.fallback_clip_id);
    expect(s.required).toEqual(expect.arrayContaining(['clip_id', 'confidence', 'reason']));
    // şemada içerik alanı yok: yalnızca seçim, güven ve kısa gerekçe
    expect(Object.keys(s.properties).sort()).toEqual(['clip_id', 'confidence', 'reason']);
  });
});
