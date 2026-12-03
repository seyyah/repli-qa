import { mkdir, writeFile } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';
import { dirname, resolve } from 'node:path';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const output = resolve(root, 'assets/soru-bekleme-dongusu.wav');
const sampleRate = 22050;
const seconds = 6;
const samples = sampleRate * seconds;
const pcm = Buffer.alloc(samples * 2);
const melody = [523.25,659.25,783.99,659.25,587.33,698.46,783.99,698.46];

for (let i = 0; i < samples; i++) {
  const time = i / sampleRate;
  const noteTime = time % 1.5;
  const note = melody[Math.floor(time / 1.5) % melody.length];
  const envelope = Math.min(1, noteTime / 0.08) * Math.min(1, (1.5 - noteTime) / 0.22);
  const fundamental = Math.sin(2 * Math.PI * note * time);
  const overtone = 0.2 * Math.sin(2 * Math.PI * note * 2 * time);
  const value = Math.max(-1,Math.min(1,(fundamental + overtone) * envelope * 0.16));
  pcm.writeInt16LE(Math.round(value * 32767),i * 2);
}

const header = Buffer.alloc(44);
header.write('RIFF',0);header.writeUInt32LE(36 + pcm.length,4);header.write('WAVE',8);
header.write('fmt ',12);header.writeUInt32LE(16,16);header.writeUInt16LE(1,20);
header.writeUInt16LE(1,22);header.writeUInt32LE(sampleRate,24);header.writeUInt32LE(sampleRate * 2,28);
header.writeUInt16LE(2,32);header.writeUInt16LE(16,34);header.write('data',36);header.writeUInt32LE(pcm.length,40);
await mkdir(dirname(output),{recursive:true});
await writeFile(output,Buffer.concat([header,pcm]));
console.log(`Created ${output} (${seconds}s original loop)`);
