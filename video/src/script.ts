export type SceneId = 'hook' | 'reveal' | 'kickoff' | 'build' | 'shutdown' | 'handoff' | 'anywhere' | 'cta';
export type SfxName = 'whoosh' | 'pop' | 'tick';
export type SfxCue = {atSeconds: number; name: SfxName};
/** `wordTimes` (seconds into the scene, one per caption word) pins words to beats; without it words spread over the caption window. */
export type Scene = {id: SceneId; caption: string; targetSeconds: number; sfx: SfxCue[]; wordTimes?: number[]};

/** Dialogue blips: `style` picks the timbre rendered by `npm run sfx` (soft, chip, warm, pluck, chirp, game); one blip per caption word, quiet under the visuals. */
export const BLIP = {style: 'game', volume: 0.35, variants: 4, skipNearCueSeconds: 0.12} as const;

/** Captions start `leadSeconds` into a scene and finish `tailSeconds` before its end. */
export const CAPTION_WINDOW = {leadSeconds: 0.4, tailSeconds: 0.8};

export const SCENES: Scene[] = [
  {
    id: 'hook',
    caption: 'Your AI coding agent forgets everything. Every. Single. Session.',
    targetSeconds: 7,
    wordTimes: [0.6, 1.0, 1.4, 1.8, 2.2, 2.6, 4.0, 4.6, 5.2],
    sfx: [
      {atSeconds: 4.0, name: 'pop'},
      {atSeconds: 4.6, name: 'pop'},
      {atSeconds: 5.2, name: 'pop'},
    ],
  },
  {
    id: 'reveal',
    caption: 'genOS gives your project a brain: plain files in your repo that every agent reads first.',
    targetSeconds: 7,
    sfx: [
      {atSeconds: 0.2, name: 'whoosh'},
      {atSeconds: 2.0, name: 'pop'},
    ],
  },
  {
    id: 'kickoff',
    caption: 'Type kickoff. It reads the brain, finds where you are, and plans the next step, test-first.',
    targetSeconds: 12,
    sfx: [{atSeconds: 6.0, name: 'whoosh'}],
  },
  {
    id: 'build',
    caption: 'You approve. It builds, tests, and checks off the plan.',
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
    caption: "Type shutdown. It saves exactly where it stopped, and checks nothing's lost.",
    targetSeconds: 10,
    sfx: [{atSeconds: 5.0, name: 'pop'}],
  },
  {
    id: 'handoff',
    caption: 'Next day. New IDE. New model. Type kickoff, and it picks up right where you left off.',
    targetSeconds: 14,
    sfx: [
      {atSeconds: 0.0, name: 'whoosh'},
      {atSeconds: 1.5, name: 'whoosh'},
    ],
  },
  {
    id: 'anywhere',
    caption:
      'Claude Code, Cursor, Antigravity, Codex — or any agent that can read your repo. No server. No database. Just files.',
    targetSeconds: 8,
    sfx: [{atSeconds: 1.5, name: 'pop'}],
  },
  {
    id: 'cta',
    caption: 'One command. Your AI never starts from zero again. genOS.',
    targetSeconds: 7,
    sfx: [
      {atSeconds: 2.4, name: 'pop'},
      {atSeconds: 3.4, name: 'whoosh'},
    ],
  },
];
