export type SceneId =
  | 'hook'
  | 'reveal'
  | 'digest'
  | 'kickoff'
  | 'stack'
  | 'build'
  | 'shutdown'
  | 'handoff'
  | 'shield'
  | 'anywhere'
  | 'cta';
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
    targetSeconds: 8,
    sfx: [
      {atSeconds: 4.0, name: 'pop'},
      {atSeconds: 4.6, name: 'pop'},
      {atSeconds: 5.2, name: 'pop'},
    ],
  },
  {
    id: 'reveal',
    line: 'genOS gives your project a brain.',
    targetSeconds: 8,
    sfx: [
      {atSeconds: 0.2, name: 'whoosh'},
      {atSeconds: 2.0, name: 'pop'},
      {atSeconds: 4.5, name: 'tick'},
    ],
  },
  {
    id: 'digest',
    line: 'Existing repo? kickoff digest maps every system.',
    targetSeconds: 11,
    sfx: [
      {atSeconds: 0.4, name: 'whoosh'},
      {atSeconds: 2.6, name: 'tick'},
      {atSeconds: 3.2, name: 'tick'},
      {atSeconds: 3.8, name: 'tick'},
      {atSeconds: 6.4, name: 'pop'},
    ],
  },
  {
    id: 'kickoff',
    line: 'Type kickoff. It reads the brain and plans.',
    targetSeconds: 11,
    sfx: [{atSeconds: 6.0, name: 'whoosh'}],
  },
  {
    id: 'stack',
    line: 'Personas, AST call graphs, and senior restraint.',
    targetSeconds: 15,
    sfx: [
      {atSeconds: 1.0, name: 'tick'},
      {atSeconds: 3.6, name: 'tick'},
      {atSeconds: 6.2, name: 'tick'},
      {atSeconds: 8.4, name: 'whoosh'},
      {atSeconds: 9.4, name: 'pop'},
    ],
  },
  {
    id: 'build',
    line: 'Tiered subagents build, test, and audit each task.',
    targetSeconds: 14,
    sfx: [
      {atSeconds: 1.5, name: 'tick'},
      {atSeconds: 2.9, name: 'tick'},
      {atSeconds: 4.3, name: 'tick'},
      {atSeconds: 5.7, name: 'tick'},
      {atSeconds: 6.2, name: 'whoosh'},
      {atSeconds: 7.4, name: 'pop'},
    ],
  },
  {
    id: 'shutdown',
    line: 'Type shutdown. Sanity Gate saves clean state.',
    targetSeconds: 10,
    sfx: [{atSeconds: 5.0, name: 'pop'}],
  },
  {
    id: 'handoff',
    line: 'Switch agents or harnesses. Same brain, zero loss.',
    targetSeconds: 16,
    startSeconds: 2.8,
    sfx: [
      {atSeconds: 0.0, name: 'whoosh'},
      {atSeconds: 2.15, name: 'whoosh'},
      {atSeconds: 7.0, name: 'whoosh'},
      {atSeconds: 11.4, name: 'pop'},
    ],
  },
  {
    id: 'shield',
    line: 'Upgrade anytime. Your brain stays 100% shielded.',
    targetSeconds: 12,
    sfx: [
      {atSeconds: 1.2, name: 'whoosh'},
      {atSeconds: 3.8, name: 'tick'},
      {atSeconds: 6.8, name: 'pop'},
    ],
  },
  {
    id: 'anywhere',
    line: 'Any agent that reads your repo. 7 stack profiles.',
    targetSeconds: 12,
    sfx: [
      {atSeconds: 1.5, name: 'pop'},
      {atSeconds: 4.0, name: 'tick'},
      {atSeconds: 5.2, name: 'tick'},
    ],
  },
  {
    id: 'cta',
    line: 'One command. Root or sidecar. Never start at zero.',
    targetSeconds: 9,
    sfx: [
      {atSeconds: 2.4, name: 'pop'},
      {atSeconds: 3.4, name: 'whoosh'},
    ],
  },
];
