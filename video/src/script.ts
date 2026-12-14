export type SceneId = 'hook' | 'reveal' | 'kickoff' | 'build' | 'shutdown' | 'handoff' | 'anywhere' | 'cta';
export type SfxName = 'whoosh' | 'pop' | 'tick';
export type SfxCue = {atSeconds: number; name: SfxName};
/** `line` is the scene's dialogue, typed into the dialogue box from `startSeconds` (default DIALOGUE.startSeconds). */
export type Scene = {id: SceneId; line: string; targetSeconds: number; sfx: SfxCue[]; startSeconds?: number};

/** Dialogue blips: `style` picks the timbre rendered by `npm run sfx` (soft, chip, warm, pluck, chirp, game); quiet under the visuals. */
export const BLIP = {style: 'game', volume: 0.3, variants: 4, skipNearCueSeconds: 0.12} as const;

/**
 * Typewriter dialogue: characters appear at `charsPerSecond`, with a short pause after `.`, `,` and `?`;
 * every `blipEvery`-th letter or digit blips. Typing ends at least `minTailSeconds` before its scene does.
 * The box fades in `fadeInSeconds` before typing starts and out over the scene's last `fadeOutSeconds`.
 */
export const DIALOGUE = {
  charsPerSecond: 30,
  blipEvery: 3,
  pauseAfterPunctuation: 0.12,
  startSeconds: 0.5,
  minTailSeconds: 1.5,
  fadeInSeconds: 0.2,
  fadeOutSeconds: 0.3,
} as const;

export const SCENES: Scene[] = [
  {
    id: 'hook',
    line: 'Your AI forgets everything.',
    targetSeconds: 7,
    sfx: [
      {atSeconds: 4.0, name: 'pop'},
      {atSeconds: 4.6, name: 'pop'},
      {atSeconds: 5.2, name: 'pop'},
    ],
  },
  {
    id: 'reveal',
    line: 'genOS gives your project a brain.',
    targetSeconds: 7,
    sfx: [
      {atSeconds: 0.2, name: 'whoosh'},
      {atSeconds: 2.0, name: 'pop'},
    ],
  },
  {
    id: 'kickoff',
    line: 'Type kickoff. It reads the brain and plans.',
    targetSeconds: 12,
    sfx: [{atSeconds: 6.0, name: 'whoosh'}],
  },
  {
    id: 'build',
    line: 'You approve. It builds and tests.',
    targetSeconds: 10,
    sfx: [
      {atSeconds: 1.0, name: 'tick'},
      {atSeconds: 2.0, name: 'tick'},
      {atSeconds: 3.0, name: 'tick'},
      {atSeconds: 4.2, name: 'pop'},
    ],
  },
  {
    id: 'shutdown',
    line: 'Type shutdown. It saves where it stopped.',
    targetSeconds: 10,
    sfx: [{atSeconds: 5.0, name: 'pop'}],
  },
  {
    id: 'handoff',
    line: 'Next day. New IDE. It picks up where you left off.',
    targetSeconds: 14,
    sfx: [
      {atSeconds: 0.0, name: 'whoosh'},
      {atSeconds: 1.5, name: 'whoosh'},
    ],
  },
  {
    id: 'anywhere',
    line: 'Any agent that reads your repo. Just files.',
    targetSeconds: 8,
    sfx: [{atSeconds: 1.5, name: 'pop'}],
  },
  {
    id: 'cta',
    line: 'One command. Never start from zero again.',
    targetSeconds: 7,
    sfx: [
      {atSeconds: 2.4, name: 'pop'},
      {atSeconds: 3.4, name: 'whoosh'},
    ],
  },
];
