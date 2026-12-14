import {test} from 'node:test';
import assert from 'node:assert/strict';
import {activeChunk, chunkWords, fallbackWords} from './captions.ts';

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
