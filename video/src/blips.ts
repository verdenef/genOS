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
  for (const word of words) {
    if (cues.some((cue) => Math.abs(cue.atSeconds - word.start) <= opts.skipNearCueSeconds + 1e-9)) continue;
    let variant = hashText(word.text) % opts.variants;
    const previous = blips[blips.length - 1];
    if (previous && opts.variants > 1 && variant === previous.variant) variant = (variant + 1) % opts.variants;
    blips.push({atSeconds: word.start, variant});
  }
  return blips;
}
