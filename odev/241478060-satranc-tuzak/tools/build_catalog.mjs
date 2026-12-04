#!/usr/bin/env node
// tools/traps.json içindeki her tuzağı chess.js ile hamle hamle oynatır, geçersiz hamlede
// build'i kırar ve her hamle için FEN üreterek src/catalog.js dosyasını yazar.
import { readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { Chess } from "chess.js";

const root = join(dirname(fileURLToPath(import.meta.url)), "..");
const src = JSON.parse(readFileSync(join(root, "tools", "traps.json"), "utf8"));

const START_FEN = new Chess().fen();
const clips = src.traps.map((trap) => {
  if (trap.moves.length !== trap.captions.length) {
    throw new Error(`${trap.id}: ${trap.moves.length} hamle ama ${trap.captions.length} alt yazı var.`);
  }
  // Mat kalıpları kendi pozisyonundan (fen) başlar; diğerleri normal başlangıçtan.
  const game = new Chess(trap.fen || START_FEN);
  const moves = trap.moves.map((san, i) => {
    const [, turn, , , , fullmove] = game.fen().split(" ");
    const label = fullmove + (turn === "w" ? ". " : "… ");
    let mv;
    try {
      mv = game.move(san);
    } catch {
      throw new Error(`${trap.id}: ${i + 1}. yarım hamle '${san}' geçersiz (FEN: ${game.fen()}).`);
    }
    return { san: mv.san, label, from: mv.from, to: mv.to, fen: game.fen(), caption: trap.captions[i] };
  });
  const last = moves.at(-1);
  if (last && last.san.endsWith("#") && !game.isCheckmate()) {
    throw new Error(`${trap.id}: son hamle mat olarak işaretli ama pozisyon mat değil.`);
  }
  const { captions, fen, ...rest } = trap;
  return { ...rest, start_fen: fen || START_FEN, moves };
});

const ids = new Set();
for (const c of clips) {
  if (ids.has(c.id)) throw new Error(`Tekrarlanan clip_id: ${c.id}`);
  ids.add(c.id);
}

const payload = { category_keywords: src.category_keywords, clips };
const out =
  "// OTOMATİK ÜRETİLDİ: elle düzenleme. Kaynak: tools/traps.json · Üretici: npm run build\n" +
  "(function (g) {\n" +
  `  var DATA = ${JSON.stringify(payload, null, 2).replace(/\n/g, "\n  ")};\n` +
  "  g.SATRANC_CATALOG = DATA;\n" +
  "  if (typeof module !== \"undefined\" && module.exports) module.exports = DATA;\n" +
  "})(typeof globalThis !== \"undefined\" ? globalThis : this);\n";

writeFileSync(join(root, "src", "catalog.js"), out, "utf8");
console.log(`✓ ${clips.length} klip doğrulandı ve src/catalog.js yazıldı.`);
