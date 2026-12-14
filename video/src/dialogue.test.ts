import {test} from 'node:test';
import assert from 'node:assert/strict';
import {DIALOGUE_BOX, boxOpacity, estimatedWidth, sceneSchedule, typeSchedule, typedCount, typingEnd} from './dialogue.ts';
import {DIALOGUE, SCENES} from './script.ts';

const close = (actual: number, expected: number) => assert.ok(Math.abs(actual - expected) < 1e-9, `${actual} != ${expected}`);
const opts = {charsPerSecond: 10, pauseAfterPunctuation: 0.5};

test('typeSchedule reveals one character every 1/charsPerSecond from startSeconds', () => {
  const s = typeSchedule('abc', 1, opts);
  assert.deepEqual(s.map((c) => c.char), ['a', 'b', 'c']);
  close(s[0].at, 1);
  close(s[1].at, 1.1);
  close(s[2].at, 1.2);
});

test('typeSchedule pauses after . , and ?', () => {
  const s = typeSchedule('a. b, c? d', 0, opts);
  // a .   b ,   c ?   d
  const expected = [0, 0.1, 0.7, 0.8, 0.9, 1.5, 1.6, 1.7, 2.3, 2.4];
  s.forEach((c, i) => close(c.at, expected[i]));
});

test('typeSchedule does not pause after other characters', () => {
  const s = typeSchedule('a-b:c', 0, opts);
  close(s[4].at, 0.4);
});

test('typeSchedule uses DIALOGUE by default', () => {
  const s = typeSchedule('ab', 0.5);
  close(s[1].at - s[0].at, 1 / DIALOGUE.charsPerSecond);
});

test('typedCount counts the characters revealed by t', () => {
  const s = typeSchedule('abc', 1, opts);
  assert.equal(typedCount(s, 0.99), 0);
  assert.equal(typedCount(s, 1), 1);
  assert.equal(typedCount(s, 1.15), 2);
  assert.equal(typedCount(s, 9), 3);
});

test('typingEnd is the reveal time of the last character', () => {
  close(typingEnd(typeSchedule('abc', 1, opts)), 1.2);
  close(typingEnd([]), 0);
});

test('sceneSchedule starts at the scene startSeconds, else DIALOGUE.startSeconds', () => {
  close(sceneSchedule({line: 'hi', startSeconds: 2})[0].at, 2);
  close(sceneSchedule({line: 'hi'})[0].at, DIALOGUE.startSeconds);
  assert.equal(DIALOGUE.startSeconds, 0.5);
});

test('every scene finishes typing at least minTailSeconds before it ends', () => {
  assert.equal(DIALOGUE.minTailSeconds, 1.5);
  for (const scene of SCENES) {
    const end = typingEnd(sceneSchedule(scene));
    assert.ok(end <= scene.targetSeconds - DIALOGUE.minTailSeconds, `${scene.id}: typing ends at ${end} of ${scene.targetSeconds}`);
  }
});

test('boxOpacity fades in over fadeInSeconds before typing starts', () => {
  close(boxOpacity(0.2, 0.5, 7), 0);
  close(boxOpacity(0.3, 0.5, 7), 0);
  close(boxOpacity(0.4, 0.5, 7), 0.5);
  close(boxOpacity(0.5, 0.5, 7), 1);
  close(boxOpacity(3, 0.5, 7), 1);
});

test('boxOpacity fades out over the last fadeOutSeconds of the scene', () => {
  close(boxOpacity(6.7, 0.5, 7), 1);
  close(boxOpacity(6.85, 0.5, 7), 0.5);
  close(boxOpacity(7, 0.5, 7), 0);
});

test('the dialogue box lives in the bottom band, below y=860', () => {
  const height = DIALOGUE_BOX.paddingY * 2 + DIALOGUE_BOX.fontSize * DIALOGUE_BOX.lineHeight + DIALOGUE_BOX.border * 2;
  const top = 1080 - DIALOGUE_BOX.bottom - height;
  assert.ok(top >= 860, `top ${top}`);
  assert.ok(1080 - DIALOGUE_BOX.bottom <= 1040);
  assert.ok(DIALOGUE_BOX.fontSize >= 44 && DIALOGUE_BOX.fontSize <= 52);
  assert.equal(DIALOGUE_BOX.left * 2 + DIALOGUE_BOX.width, 1920);
});

test('every line fits on one line inside the box (conservative width estimate)', () => {
  const inner = DIALOGUE_BOX.width - 2 * DIALOGUE_BOX.paddingX - 2 * DIALOGUE_BOX.border;
  for (const scene of SCENES) {
    const w = estimatedWidth(scene.line, DIALOGUE_BOX.fontSize);
    assert.ok(w <= inner, `${scene.id}: ~${w}px > ${inner}px`);
  }
});

test('estimatedWidth is a generous 0.6 em per character', () => {
  close(estimatedWidth('abcde', 50), 150);
});
