import {test} from 'node:test';
import assert from 'node:assert/strict';
import {MUSIC, musicVolume} from './mix.ts';

const close = (actual: number, expected: number) => assert.ok(Math.abs(actual - expected) < 1e-9, `${actual} != ${expected}`);
const total = 1000;

test('music fades in over the first frames', () => {
  assert.equal(MUSIC.fadeInFrames, 15);
  close(musicVolume(0, total), 0);
  close(musicVolume(7.5, total), MUSIC.base / 2);
  close(musicVolume(15, total), MUSIC.base);
});

test('music plays at base volume in the middle', () => {
  close(musicVolume(100, total), MUSIC.base);
  close(musicVolume(total - 1 - MUSIC.fadeOutFrames, total), MUSIC.base);
});

test('music fades out to exactly 0 on the last rendered frame', () => {
  assert.equal(MUSIC.fadeOutFrames, 60);
  close(musicVolume(total - 1 - 30, total), MUSIC.base / 2);
  close(musicVolume(total - 1, total), 0);
  close(musicVolume(total, total), 0);
});
