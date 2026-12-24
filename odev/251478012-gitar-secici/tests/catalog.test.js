import { describe, it, expect } from 'vitest';
import data from '../catalog.json' with { type: 'json' };

const clips = data.clips;

describe('catalog.json', () => {
  it('fallback klibi katalogda var', () => {
    expect(clips.map((c) => c.clip_id)).toContain(data.fallback_clip_id);
  });

  it('clip_id değerleri benzersiz', () => {
    const ids = clips.map((c) => c.clip_id);
    expect(new Set(ids).size).toBe(ids.length);
  });

  it.each(clips.map((c) => [c.clip_id, c]))('%s: zorunlu alanlar ve 10–60 sn süre', (_id, c) => {
    for (const k of ['clip_id', 'source_url', 'start_s', 'end_s', 'title', 'transcript', 'tags', 'category']) {
      expect(c).toHaveProperty(k);
    }
    expect(c.source_url).toMatch(/^https:\/\/www\.youtube\.com\/watch\?v=[\w-]{11}$/);
    const dur = c.end_s - c.start_s;
    expect(dur).toBeGreaterThanOrEqual(10);
    expect(dur).toBeLessThanOrEqual(60);
    expect(c.transcript.length).toBeGreaterThan(0);
    expect(c.tags.length).toBeGreaterThan(0);
  });
});
