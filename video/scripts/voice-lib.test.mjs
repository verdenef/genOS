import {test} from 'node:test';
import assert from 'node:assert/strict';
import {alignmentToWords, clipDuration, sceneHash, staleSceneIds} from './voice-lib.mjs';

const settings = {stability: 0.45, similarity_boost: 0.75, style: 0.3, use_speaker_boost: true, speed: 1.05};
const base = {narration: 'Hello there.', voiceId: 'v1', modelId: 'm1', voiceSettings: settings};

test('sceneHash is stable and 12 hex chars', () => {
  assert.equal(sceneHash(base), sceneHash({...base}));
  assert.match(sceneHash(base), /^[0-9a-f]{12}$/);
});

test('sceneHash changes with narration, voice, model and settings', () => {
  const h = sceneHash(base);
  assert.notEqual(sceneHash({...base, narration: 'Hello.'}), h);
  assert.notEqual(sceneHash({...base, voiceId: 'v2'}), h);
  assert.notEqual(sceneHash({...base, modelId: 'm2'}), h);
  assert.notEqual(sceneHash({...base, voiceSettings: {...settings, speed: 1}}), h);
});

const alignment = {
  characters: ['H', 'i', ' ', 't', 'h', 'e', 'r', 'e', '.'],
  character_start_times_seconds: [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8],
  character_end_times_seconds: [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9],
};

test('alignmentToWords groups characters into words with start and end times', () => {
  assert.deepEqual(alignmentToWords(alignment), [
    {text: 'Hi', start: 0, end: 0.2},
    {text: 'there.', start: 0.3, end: 0.9},
  ]);
});

test('clipDuration is the last character end time', () => {
  assert.equal(clipDuration(alignment), 0.9);
  assert.equal(clipDuration({characters: [], character_start_times_seconds: [], character_end_times_seconds: []}), 0);
});

test('staleSceneIds flags missing, changed, and unvoiced scenes', () => {
  const scenes = [
    {id: 'a', narration: 'One.'},
    {id: 'b', narration: 'Two.'},
    {id: 'c', narration: 'Three.'},
  ];
  const hashOf = (narration) => sceneHash({narration, voiceId: 'v1', modelId: 'm1', voiceSettings: settings});
  const manifest = {
    voiceId: 'v1',
    modelId: 'm1',
    scenes: {
      a: {hash: hashOf('One.'), file: 'voice/a.mp3', durationSeconds: 1, words: []},
      b: {hash: hashOf('Old two.'), file: 'voice/b.mp3', durationSeconds: 1, words: []},
    },
  };
  assert.deepEqual(staleSceneIds(scenes, manifest, settings), ['b', 'c']);
  assert.deepEqual(staleSceneIds(scenes, {voiceId: null, modelId: null, scenes: {}}, settings), ['a', 'b', 'c']);
});
