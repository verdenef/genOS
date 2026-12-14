import {DIALOGUE} from './script.ts';

/** One character of a dialogue line and the scene second it appears. */
export type TypedChar = {char: string; at: number};
export type TypeOptions = {charsPerSecond: number; pauseAfterPunctuation: number};

const PAUSE_AFTER = /[.,?]/;

/** Per-character reveal times: one character every 1/charsPerSecond from `startSeconds`, with a short pause after `.`, `,` and `?`. */
export function typeSchedule(line: string, startSeconds: number, opts: TypeOptions = DIALOGUE): TypedChar[] {
  const step = 1 / opts.charsPerSecond;
  const chars = Array.from(line);
  let at = startSeconds;
  return chars.map((char, i) => {
    if (i > 0) at += step + (PAUSE_AFTER.test(chars[i - 1]) ? opts.pauseAfterPunctuation : 0);
    return {char, at};
  });
}

/** A scene's typing schedule, from its own `startSeconds` or DIALOGUE.startSeconds. */
export const sceneSchedule = (scene: {line: string; startSeconds?: number}): TypedChar[] =>
  typeSchedule(scene.line, scene.startSeconds ?? DIALOGUE.startSeconds);

/** How many characters are on screen at `t` seconds. */
export const typedCount = (schedule: TypedChar[], t: number): number => schedule.filter((c) => c.at <= t + 1e-9).length;

/** When the last character appears (0 for an empty line). */
export const typingEnd = (schedule: TypedChar[]): number => (schedule.length ? schedule[schedule.length - 1].at : 0);

const clamp01 = (x: number): number => Math.min(1, Math.max(0, x));

/** Box opacity: fades in over fadeInSeconds ending when typing starts, and out over the scene's last fadeOutSeconds. */
export function boxOpacity(
  t: number,
  startSeconds: number,
  sceneSeconds: number,
  opts: {fadeInSeconds: number; fadeOutSeconds: number} = DIALOGUE,
): number {
  const fadeIn = clamp01((t - (startSeconds - opts.fadeInSeconds)) / opts.fadeInSeconds);
  const fadeOut = clamp01((sceneSeconds - t) / opts.fadeOutSeconds);
  return Math.min(fadeIn, fadeOut);
}

/** Dialogue box layout in video pixels (1920×1080): a full-width-centred panel in the bottom band. */
export const DIALOGUE_BOX = {
  left: 160,
  width: 1600,
  bottom: 44,
  paddingX: 56,
  paddingY: 30,
  border: 1,
  radius: 22,
  fontSize: 48,
  lineHeight: 1.3,
} as const;

/** A deliberately generous width estimate for one line of Inter at `fontSize` px (0.6 em per character). */
export const estimatedWidth = (line: string, fontSize: number): number => Array.from(line).length * 0.6 * fontSize;
