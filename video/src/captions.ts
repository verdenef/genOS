import type {Word} from './timing';

/** Evenly spaced word timings, used to preview captions before narration is voiced. */
export function fallbackWords(narration: string, startSeconds: number, durationSeconds: number): Word[] {
  const tokens = narration.split(/\s+/).filter(Boolean);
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
