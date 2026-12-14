import {test} from 'node:test';
import assert from 'node:assert/strict';
import {SCENES} from './script.ts';
import {layoutScenes} from './timing.ts';

test('layoutScenes places scenes back to back at their target length', () => {
  const slots = layoutScenes(
    [
      {id: 'a', targetSeconds: 2},
      {id: 'b', targetSeconds: 3},
      {id: 'c', targetSeconds: 1},
    ],
    30,
  );
  assert.deepEqual(slots, [
    {id: 'a', from: 0, durationInFrames: 60},
    {id: 'b', from: 60, durationInFrames: 90},
    {id: 'c', from: 150, durationInFrames: 30},
  ]);
});

test('layoutScenes rounds each scene to the nearest frame', () => {
  const slots = layoutScenes(
    [
      {id: 'a', targetSeconds: 1.01},
      {id: 'b', targetSeconds: 1.02},
    ],
    30,
  );
  assert.deepEqual(slots, [
    {id: 'a', from: 0, durationInFrames: 30},
    {id: 'b', from: 30, durationInFrames: 31},
  ]);
});

test('SCENES lay out to 3780 frames (126 s) at 30 fps', () => {
  const slots = layoutScenes(SCENES, 30);
  const last = slots[slots.length - 1];
  assert.equal(last.from + last.durationInFrames, 3780);
});
