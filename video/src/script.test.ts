import {test} from 'node:test';
import assert from 'node:assert/strict';
import {CUE_VOLUME} from './mix.ts';
import {BLIP, DIALOGUE, SCENES} from './script.ts';

test('scene ids are unique', () => {
  assert.equal(new Set(SCENES.map((s) => s.id)).size, SCENES.length);
});

test('the video runs 90–130 s', () => {
  const total = SCENES.reduce((sum, s) => sum + s.targetSeconds, 0);
  assert.ok(total >= 90 && total <= 130, `total ${total}`);
});

test('each scene has one short dialogue line', () => {
  assert.deepEqual(
    SCENES.map((s) => [s.id, s.line]),
    [
      ['hook', 'Your AI forgets everything.'],
      ['reveal', 'genOS gives your project a brain.'],
      ['digest', 'Existing repo? kickoff digest maps every system.'],
      ['kickoff', 'Type kickoff. It reads the brain and plans.'],
      ['stack', 'Personas, AST call graphs, and senior restraint.'],
      ['build', 'Tiered subagents build, test, and audit each task.'],
      ['shutdown', 'Type shutdown. Sanity Gate saves clean state.'],
      ['handoff', 'Switch agents or harnesses. Same brain, zero loss.'],
      ['shield', 'Upgrade anytime. Your brain stays 100% shielded.'],
      ['anywhere', 'Any agent that reads your repo. 7 stack profiles.'],
      ['cta', 'One command. Root or sidecar. Never start at zero.'],
    ],
  );
  for (const s of SCENES) assert.ok(!/\n/.test(s.line), s.id);
});

test('scene lengths are unchanged', () => {
  assert.deepEqual(
    SCENES.map((s) => s.targetSeconds),
    [8, 8, 11, 11, 15, 14, 10, 16, 12, 12, 9],
  );
});

test('handoff dialogue waits for its title card before typing', () => {
  assert.equal(SCENES.find((s) => s.id === 'handoff')?.startSeconds, 2.8);
});

test('the hook keeps its "Every. Single. Session." slam pops', () => {
  const hook = SCENES.find((s) => s.id === 'hook')!;
  assert.deepEqual(
    hook.sfx.map((c) => [c.atSeconds, c.name]),
    [
      [4.0, 'pop'],
      [4.6, 'pop'],
      [5.2, 'pop'],
    ],
  );
});

test('every cue sits inside its scene', () => {
  for (const scene of SCENES)
    for (const cue of scene.sfx) assert.ok(cue.atSeconds >= 0 && cue.atSeconds < scene.targetSeconds, `${scene.id} ${cue.atSeconds}`);
});

test('every startSeconds, when given, sits inside its scene', () => {
  for (const scene of SCENES) {
    if (scene.startSeconds === undefined) continue;
    assert.ok(scene.startSeconds >= 0 && scene.startSeconds < scene.targetSeconds, scene.id);
  }
});

test('typing runs at 30 characters per second with a blip every 3rd letter', () => {
  assert.equal(DIALOGUE.charsPerSecond, 30);
  assert.equal(DIALOGUE.blipEvery, 3);
  assert.equal(DIALOGUE.pauseAfterPunctuation, 0.12);
  assert.equal(DIALOGUE.fadeInSeconds, 0.2);
  assert.equal(DIALOGUE.fadeOutSeconds, 0.3);
});

test('blips stay quiet under the beat effects', () => {
  assert.equal(BLIP.style, 'game');
  assert.ok(Math.abs(BLIP.volume - 0.3) < 1e-9);
  assert.equal(CUE_VOLUME, 0.5);
  assert.ok(BLIP.volume < CUE_VOLUME);
  assert.equal(BLIP.variants, 4);
  assert.equal(BLIP.skipNearCueSeconds, 0.12);
});
