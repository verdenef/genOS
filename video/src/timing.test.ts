import {test} from 'node:test';
import assert from 'node:assert/strict';
import {layoutScenes, sceneFrames, type Manifest} from './timing.ts';

const pad = {leadSeconds: 0.4, tailSeconds: 0.8};
const entry = (durationSeconds: number) => ({hash: 'h', file: 'voice/x.mp3', durationSeconds, words: []});

test('sceneFrames uses the target length when the scene is not voiced', () => {
  assert.equal(sceneFrames(7, undefined, 30, pad), 210);
});

test('sceneFrames grows to fit a longer voice clip plus padding', () => {
  assert.equal(sceneFrames(7, entry(7.5), 30, pad), 261);
});

test('sceneFrames keeps the target when the voice clip is shorter', () => {
  assert.equal(sceneFrames(7, entry(3), 30, pad), 210);
});

test('layoutScenes places scenes back to back', () => {
  const manifest: Manifest = {voiceId: 'v', modelId: 'm', scenes: {b: entry(9.8)}};
  const slots = layoutScenes(
    [
      {id: 'a', targetSeconds: 2},
      {id: 'b', targetSeconds: 3},
      {id: 'c', targetSeconds: 1},
    ],
    manifest,
    30,
    pad,
  );
  assert.deepEqual(slots, [
    {id: 'a', from: 0, durationInFrames: 60},
    {id: 'b', from: 60, durationInFrames: 330},
    {id: 'c', from: 390, durationInFrames: 30},
  ]);
});
