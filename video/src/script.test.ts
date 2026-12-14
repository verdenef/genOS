import {test} from 'node:test';
import assert from 'node:assert/strict';
import {BLIP, CAPTION_WINDOW, SCENES} from './script.ts';

test('scene ids are unique', () => {
  assert.equal(new Set(SCENES.map((s) => s.id)).size, SCENES.length);
});

test('the video runs 60–90 s', () => {
  const total = SCENES.reduce((sum, s) => sum + s.targetSeconds, 0);
  assert.ok(total >= 60 && total <= 90, `total ${total}`);
});

test('every wordTimes matches its caption word count and ascends inside the caption window', () => {
  for (const scene of SCENES) {
    if (!scene.wordTimes) continue;
    const count = scene.caption.split(/\s+/).filter(Boolean).length;
    assert.equal(scene.wordTimes.length, count, scene.id);
    for (let i = 1; i < scene.wordTimes.length; i++) assert.ok(scene.wordTimes[i] > scene.wordTimes[i - 1], scene.id);
    assert.ok(scene.wordTimes[0] >= 0, scene.id);
    assert.ok(scene.wordTimes[scene.wordTimes.length - 1] < scene.targetSeconds - CAPTION_WINDOW.tailSeconds, scene.id);
  }
});

test('the hook lands "Every. Single. Session." on its slam beats', () => {
  const hook = SCENES.find((s) => s.id === 'hook')!;
  assert.deepEqual(hook.wordTimes, [0.6, 1.0, 1.4, 1.8, 2.2, 2.6, 4.0, 4.6, 5.2]);
  assert.deepEqual(
    hook.sfx.map((c) => c.atSeconds),
    [4.0, 4.6, 5.2],
  );
});

test('every cue sits inside its scene', () => {
  for (const scene of SCENES)
    for (const cue of scene.sfx) assert.ok(cue.atSeconds >= 0 && cue.atSeconds < scene.targetSeconds, `${scene.id} ${cue.atSeconds}`);
});

test('blips stay quiet under the beat effects', () => {
  assert.equal(BLIP.style, 'game');
  assert.ok(BLIP.volume <= 0.5);
  assert.equal(BLIP.variants, 4);
  assert.equal(BLIP.skipNearCueSeconds, 0.12);
});
