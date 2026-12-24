// Değerlendirme (eval) için ikinci karar modeli sağlayıcısı: yerel `claude` CLI (Claude Code).
// Yalnızca Node'da, diferansiyel eval için kullanılır; ürün yolunda (tarayıcı) yoktur.
// Aynı Choice/Score şemasını ve aynı istemi (buildMessages) kullanır; tek fark modeldir.
// Anahtar gerektirmez: CLI'ın kendi oturumunu kullanır. MCP sunucuları ve araçlar kapatılır.

import { spawn } from 'node:child_process';
import { writeFileSync, mkdtempSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { buildMessages, parseChoice } from './openrouter.mjs';

const EMPTY_MCP = (() => {
  const dir = mkdtempSync(join(tmpdir(), 'mutfak-'));
  const p = join(dir, 'empty-mcp.json');
  writeFileSync(p, '{"mcpServers":{}}');
  return p;
})();

/** @param {{ model?: string, bin?: string }} cfg  model: 'haiku' | 'sonnet' | tam model kimliği */
export function createClaudeCliModel(cfg = {}) {
  const model = cfg.model ?? 'haiku';
  const bin = cfg.bin ?? 'claude';
  const fn = ({ query, options, catalog, signal }) => new Promise((resolve, reject) => {
    const [system, user] = buildMessages({ query, options, catalog });
    const args = ['-p', '--model', model, '--output-format', 'json',
      '--system-prompt', system.content,
      '--strict-mcp-config', '--mcp-config', EMPTY_MCP, '--setting-sources', '',
      '--disallowedTools', 'Bash,Edit,Write,Read,Glob,Grep,WebFetch,WebSearch,Agent,Skill,NotebookEdit'];
    // shell kullanılmaz: Windows'ta shell argümanları kaçışsız birleştirir ve sistem istemi bozulur.
    const child = spawn(bin, args, { shell: false, windowsHide: true });
    let out = '';
    let err = '';
    child.stdout.on('data', (d) => { out += d; });
    child.stderr.on('data', (d) => { err += d; });
    signal?.addEventListener('abort', () => child.kill());
    child.on('error', reject);
    child.on('close', (code) => {
      if (code !== 0) return reject(new Error(`claude CLI çıkış ${code}: ${err.slice(0, 120)}`));
      try {
        const env = JSON.parse(out);
        resolve(parseChoice(env.result));
      } catch (e) { reject(e); }
    });
    child.stdin.end(user.content);
  });
  fn.modelName = `claude-cli:${model}`;
  return fn;
}
