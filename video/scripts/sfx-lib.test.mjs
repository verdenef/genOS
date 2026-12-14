import {test} from 'node:test';
import assert from 'node:assert/strict';
import {BLIP_STYLES, SAMPLE_RATE, blip, demoLine, encodeWav, pop, sfxFiles, tick, whoosh} from './sfx-lib.mjs';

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
