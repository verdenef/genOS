import {test} from 'node:test';
import assert from 'node:assert/strict';
import {activeChunk, chunkWords, fallbackWords, sceneWords} from './captions.ts';

const words = fallbackWords('One two three. Four five six seven eight nine', 0, 9);

test('fallbackWords spaces words evenly over the duration', () => {
  assert.equal(words.length, 9);
  assert.deepEqual(words[0], {text: 'One', start: 0, end: 1});
  assert.deepEqual(words[8], {text: 'nine', start: 8, end: 9});
  assert.deepEqual(fallbackWords('a b', 2, 1)[1], {text: 'b', start: 2.5, end: 3});
});

test('chunkWords breaks after sentence punctuation or at the size limit', () => {
  const chunks = chunkWords(words, 4).map((chunk) => chunk.map((w) => w.text));
  assert.deepEqual(chunks, [
    ['One', 'two', 'three.'],
    ['Four', 'five', 'six', 'seven'],
    ['eight', 'nine'],
  ]);
});

test('activeChunk finds the chunk and current word at a time', () => {
  const chunks = chunkWords(words, 4);
  assert.equal(activeChunk(chunks, -0.5), null);
  assert.deepEqual(
    (({chunk, index}) => [chunk[0].text, index])(activeChunk(chunks, 1.2)!),
    ['One', 1],
  );
  assert.deepEqual(
    (({chunk, index}) => [chunk[0].text, index])(activeChunk(chunks, 3.5)!),
    ['Four', 0],
  );
  assert.deepEqual(
    (({chunk, index}) => [chunk[0].text, index])(activeChunk(chunks, 9.5)!),
    ['eight', 1],
  );
  assert.equal(activeChunk(chunks, 9.7), null);
});

const close = (actual: number, expected: number) => assert.ok(Math.abs(actual - expected) < 1e-9, `${actual} != ${expected}`);
const win = {leadSeconds: 0.4, tailSeconds: 0.8};

test('sceneWords uses explicit wordTimes: each word ends where the next starts', () => {
  const ws = sceneWords({caption: 'a b c', targetSeconds: 5, wordTimes: [0.5, 1, 2]}, win);
  assert.deepEqual(ws.map((w) => w.text), ['a', 'b', 'c']);
  assert.deepEqual(ws.slice(0, 2), [
    {text: 'a', start: 0.5, end: 1},
    {text: 'b', start: 1, end: 2},
  ]);
  close(ws[2].start, 2);
  close(ws[2].end, 2.6);
});

test('sceneWords caps the last explicit word at targetSeconds - tailSeconds', () => {
  const ws = sceneWords({caption: 'a b', targetSeconds: 3, wordTimes: [1, 2]}, win);
  close(ws[1].end, 2.2);
});

test('sceneWords throws when wordTimes does not match the word count', () => {
  assert.throws(() => sceneWords({caption: 'a b c', targetSeconds: 5, wordTimes: [1, 2]}, win), /word/);
});

test('sceneWords spreads words evenly inside the caption window without wordTimes', () => {
  const ws = sceneWords({caption: 'a b c d', targetSeconds: 5.2}, win);
  assert.deepEqual(ws.map((w) => w.text), ['a', 'b', 'c', 'd']);
  close(ws[1].start, 1.4);
  close(ws[1].end, 2.4);
  close(ws[0].start, 0.4);
  close(ws[3].end, 4.4);
});
