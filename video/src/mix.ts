export const MUSIC = {base: 0.28, fadeInFrames: 15, fadeOutFrames: 60};

/** Music volume at `frame`: base level, faded in at the start and out to exactly 0 on the last frame (`totalFrames - 1`). */
export function musicVolume(frame: number, totalFrames: number): number {
  const fadeIn = Math.min(1, Math.max(0, frame) / MUSIC.fadeInFrames);
  const remaining = totalFrames - 1 - frame;
  const fadeOut = Math.min(1, Math.max(0, remaining) / MUSIC.fadeOutFrames);
  return MUSIC.base * fadeIn * fadeOut;
}

/** Beat effects (whoosh, pop, tick) play at this volume; dialogue blips (BLIP.volume) sit below it. */
export const CUE_VOLUME = 0.5;
