export type SceneId = 'hook' | 'reveal' | 'kickoff' | 'build' | 'shutdown' | 'handoff' | 'anywhere' | 'cta';
export type SfxName = 'whoosh' | 'pop' | 'tick';
export type SfxCue = {atSeconds: number; name: SfxName};
export type Scene = {id: SceneId; narration: string; targetSeconds: number; sfx: SfxCue[]};

/** ElevenLabs voice_settings sent with every scene. Changing them re-voices every scene. */
export const VOICE_SETTINGS = {
  stability: 0.45,
  similarity_boost: 0.75,
  style: 0.3,
  use_speaker_boost: true,
  speed: 1.05,
};

/** Dialogue-blip settings. `style` picks the timbre rendered by `npm run sfx` (soft, chip, warm, pluck, chirp). */
export const BLIP = {style: 'soft'} as const;

/** Silence before and after each scene's narration clip. */
export const PADDING = {leadSeconds: 0.4, tailSeconds: 0.8};

export const SCENES: Scene[] = [
  {
    id: 'hook',
    narration: 'Your AI coding agent forgets everything. Every. Single. Session.',
    targetSeconds: 7,
    sfx: [
      {atSeconds: 4.0, name: 'pop'},
      {atSeconds: 4.6, name: 'pop'},
      {atSeconds: 5.2, name: 'pop'},
    ],
  },
  {
    id: 'reveal',
    narration: 'genOS gives your project a brain: plain files in your repo that every agent reads first.',
    targetSeconds: 7,
    sfx: [
      {atSeconds: 0.2, name: 'whoosh'},
      {atSeconds: 2.0, name: 'pop'},
    ],
  },
  {
    id: 'kickoff',
    narration: 'Type kickoff. It reads the brain, finds where you are, and plans the next step, test-first.',
    targetSeconds: 12,
    sfx: [{atSeconds: 6.0, name: 'whoosh'}],
  },
  {
    id: 'build',
    narration: 'You approve. It builds, tests, and checks off the plan.',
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
    narration: "Type shutdown. It saves exactly where it stopped, and checks nothing's lost.",
    targetSeconds: 10,
    sfx: [{atSeconds: 5.0, name: 'pop'}],
  },
  {
    id: 'handoff',
    narration: 'Next day. New IDE. New model. Type kickoff, and it picks up right where you left off.',
    targetSeconds: 14,
    sfx: [
      {atSeconds: 0.0, name: 'whoosh'},
      {atSeconds: 1.5, name: 'whoosh'},
    ],
  },
  {
    id: 'anywhere',
    narration:
      'Claude Code, Cursor, Antigravity, Codex — or any agent that can read your repo. No server. No database. Just files.',
    targetSeconds: 8,
    sfx: [{atSeconds: 1.5, name: 'pop'}],
  },
  {
    id: 'cta',
    narration: 'One command. Your AI never starts from zero again. genOS.',
    targetSeconds: 7,
    sfx: [
      {atSeconds: 2.4, name: 'pop'},
      {atSeconds: 3.4, name: 'whoosh'},
    ],
  },
];
