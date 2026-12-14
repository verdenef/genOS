import {test} from 'node:test';
import assert from 'node:assert/strict';
import {MUSIC, musicVolume} from './mix.ts';

const close = (actual: number, expected: number) => assert.ok(Math.abs(actual - expected) < 1e-9, `${actual} != ${expected}`);
const voice = [{start: 100, end: 200}];

test('music plays at base volume far from narration', () => {
  close(musicVolume(10, voice, 1000), MUSIC.base);
});

test('music ducks while narration plays', () => {
  close(musicVolume(150, voice, 1000), MUSIC.ducked);
});

test('music ramps between base and ducked near narration', () => {
  close(musicVolume(96, voice, 1000), (MUSIC.base + MUSIC.ducked) / 2);
  close(musicVolume(204, voice, 1000), (MUSIC.base + MUSIC.ducked) / 2);
});

test('music fades out over the last frames', () => {
  close(musicVolume(970, voice, 1000), MUSIC.base / 2);
  close(musicVolume(1000, voice, 1000), 0);
});
