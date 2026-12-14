import {test} from 'node:test';
import assert from 'node:assert/strict';
import {blipSchedule} from './blips.ts';
import {sceneWords} from './captions.ts';
import {BLIP, CAPTION_WINDOW, SCENES} from './script.ts';
import type {Word} from './timing.ts';

const word = (text: string, start: number): Word => ({text, start, end: start + 0.3});
const words = ['one', 'two', 'three', 'four', 'five', 'six'].map((text, i) => word(text, i));

test('blipSchedule puts one blip on each word start when no cue is near', () => {
  const schedule = blipSchedule(words, []);
  assert.deepEqual(
    schedule.map((b) => b.atSeconds),
    [0, 1, 2, 3, 4, 5],
  );
  for (const b of schedule) assert.ok(Number.isInteger(b.variant) && b.variant >= 0 && b.variant < BLIP.variants);
});

test('blipSchedule skips words within skipNearCueSeconds of a cue', () => {
  const schedule = blipSchedule(words, [{atSeconds: 1.1}, {atSeconds: 2.9}, {atSeconds: 4.2}]);
  assert.deepEqual(
    schedule.map((b) => b.atSeconds),
    [0, 2, 4, 5],
  );
});

test('blipSchedule leaves the hook slams to their pop cues', () => {
  const hook = SCENES.find((s) => s.id === 'hook')!;
  const schedule = blipSchedule(sceneWords(hook, CAPTION_WINDOW), hook.sfx);
  assert.deepEqual(
    schedule.map((b) => b.atSeconds),
    [0.6, 1.0, 1.4, 1.8, 2.2, 2.6],
  );
});

test('blipSchedule never repeats a variant back to back', () => {
  const same = ['a', 'a', 'a', 'a', 'a'].map((text, i) => word(text, i));
  for (const list of [same, words, ...SCENES.map((s) => sceneWords(s, CAPTION_WINDOW))]) {
    const schedule = blipSchedule(list, []);
    for (let i = 1; i < schedule.length; i++) assert.notEqual(schedule[i].variant, schedule[i - 1].variant);
  }
});

test('blipSchedule is deterministic and uses more than one variant', () => {
  const all = SCENES.flatMap((s) => blipSchedule(sceneWords(s, CAPTION_WINDOW), s.sfx));
  const again = SCENES.flatMap((s) => blipSchedule(sceneWords(s, CAPTION_WINDOW), s.sfx));
  assert.deepEqual(all, again);
  assert.ok(new Set(all.map((b) => b.variant)).size > 1);
});

test('blipSchedule takes its variant count from opts', () => {
  const schedule = blipSchedule(words, [], {variants: 2, skipNearCueSeconds: 0.12});
  for (const b of schedule) assert.ok(b.variant === 0 || b.variant === 1);
});

test('blipSchedule avoids long two-pitch sing-song runs in every scene', () => {
  for (const scene of SCENES) {
    const v = blipSchedule(sceneWords(scene, CAPTION_WINDOW), scene.sfx).map((b) => b.variant);
    let run = 2;
    for (let i = 2; i < v.length; i++) {
      run = v[i] === v[i - 2] ? run + 1 : 2;
      assert.ok(run <= 4, `${scene.id}: alternating run in ${v.join('')}`);
    }
  }
});

test('blipSchedule gives punctuation-only words no blip', () => {
  const list = [word('hello', 0), word('—', 1), word('world', 2), word('42', 3), word('!?', 4)];
  assert.deepEqual(
    blipSchedule(list, []).map((b) => b.atSeconds),
    [0, 2, 3],
  );
});
