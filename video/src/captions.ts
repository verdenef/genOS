import type {Word} from './timing';

export type CaptionWindow = {leadSeconds: number; tailSeconds: number};

const splitWords = (caption: string): string[] => caption.split(/\s+/).filter(Boolean);

/** Evenly spaced word timings over `durationSeconds` from `startSeconds`. */
export function fallbackWords(caption: string, startSeconds: number, durationSeconds: number): Word[] {
  const tokens = splitWords(caption);
  const step = durationSeconds / tokens.length;
  return tokens.map((text, i) => ({text, start: startSeconds + i * step, end: startSeconds + (i + 1) * step}));
}

/** Caption lines: break after sentence punctuation, a colon or a dash, or at `maxWords`. */
export function chunkWords(words: Word[], maxWords: number): Word[][] {
  const chunks: Word[][] = [];
  let current: Word[] = [];
  for (const word of words) {
    current.push(word);
    if (current.length >= maxWords || /[.!?:—]$/.test(word.text)) {
      chunks.push(current);
      current = [];
    }
  }
  if (current.length > 0) chunks.push(current);
  return chunks;
}

/** The caption line on screen at `t` seconds and the index of its current word, or null. */
export function activeChunk(chunks: Word[][], t: number, holdSeconds = 0.6): {chunk: Word[]; index: number} | null {
  for (let i = chunks.length - 1; i >= 0; i--) {
    const chunk = chunks[i];
    if (t < chunk[0].start) continue;
    const last = chunk[chunk.length - 1];
    if (i === chunks.length - 1 && t > last.end + holdSeconds) return null;
    let index = 0;
    chunk.forEach((word, j) => {
      if (word.start <= t) index = j;
    });
    return {chunk, index};
  }
  return null;
}

/** A scene's caption words in scene seconds: pinned to `wordTimes` when given, else spread over the caption window. */
export function sceneWords(
  scene: {caption: string; targetSeconds: number; wordTimes?: number[]},
  window: CaptionWindow,
): Word[] {
  const {caption, targetSeconds, wordTimes} = scene;
  if (!wordTimes) return fallbackWords(caption, window.leadSeconds, targetSeconds - window.leadSeconds - window.tailSeconds);
  const tokens = splitWords(caption);
  if (wordTimes.length !== tokens.length) {
    throw new Error(`wordTimes has ${wordTimes.length} entries but the caption has ${tokens.length} words: ${caption}`);
  }
  const lastStart = wordTimes[wordTimes.length - 1];
  const lastEnd = Math.max(lastStart, Math.min(lastStart + 0.6, targetSeconds - window.tailSeconds));
  return tokens.map((text, i) => ({text, start: wordTimes[i], end: i + 1 < wordTimes.length ? wordTimes[i + 1] : lastEnd}));
}
