import {test} from 'node:test';
import assert from 'node:assert/strict';
import {typedBlips} from './blips.ts';
import {sceneSchedule, typeSchedule, typingEnd} from './dialogue.ts';
import {BLIP, DIALOGUE, SCENES} from './script.ts';

const close = (actual: number, expected: number) => assert.ok(Math.abs(actual - expected) < 1e-9, `${actual} != ${expected}`);
const opts = {blipEvery: 3, variants: 4, skipNearCueSeconds: 0.12};
// One character per second from 0, no pauses, so times equal indices.
const schedule = (line: string) => typeSchedule(line, 0, {charsPerSecond: 1, pauseAfterPunctuation: 0});

test('typedBlips blips on every blipEvery-th letter or digit, starting with the first', () => {
  const blips = typedBlips(schedule('abcdefg'), [], opts);
  assert.deepEqual(
    blips.map((b) => b.atSeconds),
    [0, 3, 6],
  );
  for (const b of blips) assert.ok(Number.isInteger(b.variant) && b.variant >= 0 && b.variant < BLIP.variants);
});

test('typedBlips never blips on spaces or punctuation and does not count them', () => {
  // letters and digits: a@0 b@2 c@3 d@5 4@6 2@8; every 2nd of them blips
  const blips = typedBlips(schedule('a bc.d4,2!'), [], {...opts, blipEvery: 2});
  assert.deepEqual(
    blips.map((b) => b.atSeconds),
    [0, 3, 6],
  );
});

test('typedBlips skips letters within skipNearCueSeconds of a beat cue', () => {
  const blips = typedBlips(schedule('abcdefghij'), [{atSeconds: 3.1}, {atSeconds: 8.9}], opts);
  assert.deepEqual(
    blips.map((b) => b.atSeconds),
    [0, 6],
  );
});

test('typedBlips plays nothing after the last character', () => {
  for (const scene of SCENES) {
    const s = sceneSchedule(scene);
    for (const b of typedBlips(s, scene.sfx)) assert.ok(b.atSeconds <= typingEnd(s) + 1e-9, scene.id);
  }
});

test('typedBlips defaults to DIALOGUE.blipEvery and BLIP', () => {
  assert.equal(DIALOGUE.blipEvery, 3);
  const line = 'abcdefghijkl';
  assert.deepEqual(typedBlips(schedule(line), []), typedBlips(schedule(line), [], opts));
});

test('typedBlips never repeats a variant back to back', () => {
  const lists = [schedule('aaaaaaaaaaaaaaaaaaaaaaaaaaaaaa'), ...SCENES.map(sceneSchedule)];
  for (const list of lists) {
    const blips = typedBlips(list, []);
    for (let i = 1; i < blips.length; i++) assert.notEqual(blips[i].variant, blips[i - 1].variant);
  }
});

test('typedBlips avoids long two-pitch sing-song runs in every scene', () => {
  for (const scene of SCENES) {
    const v = typedBlips(sceneSchedule(scene), scene.sfx).map((b) => b.variant);
    let run = 2;
    for (let i = 2; i < v.length; i++) {
      run = v[i] === v[i - 2] ? run + 1 : 2;
      assert.ok(run <= 4, `${scene.id}: alternating run in ${v.join('')}`);
    }
  }
});

test('typedBlips is deterministic and uses every variant across the video', () => {
  const all = SCENES.flatMap((s) => typedBlips(sceneSchedule(s), s.sfx));
  const again = SCENES.flatMap((s) => typedBlips(sceneSchedule(s), s.sfx));
  assert.deepEqual(all, again);
  assert.equal(new Set(all.map((b) => b.variant)).size, BLIP.variants);
});

test('typedBlips takes its variant count from opts', () => {
  for (const b of typedBlips(schedule('abcdefghijklmnop'), [], {...opts, variants: 2})) assert.ok(b.variant === 0 || b.variant === 1);
});

test('blip times follow the typing schedule (pauses included)', () => {
  const s = typeSchedule('ab. cd', 0, {charsPerSecond: 10, pauseAfterPunctuation: 0.5});
  const blips = typedBlips(s, [], {...opts, blipEvery: 1});
  const expected = [0, 0.1, 0.9, 1.0];
  blips.forEach((b, i) => close(b.atSeconds, expected[i]));
});
