import type {TypedChar} from './dialogue.ts';
import {BLIP, DIALOGUE} from './script.ts';

export type Blip = {atSeconds: number; variant: number};
export type BlipOptions = {blipEvery: number; variants: number; skipNearCueSeconds: number};

const DEFAULTS: BlipOptions = {blipEvery: DIALOGUE.blipEvery, variants: BLIP.variants, skipNearCueSeconds: BLIP.skipNearCueSeconds};

/** A stable hash (FNV-1a), so the same character at the same place always picks the same pitch. */
const hashText = (text: string): number => {
  let h = 0x811c9dc5;
  for (let i = 0; i < text.length; i++) h = Math.imul(h ^ text.charCodeAt(i), 0x01000193);
  return h >>> 0;
};

/** A hash-picked variant that never repeats the previous one and never extends an a,b,a,b run into a,b,a,b,a. */
function variedVariant(previous: number[], hash: number, variants: number): number {
  let variant = hash % variants;
  const at = (back: number) => previous[previous.length - back];
  const [p1, p2, p3, p4] = [at(1), at(2), at(3), at(4)];
  const clashes = (v: number) => v === p1 || (p4 !== undefined && p4 === p2 && p3 === p1 && v === p2);
  if (variants > 1 && clashes(variant)) {
    variant = (variant + 1 + ((hash >>> 8) % (variants - 1))) % variants;
    for (let k = 0; k < variants && clashes(variant); k++) variant = (variant + 1) % variants;
  }
  return variant;
}

const isLetterOrDigit = (char: string): boolean => /[\p{L}\p{N}]/u.test(char);

/**
 * Typing blips: one on every `blipEvery`-th letter or digit as it appears (spaces and punctuation never blip
 * and are not counted), except within `skipNearCueSeconds` of a beat cue. Nothing plays after the last character.
 */
export function typedBlips(schedule: TypedChar[], cues: {atSeconds: number}[], opts: BlipOptions = DEFAULTS): Blip[] {
  const blips: Blip[] = [];
  let letters = 0;
  for (const [index, {char, at}] of schedule.entries()) {
    if (!isLetterOrDigit(char)) continue;
    if (letters++ % opts.blipEvery !== 0) continue;
    if (cues.some((cue) => Math.abs(cue.atSeconds - at) <= opts.skipNearCueSeconds + 1e-9)) continue;
    const variant = variedVariant(
      blips.map((b) => b.variant),
      hashText(`${index}:${char}`),
      opts.variants,
    );
    blips.push({atSeconds: at, variant});
  }
  return blips;
}
