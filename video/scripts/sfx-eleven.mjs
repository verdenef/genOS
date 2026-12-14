// One-time generator for the beat effects using ElevenLabs sound generation.
// Writes source assets to assets/sfx/<name>.wav (committed); `npm run sfx` derives public/sfx from them.
// Needs ELEVENLABS_API_KEY in the environment (never logged). Existing files are kept unless --force.
import {existsSync, mkdirSync, readFileSync, writeFileSync, rmSync} from 'node:fs';
import {decodeWav, encodeWav, SAMPLE_RATE} from './sfx-lib.mjs';
import {execFileSync} from 'node:child_process';
import {dirname, join} from 'node:path';
import {fileURLToPath} from 'node:url';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const outDir = join(root, 'assets', 'sfx');

export const ELEVEN_SFX = {
  whoosh: {text: 'warm muted futuristic UI transition whoosh, smooth low-pass filtered analog synth air sweep, soft rounded low-mid tone, gentle and mellow, no high frequencies, no harshness, clean, no reverb tail', seconds: 0.6},
  pop: {text: 'warm soft futuristic UI confirm sound, mellow rounded low-mid synth tone, muted sci-fi interface pulse, gentle and smooth, no glassy chime, no sharp attack, clean', seconds: 0.5},
  tick: {text: 'tiny precise digital interface tick, sci-fi HUD data click, crisp and very short, clean', seconds: 0.5},
};

/** Trim leading/trailing near-silence, peak-normalize to -1 dBFS, 5 ms fade-in and 20 ms fade-out (no clicks). */
export function clean(samples, threshold = 0.003) {
  let a = 0, b = samples.length - 1;
  while (a < b && Math.abs(samples[a]) < threshold) a++;
  while (b > a && Math.abs(samples[b]) < threshold) b--;
  const out = Float32Array.from(samples.subarray(a, b + 1));
  let peak = 0;
  for (const v of out) peak = Math.max(peak, Math.abs(v));
  const gain = peak > 0 ? 0.891 / peak : 1;
  const fadeIn = Math.round(SAMPLE_RATE * 0.005), fadeOut = Math.round(SAMPLE_RATE * 0.02);
  for (let i = 0; i < out.length; i++) {
    let g = gain;
    if (i < fadeIn) g *= i / fadeIn;
    const left = out.length - 1 - i;
    if (left < fadeOut) g *= (left / fadeOut) ** 2;
    out[i] *= g;
  }
  return out;
}

async function generate(fileBase, {text, seconds}, targetDir = outDir) {
  const res = await fetch('https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_128', {
    method: 'POST',
    headers: {'xi-api-key': process.env.ELEVENLABS_API_KEY, 'Content-Type': 'application/json'},
    body: JSON.stringify({text, duration_seconds: seconds, prompt_influence: 0.6}),
  });
  if (!res.ok) throw new Error(`${fileBase}: ElevenLabs returned ${res.status}`);
  const mp3 = join(targetDir, `${fileBase}.tmp.mp3`);
  writeFileSync(mp3, Buffer.from(await res.arrayBuffer()));
  const raw = join(targetDir, `${fileBase}.tmp.wav`);
  execFileSync('npx', ['remotion', 'ffmpeg', '-v', 'error', '-y', '-i', `"${mp3}"`, '-ac', '1', '-ar', String(SAMPLE_RATE),
    '-c:a', 'pcm_s16le', `"${raw}"`], {cwd: root, stdio: 'inherit', shell: true});
  writeFileSync(join(targetDir, `${fileBase}.wav`), encodeWav(clean(decodeWav(readFileSync(raw)).samples)));
  rmSync(raw);
  rmSync(mp3);
}

if (process.argv[1] && fileURLToPath(import.meta.url) === process.argv[1]) await main();

async function main() {
if (!process.env.ELEVENLABS_API_KEY) {
  console.error('ELEVENLABS_API_KEY is not set');
  process.exit(1);
}
const args = process.argv.slice(2);
const force = args.includes('--force');
const takesFlag = args.indexOf('--takes');
let takes = 0;
if (takesFlag >= 0) {
  takes = Number(args[takesFlag + 1]);
  if (!Number.isInteger(takes) || takes < 1) {
    console.error('--takes requires a positive integer');
    process.exit(1);
  }
}
const targetDir = takes ? join(root, 'out', 'sfx-takes') : outDir;
mkdirSync(targetDir, {recursive: true});
for (const [name, spec] of Object.entries(ELEVEN_SFX)) {
  const bases = takes ? Array.from({length: takes}, (_, i) => `${name}-${i + 1}`) : [name];
  for (const fileBase of bases) {
    const target = join(targetDir, `${fileBase}.wav`);
    if (existsSync(target) && !force) { console.log(`${fileBase}: kept`); continue; }
    await generate(fileBase, spec, targetDir);
    console.log(`${fileBase}: generated`);
  }
}
}
