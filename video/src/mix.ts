export type FrameWindow = {start: number; end: number};

export const MUSIC = {base: 0.28, ducked: 0.1, rampFrames: 8, fadeOutFrames: 60};

/** Music volume at `frame`: ducked under narration windows, faded out at the end. */
export function musicVolume(frame: number, voice: FrameWindow[], totalFrames: number): number {
  let distance = Infinity;
  for (const w of voice) {
    if (frame >= w.start && frame <= w.end) distance = 0;
    else distance = Math.min(distance, frame < w.start ? w.start - frame : frame - w.end);
  }
  const duck = distance >= MUSIC.rampFrames ? 0 : 1 - distance / MUSIC.rampFrames;
  let volume = MUSIC.base - (MUSIC.base - MUSIC.ducked) * duck;
  const remaining = totalFrames - frame;
  if (remaining < MUSIC.fadeOutFrames) volume *= Math.max(0, remaining) / MUSIC.fadeOutFrames;
  return volume;
}
