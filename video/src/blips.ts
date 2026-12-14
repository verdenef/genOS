import {BLIP} from './script.ts';
import type {Word} from './timing.ts';

export type Blip = {atSeconds: number; variant: number};
export type BlipOptions = {variants: number; skipNearCueSeconds: number};

/** A stable hash of a word (FNV-1a), so the same word always picks the same pitch. */
const hashText = (text: string): number => {
  let h = 0x811c9dc5;
  for (let i = 0; i < text.length; i++) h = Math.imul(h ^ text.charCodeAt(i), 0x01000193);
  return h >>> 0;
};

/** One blip per word start, except words within `skipNearCueSeconds` of a beat cue; never the same variant twice in a row. */
export function blipSchedule(words: Word[], cues: {atSeconds: number}[], opts: BlipOptions = BLIP): Blip[] {
  const blips: Blip[] = [];
  for (const [index, word] of words.entries()) {
    if (cues.some((cue) => Math.abs(cue.atSeconds - word.start) <= opts.skipNearCueSeconds + 1e-9)) continue;
    if (!/[\p{L}\p{N}]/u.test(word.text)) continue;
    const hash = hashText(`${index}:${word.text}`);
    let variant = hash % opts.variants;
    const at = (back: number) => blips[blips.length - back]?.variant;
    const [p1, p2, p3, p4] = [at(1), at(2), at(3), at(4)];
    // Never repeat the previous variant, and never extend an a,b,a,b run into a,b,a,b,a.
    const clashes = (v: number) => v === p1 || (p4 !== undefined && p4 === p2 && p3 === p1 && v === p2);
    if (opts.variants > 1 && clashes(variant)) {
      variant = (variant + 1 + ((hash >>> 8) % (opts.variants - 1))) % opts.variants;
      for (let k = 0; k < opts.variants && clashes(variant); k++) variant = (variant + 1) % opts.variants;
    }
    blips.push({atSeconds: word.start, variant});
  }
  return blips;
}
