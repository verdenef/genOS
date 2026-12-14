import {Easing, interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';

/** Seconds since the start of the enclosing Sequence. */
export const useT = (): {t: number; fps: number} => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  return {t: frame / fps, fps};
};

/** 0 → 1 between `at` and `at + dur` seconds, eased out, clamped. */
export const ease = (t: number, at: number, dur = 0.4): number =>
  interpolate(t, [at, at + dur], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: Easing.out(Easing.cubic),
  });

/** Spring from 0 toward 1 starting at `at` seconds (may overshoot slightly). */
export const pop = (t: number, at: number, fps: number): number =>
  t < at ? 0 : spring({frame: Math.round((t - at) * fps), fps, config: {damping: 12, stiffness: 180}});

/** The prefix of `text` typed so far at `cps` characters per second, starting at `at`. */
export const typed = (text: string, t: number, at: number, cps = 22): string =>
  text.slice(0, Math.max(0, Math.floor((t - at) * cps)));
