import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {BLIP_STYLES, GAME_BLIP_RATIOS, SAMPLE_RATE, blip, decodeWav, demoLine, demoLineFromBlips, encodeWav, gameBlips, outputFiles, pop, resample, sfxFiles, tick, whoosh} from './sfx-lib.mjs';

const seconds = (samples) => samples.length / SAMPLE_RATE;
const peak = (samples) => samples.reduce((max, x) => Math.max(max, Math.abs(x)), 0);

const sounds = () => ({
  ...Object.fromEntries(BLIP_STYLES.map((style) => [`blip:${style}`, {make: () => blip(style, 554), target: 0.05}])),
  pop: {make: pop, target: 0.12},
  tick: {make: tick, target: 0.03},
  whoosh: {make: whoosh, target: 0.45},
});

test('BLIP_STYLES lists the five candidate styles', () => {
  assert.deepEqual([...BLIP_STYLES], ['soft', 'chip', 'warm', 'pluck', 'chirp']);
});

test('encodeWav writes a 16-bit mono PCM RIFF header and 2 bytes per sample', () => {
  const samples = new Float32Array([0, 0.5, -0.5, 0.25]);
  const wav = encodeWav(samples);
  assert.equal(wav.length, 44 + 2 * samples.length);
  assert.equal(wav.toString('ascii', 0, 4), 'RIFF');
  assert.equal(wav.readUInt32LE(4), 36 + 2 * samples.length);
  assert.equal(wav.toString('ascii', 8, 12), 'WAVE');
  assert.equal(wav.toString('ascii', 12, 16), 'fmt ');
  assert.equal(wav.readUInt32LE(16), 16);
  assert.equal(wav.readUInt16LE(20), 1); // PCM
  assert.equal(wav.readUInt16LE(22), 1); // mono
  assert.equal(wav.readUInt32LE(24), 44100);
  assert.equal(wav.readUInt32LE(28), 44100 * 2); // byte rate
  assert.equal(wav.readUInt16LE(32), 2); // block align
  assert.equal(wav.readUInt16LE(34), 16); // bits per sample
  assert.equal(wav.toString('ascii', 36, 40), 'data');
  assert.equal(wav.readUInt32LE(40), 2 * samples.length);
  assert.equal(wav.readInt16LE(44), 0);
  assert.equal(wav.readInt16LE(46), 16384);
  assert.equal(wav.readInt16LE(48), -16384);
});

test('encodeWav honours a custom sample rate', () => {
  const wav = encodeWav(new Float32Array(2), 22050);
  assert.equal(wav.readUInt32LE(24), 22050);
  assert.equal(wav.readUInt32LE(28), 44100);
});

test('encodeWav clamps out-of-range samples to [-1, 1]', () => {
  const wav = encodeWav(new Float32Array([3, -3, 1, -1]));
  assert.equal(wav.readInt16LE(44), 32767);
  assert.equal(wav.readInt16LE(46), -32767);
  assert.equal(wav.readInt16LE(48), 32767);
  assert.equal(wav.readInt16LE(50), -32767);
});

test('every sound lasts within 5 ms of its target', () => {
  for (const [name, {make, target}] of Object.entries(sounds())) {
    assert.ok(Math.abs(seconds(make()) - target) <= 0.005, `${name}: ${seconds(make())} s vs ${target} s`);
  }
});

test('every sound peaks above 0.1 and at most 1', () => {
  for (const [name, {make}] of Object.entries(sounds())) {
    const p = peak(make());
    assert.ok(p > 0.1 && p <= 1, `${name}: peak ${p}`);
  }
});

test('blips peak near 0.6', () => {
  for (const style of BLIP_STYLES) {
    const p = peak(blip(style, 554));
    assert.ok(p > 0.4 && p <= 0.7, `${style}: peak ${p}`);
  }
});

test('every sound starts near zero and ends without a click', () => {
  const tail = Math.round(0.005 * SAMPLE_RATE);
  for (const [name, {make}] of Object.entries({...sounds(), demo: {make: () => demoLine('soft')}})) {
    const samples = make();
    assert.ok(Math.abs(samples[0]) < 0.01, `${name}: first sample ${samples[0]}`);
    const end = peak(samples.subarray(samples.length - tail));
    assert.ok(end < 0.01, `${name}: last 5 ms peak ${end}`);
  }
});

test('sounds are deterministic (identical bytes on every call)', () => {
  for (const [name, {make}] of Object.entries(sounds())) {
    assert.ok(encodeWav(make()).equals(encodeWav(make())), name);
  }
  for (const style of BLIP_STYLES) assert.ok(encodeWav(demoLine(style)).equals(encodeWav(demoLine(style))), style);
});

test('blip throws on an unknown style', () => {
  assert.throws(() => blip('nope', 554), /unknown blip style/i);
  assert.throws(() => demoLine('nope'), /unknown blip style/i);
  assert.throws(() => sfxFiles('nope'), /unknown blip style/i);
});

test('the five styles sound different from each other', () => {
  const rendered = BLIP_STYLES.map((style) => blip(style, 554));
  for (let i = 0; i < rendered.length; i++) {
    for (let j = i + 1; j < rendered.length; j++) {
      const a = rendered[i];
      const b = rendered[j];
      let diff = 0;
      for (let k = 0; k < Math.min(a.length, b.length); k++) diff += (a[k] - b[k]) ** 2;
      assert.ok(diff > 1, `${BLIP_STYLES[i]} vs ${BLIP_STYLES[j]}: squared difference ${diff}`);
    }
  }
});

test('a higher pitch gives a different blip', () => {
  assert.ok(!encodeWav(blip('soft', 494)).equals(encodeWav(blip('soft', 659))));
});

test('demoLine lasts about 2.5 s for every style', () => {
  for (const style of BLIP_STYLES) {
    const s = seconds(demoLine(style));
    assert.ok(s > 2.3 && s < 2.7, `${style}: ${s} s`);
    assert.ok(peak(demoLine(style)) <= 1);
  }
});

test('sfxFiles names the seven output files', () => {
  const files = sfxFiles('soft');
  assert.deepEqual(Object.keys(files).sort(), ['blip-0', 'blip-1', 'blip-2', 'blip-3', 'pop', 'tick', 'whoosh']);
  for (const samples of Object.values(files)) assert.ok(samples instanceof Float32Array);
  const blips = ['blip-0', 'blip-1', 'blip-2', 'blip-3'].map((name) => encodeWav(files[name]));
  assert.equal(new Set(blips.map((b) => b.toString('base64'))).size, 4);
  for (const samples of Object.values(files)) assert.ok(44 + 2 * samples.length < 64 * 1024);
});

// ---- game-sound blips (derived from the human's own type-blip.wav) ----

const realWav = () => readFileSync(new URL('../assets/sfx/type-blip.wav', import.meta.url));
const fakeSource = () => Float32Array.from({length: 1985}, (_, i) => 0.5 * Math.sin(i * 0.2) * Math.exp(-i / 600));

test('decodeWav round-trips encodeWav output (within 16-bit quantisation)', () => {
  const samples = new Float32Array([0, 0.5, -0.5, 0.25, -1, 1]);
  const {samples: back, sampleRate} = decodeWav(encodeWav(samples, 22050));
  assert.equal(sampleRate, 22050);
  assert.equal(back.length, samples.length);
  for (let i = 0; i < samples.length; i++) assert.ok(Math.abs(back[i] - samples[i]) < 1e-4, `sample ${i}`);
});

test('decodeWav skips extra chunks before data', () => {
  const wav = encodeWav(new Float32Array([0.5, -0.5]));
  const list = Buffer.concat([Buffer.from('LIST', 'ascii'), Buffer.from([3, 0, 0, 0]), Buffer.from([1, 2, 3, 0])]); // odd size + pad byte
  const withList = Buffer.concat([wav.subarray(0, 36), list, wav.subarray(36)]);
  const {samples} = decodeWav(withList);
  assert.equal(samples.length, 2);
  assert.ok(Math.abs(samples[0] - 0.5) < 1e-4);
});

test('decodeWav rejects stereo, 8-bit and non-WAV input', () => {
  const stereo = encodeWav(new Float32Array(4));
  stereo.writeUInt16LE(2, 22);
  assert.throws(() => decodeWav(stereo), /mono/i);
  const eight = encodeWav(new Float32Array(4));
  eight.writeUInt16LE(8, 34);
  assert.throws(() => decodeWav(eight), /16-bit/i);
  assert.throws(() => decodeWav(Buffer.from('not a wav file at all, really')), /RIFF|WAVE/);
});

test('resample at ratio 1.0 is the identity except for the end fade', () => {
  const src = fakeSource();
  const out = resample(src, 1);
  assert.equal(out.length, src.length);
  const fade = Math.ceil(0.003 * SAMPLE_RATE) + 1;
  for (let i = 0; i < src.length - fade; i++) assert.ok(Math.abs(out[i] - src[i]) < 1e-6, `sample ${i}`);
});

test('resample at ratio 1.12 shortens to about n/1.12 and ends near zero', () => {
  const src = Float32Array.from({length: 1985}, () => 0.5);
  const out = resample(src, 1.12);
  assert.ok(Math.abs(out.length - src.length / 1.12) <= 2, `length ${out.length}`);
  assert.ok(Math.abs(out[out.length - 1]) < 0.01);
});

test('resample ratio below 1 lengthens', () => {
  assert.ok(resample(fakeSource(), 0.94).length > fakeSource().length);
});

test('gameBlips gives four distinct, deterministic variants at the declared ratios', () => {
  assert.deepEqual(GAME_BLIP_RATIOS, [0.94, 1.0, 1.06, 1.12]);
  const a = gameBlips(fakeSource());
  const b = gameBlips(fakeSource());
  assert.equal(a.length, 4);
  assert.equal(new Set(a.map((x) => encodeWav(x).toString('base64'))).size, 4);
  a.forEach((x, i) => assert.ok(encodeWav(x).equals(encodeWav(b[i]))));
  assert.ok(a[0].length > a[1].length && a[1].length > a[2].length && a[2].length > a[3].length);
});

test("sfxFiles('game') needs a blip source and then names the seven files", () => {
  assert.throws(() => sfxFiles('game'), /blip source/i);
  const files = sfxFiles('game', {blipSource: fakeSource()});
  assert.deepEqual(Object.keys(files).sort(), ['blip-0', 'blip-1', 'blip-2', 'blip-3', 'pop', 'tick', 'whoosh']);
  for (const samples of Object.values(files)) assert.ok(samples instanceof Float32Array);
  assert.equal(files['blip-1'].length, fakeSource().length);
});

test('demoLineFromBlips lasts about 2.5 s; vary:false uses only the ratio-1.0 blip', () => {
  const blips = gameBlips(fakeSource());
  const varied = demoLineFromBlips(blips, {vary: true});
  const same = demoLineFromBlips(blips, {vary: false});
  assert.ok(Math.abs(seconds(varied) - 2.5) < 0.01 && Math.abs(seconds(same) - 2.5) < 0.01);
  assert.ok(!encodeWav(varied).equals(encodeWav(same)));
  const only = demoLineFromBlips([blips[1], blips[1], blips[1], blips[1]], {vary: true});
  assert.ok(encodeWav(only).equals(encodeWav(same)));
});

test('the real type-blip.wav is 44.1 kHz and about 45 ms', () => {
  const {samples, sampleRate} = decodeWav(realWav());
  assert.equal(sampleRate, 44100);
  assert.ok(Math.abs(samples.length / sampleRate - 0.045) < 0.003, `${samples.length / sampleRate} s`);
  assert.ok(peak(samples) > 0.05);
  for (const b of gameBlips(samples)) assert.ok(Math.abs(b[b.length - 1]) < 0.01);
});

// ---- beat effects copied byte for byte from assets/sfx (ElevenLabs sources) ----

const assetWav = (name) => readFileSync(new URL(`../assets/sfx/${name}.wav`, import.meta.url));

test('outputFiles copies a present effect source byte for byte', () => {
  const whooshSrc = encodeWav(Float32Array.from({length: 300}, (_, i) => 0.3 * Math.sin(i / 5)));
  const files = outputFiles('game', {blipSource: fakeSource(), effectSources: {whoosh: whooshSrc}});
  assert.deepEqual(Object.keys(files).sort(), ['blip-0', 'blip-1', 'blip-2', 'blip-3', 'pop', 'tick', 'whoosh']);
  assert.ok(files.whoosh.equals(whooshSrc));
  for (const b of Object.values(files)) assert.ok(Buffer.isBuffer(b));
});

test('outputFiles falls back to the synthesized effect when its source is missing', () => {
  const files = outputFiles('game', {blipSource: fakeSource(), effectSources: {}});
  assert.ok(files.pop.equals(encodeWav(pop())));
  assert.ok(files.tick.equals(encodeWav(tick())));
  assert.ok(files.whoosh.equals(encodeWav(whoosh())));
  assert.ok(files['blip-1'].equals(encodeWav(gameBlips(fakeSource())[1])));
});

test('outputFiles rejects an effect source that is not 16-bit mono 44.1 kHz or is 64 KB or more', () => {
  const at22k = encodeWav(new Float32Array(10), 22050);
  assert.throws(() => outputFiles('soft', {effectSources: {pop: at22k}}), /pop.*44100/);
  const stereo = encodeWav(new Float32Array(10));
  stereo.writeUInt16LE(2, 22);
  assert.throws(() => outputFiles('soft', {effectSources: {tick: stereo}}), /mono/i);
  const huge = encodeWav(new Float32Array(33000));
  assert.throws(() => outputFiles('soft', {effectSources: {whoosh: huge}}), /whoosh.*64 KB/);
});

test('the committed ElevenLabs effect sources pass through unchanged', () => {
  const effectSources = Object.fromEntries(['whoosh', 'pop', 'tick'].map((n) => [n, assetWav(n)]));
  const files = outputFiles('game', {blipSource: decodeWav(realWav()).samples, effectSources});
  for (const n of ['whoosh', 'pop', 'tick']) assert.ok(files[n].equals(effectSources[n]), n);
});
