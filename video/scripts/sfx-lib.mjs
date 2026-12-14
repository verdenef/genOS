// Pure, deterministic sound synthesis for the showcase video (no I/O).
// Everything is plain math on Float32Array; noise comes from a seeded PRNG,
// so every run produces identical samples (and identical WAV bytes).

export const SAMPLE_RATE = 44100;

/** Four pitches a small musical step apart (B4, C#5, D#5, E5). */
export const BLIP_PITCHES = [494, 554, 622, 659];

export const BLIP_STYLES = Object.freeze(['soft', 'chip', 'warm', 'pluck', 'chirp']);

/** Playback-rate ratios for the four variants of the human's own blip (>1 = higher and shorter). */
export const GAME_BLIP_RATIOS = Object.freeze([0.94, 1.0, 1.06, 1.12]);

/** Every style sfxFiles accepts: the synthesized ones plus 'game' (the human's recorded blip). */
export const ALL_STYLES = Object.freeze([...BLIP_STYLES, 'game']);
const RESAMPLE_FADE = 0.003;

const TAU = Math.PI * 2;
const ATTACK = 0.003;
const END_FADE = 0.02;

/** RIFF/WAVE, PCM 16-bit mono, little-endian; samples clamped to [-1, 1]. */
export function encodeWav(samples, sampleRate = SAMPLE_RATE) {
  const dataBytes = samples.length * 2;
  const wav = Buffer.alloc(44 + dataBytes);
  wav.write('RIFF', 0, 'ascii');
  wav.writeUInt32LE(36 + dataBytes, 4);
  wav.write('WAVE', 8, 'ascii');
  wav.write('fmt ', 12, 'ascii');
  wav.writeUInt32LE(16, 16);
  wav.writeUInt16LE(1, 20);
  wav.writeUInt16LE(1, 22);
  wav.writeUInt32LE(sampleRate, 24);
  wav.writeUInt32LE(sampleRate * 2, 28);
  wav.writeUInt16LE(2, 32);
  wav.writeUInt16LE(16, 34);
  wav.write('data', 36, 'ascii');
  wav.writeUInt32LE(dataBytes, 40);
  for (let i = 0; i < samples.length; i++) {
    const x = Math.max(-1, Math.min(1, samples[i]));
    wav.writeInt16LE(Math.sign(x) * Math.round(Math.abs(x) * 32767), 44 + i * 2);
  }
  return wav;
}

/** mulberry32: small seeded PRNG returning floats in [-1, 1). */
function noiseSource(seed) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return (((t ^ (t >>> 14)) >>> 0) / 4294967296) * 2 - 1;
  };
}

const lengthOf = (seconds) => Math.round(seconds * SAMPLE_RATE);

/** Smooth raised-cosine attack, exponential decay, raised-cosine fade to exactly 0 at the end. */
function applyEnvelope(samples, {attack = ATTACK, decay, endFade = END_FADE}) {
  const n = samples.length;
  const attackN = Math.max(1, lengthOf(attack));
  const fadeN = Math.min(n, lengthOf(endFade));
  for (let i = 0; i < n; i++) {
    const t = i / SAMPLE_RATE;
    let g = i < attackN ? 0.5 - 0.5 * Math.cos((Math.PI * i) / attackN) : Math.exp(-(t - attack) / decay);
    const fromEnd = n - 1 - i;
    if (fromEnd < fadeN) g *= (0.5 - 0.5 * Math.cos((Math.PI * fromEnd) / fadeN)) ** 2;
    samples[i] *= g;
  }
  return samples;
}

function normalize(samples, target) {
  let p = 0;
  for (const x of samples) p = Math.max(p, Math.abs(x));
  if (p > 0) for (let i = 0; i < samples.length; i++) samples[i] *= target / p;
  return samples;
}

/** One-pole low-pass, in place, with a fixed cutoff. */
function lowPass(samples, cutoffHz) {
  const k = 1 - Math.exp((-TAU * cutoffHz) / SAMPLE_RATE);
  let y = 0;
  for (let i = 0; i < samples.length; i++) samples[i] = y += k * (samples[i] - y);
  return samples;
}

/** Additive (band-limited) oscillator: harmonics [k, amplitude, phase] at a fixed pitch. */
function additive(n, pitchHz, harmonics) {
  const out = new Float32Array(n);
  for (const [k, amp, phase = 0] of harmonics) {
    if (k * pitchHz > 12000) continue;
    const w = (TAU * k * pitchHz) / SAMPLE_RATE;
    for (let i = 0; i < n; i++) out[i] += amp * Math.sin(w * i + phase);
  }
  return out;
}

const range = (count) => Array.from({length: count}, (_, i) => i + 1);

const STYLE_RENDERERS = {
  // Pure sine with a whisper of second harmonic: round, rounded-off "boop".
  soft: (n, f) => applyEnvelope(additive(n, f, [[1, 1], [2, 0.12]]), {decay: 0.02}),

  // 25% pulse wave, band-limited (first 12 harmonics): retro 8-bit, but not fizzy.
  chip: (n, f) => {
    const duty = 0.25;
    const harmonics = range(12).map((k) => [k, Math.sin(Math.PI * k * duty) / k, Math.PI / 2]);
    return applyEnvelope(additive(n, f, harmonics), {decay: 0.03});
  },

  // Triangle an octave down, through a gentle low-pass: mellow, hollow "bup".
  warm: (n, f) => {
    const harmonics = [1, 3, 5, 7, 9].map((k, i) => [k, (i % 2 ? -1 : 1) / (k * k)]);
    return applyEnvelope(lowPass(additive(n, f / 2, harmonics), 1800), {decay: 0.025});
  },

  // Karplus-Strong plucked string with a softened excitation: short, woody "tok".
  pluck: (n, f) => {
    const period = Math.max(2, Math.round(SAMPLE_RATE / f));
    const noise = noiseSource(Math.round(f));
    const delay = new Float32Array(period);
    for (let i = 0; i < period; i++) delay[i] = noise();
    lowPass(delay, 1500);
    const mean = delay.reduce((s, x) => s + x, 0) / period;
    for (let i = 0; i < period; i++) delay[i] -= mean;
    const out = new Float32Array(n);
    for (let i = 0; i < n; i++) {
      const j = i % period;
      out[i] = delay[j];
      delay[j] = 0.994 * 0.5 * (delay[j] + delay[(j + 1) % period]);
    }
    return applyEnvelope(lowPass(out, 2200), {decay: 0.03});
  },

  // Sine that glides up a fourth into its pitch in the first 18 ms: a friendly, questioning "bwip".
  chirp: (n, f) => {
    const out = new Float32Array(n);
    const glideN = lengthOf(0.018);
    let phase = 0;
    for (let i = 0; i < n; i++) {
      const p = Math.min(1, i / glideN);
      const freq = f * Math.pow(0.75, (1 - p) ** 2);
      phase += (TAU * freq) / SAMPLE_RATE;
      out[i] = Math.sin(phase) + 0.1 * Math.sin(2 * phase);
    }
    return applyEnvelope(out, {decay: 0.022});
  },
};

/** Peak per style; the pulse wave reads louder, so it sits a little lower. */
const STYLE_PEAK = {soft: 0.6, chip: 0.5, warm: 0.6, pluck: 0.6, chirp: 0.6};

function assertStyle(style) {
  if (!ALL_STYLES.includes(style)) throw new Error(`Unknown blip style: ${style} (expected one of ${ALL_STYLES.join(', ')})`);
}

export function blip(style, pitchHz, seconds = 0.05) {
  assertStyle(style);
  if (style === 'game') throw new Error("Blip style 'game' is derived from a recorded source; use gameBlips()");
  return normalize(STYLE_RENDERERS[style](lengthOf(seconds), pitchHz), STYLE_PEAK[style]);
}

/** Which of the four pitches demo blip i uses: a gentle non-monotone walk (1, 0, 3, 2, 1, 0, ...). */
export const pitchIndexForWord = (i) => (i * 3 + 1) % 4;

/** Lay 14 blips out at a steady dialogue pace (0.15 s apart, a pause after blip 7), 2.5 s total. */
function layOutLine(pick) {
  const out = new Float32Array(lengthOf(2.5));
  let t = 0.1;
  for (let i = 0; i < 14; i++) {
    out.set(pick(pitchIndexForWord(i)), lengthOf(t));
    t += i === 6 ? 0.4 : 0.15;
  }
  return out;
}

/** ~2.5 s of 14 blips at dialogue pace, cycling the four pitches. */
export function demoLine(style) {
  assertStyle(style);
  const pitched = BLIP_PITCHES.map((f) => blip(style, f));
  return layOutLine((k) => pitched[k]);
}

/** Same timing as demoLine, from ready-made blips; vary:false always uses the ratio-1.0 blip. */
export function demoLineFromBlips(blips, {vary}) {
  const base = blips[GAME_BLIP_RATIOS.indexOf(1)];
  return layOutLine((k) => (vary ? blips[k] : base));
}

/**
 * Decode 16-bit PCM mono WAV, walking RIFF chunks (extra chunks are skipped).
 * Throws on anything else.
 */
export function decodeWav(buffer) {
  if (buffer.length < 12 || buffer.toString('ascii', 0, 4) !== 'RIFF' || buffer.toString('ascii', 8, 12) !== 'WAVE') {
    throw new Error('Not a RIFF/WAVE file');
  }
  let fmt = null;
  let pos = 12;
  while (pos + 8 <= buffer.length) {
    const id = buffer.toString('ascii', pos, pos + 4);
    const size = buffer.readUInt32LE(pos + 4);
    const body = pos + 8;
    if (id === 'fmt ') {
      fmt = {
        format: buffer.readUInt16LE(body),
        channels: buffer.readUInt16LE(body + 2),
        sampleRate: buffer.readUInt32LE(body + 4),
        bits: buffer.readUInt16LE(body + 14),
      };
    } else if (id === 'data') {
      if (!fmt) throw new Error('WAV data chunk before fmt chunk');
      if (fmt.format !== 1) throw new Error(`Unsupported WAV format ${fmt.format}: need PCM`);
      if (fmt.channels !== 1) throw new Error(`Unsupported WAV: need mono, got ${fmt.channels} channels`);
      if (fmt.bits !== 16) throw new Error(`Unsupported WAV: need 16-bit, got ${fmt.bits}-bit`);
      const n = Math.floor(Math.min(size, buffer.length - body) / 2);
      const samples = new Float32Array(n);
      for (let i = 0; i < n; i++) samples[i] = buffer.readInt16LE(body + i * 2) / 32768;
      return {samples, sampleRate: fmt.sampleRate};
    }
    pos = body + size + (size % 2);
  }
  throw new Error('WAV has no data chunk');
}

/** Linear-interpolation resample: ratio > 1 raises pitch and shortens; ends with a short fade to 0. */
export function resample(samples, ratio) {
  const n = Math.max(1, Math.round(samples.length / ratio));
  const out = new Float32Array(n);
  const last = samples.length - 1;
  for (let i = 0; i < n; i++) {
    const pos = Math.min(i * ratio, last);
    const i0 = Math.floor(pos);
    const frac = pos - i0;
    out[i] = samples[i0] + frac * (samples[Math.min(i0 + 1, last)] - samples[i0]);
  }
  const fadeN = Math.min(n, lengthOf(RESAMPLE_FADE));
  for (let k = 0; k < fadeN; k++) out[n - 1 - k] *= 0.5 - 0.5 * Math.cos((Math.PI * k) / fadeN);
  return out;
}

/** The four pitch variants of the recorded blip. */
export const gameBlips = (source) => GAME_BLIP_RATIOS.map((ratio) => resample(source, ratio));

/** ~0.12 s: sine sweeping quickly down from 880 Hz to 330 Hz. */
export function pop() {
  const n = lengthOf(0.12);
  const out = new Float32Array(n);
  let phase = 0;
  for (let i = 0; i < n; i++) {
    const p = i / n;
    const freq = 330 + 550 * Math.exp(-p * 6);
    phase += (TAU * freq) / SAMPLE_RATE;
    out[i] = Math.sin(phase) + 0.15 * Math.sin(2 * phase);
  }
  return normalize(applyEnvelope(out, {attack: 0.002, decay: 0.04, endFade: 0.012}), 0.7);
}

/** ~0.03 s: bright, short click (two high partials plus a breath of noise). */
export function tick() {
  const n = lengthOf(0.03);
  const out = additive(n, 3000, [[1, 1], [1.6, 0.45]]);
  const noise = noiseSource(7);
  for (let i = 0; i < n; i++) out[i] += 0.25 * noise() * Math.exp(-i / lengthOf(0.002));
  return normalize(applyEnvelope(out, {attack: 0.001, decay: 0.006, endFade: 0.006}), 0.55);
}

/** ~0.45 s: seeded noise through a two-stage one-pole low-pass whose cutoff sweeps up then down. */
export function whoosh() {
  const n = lengthOf(0.45);
  const out = new Float32Array(n);
  const noise = noiseSource(1234);
  let y1 = 0;
  let y2 = 0;
  for (let i = 0; i < n; i++) {
    const p = i / (n - 1);
    const sweep = Math.sin(Math.PI * Math.min(1, p / 0.8)) ** 2;
    const cutoff = 250 + 3200 * sweep;
    const k = 1 - Math.exp((-TAU * cutoff) / SAMPLE_RATE);
    y1 += k * (noise() - y1);
    y2 += k * (y1 - y2);
    const env = Math.sin(Math.PI * p) ** 2 * (1 - 0.35 * p);
    out[i] = y2 * env;
  }
  return normalize(out, 0.55);
}

/** Every committed sound file, by output name, with blips in the chosen style. */
export function sfxFiles(style, {blipSource} = {}) {
  assertStyle(style);
  const files = {};
  if (style === 'game') {
    if (!blipSource) throw new Error("Style 'game' needs a blip source (assets/sfx/type-blip.wav)");
    gameBlips(blipSource).forEach((b, i) => (files[`blip-${i}`] = b));
  } else {
    BLIP_PITCHES.forEach((f, i) => (files[`blip-${i}`] = blip(style, f)));
  }
  files.pop = pop();
  files.tick = tick();
  files.whoosh = whoosh();
  return files;
}

const EFFECTS = Object.freeze(['pop', 'tick', 'whoosh']);
const MAX_FILE_BYTES = 64 * 1024;

/** Throws unless `bytes` is a 16-bit mono 44.1 kHz PCM WAV under 64 KB (the committed-sound rules). */
function assertEffectSource(name, bytes) {
  const {sampleRate} = decodeWav(bytes);
  if (sampleRate !== SAMPLE_RATE) throw new Error(`Effect source ${name}.wav must be ${SAMPLE_RATE} Hz, got ${sampleRate}`);
  if (bytes.length >= MAX_FILE_BYTES) throw new Error(`Effect source ${name}.wav must be under 64 KB, got ${bytes.length} bytes`);
}

/**
 * Every committed sound file as WAV bytes, by output name. A beat effect whose source WAV is given in
 * `effectSources` (assets/sfx/<name>.wav) is copied byte for byte; a missing one falls back to the synthesized sound.
 */
export function outputFiles(style, {blipSource, effectSources = {}} = {}) {
  const files = {};
  for (const [name, samples] of Object.entries(sfxFiles(style, {blipSource}))) {
    const source = EFFECTS.includes(name) ? effectSources[name] : undefined;
    if (source) assertEffectSource(name, source);
    files[name] = source ? Buffer.from(source) : encodeWav(samples);
  }
  return files;
}
