# M7 genOS Showcase Video Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a ~75 s 16:9 motion-graphics video that shows a new user the genOS kickoff → shutdown → handoff loop, rendered from code in `video/`, plus a README thumbnail hero.

**Architecture:** A self-contained Remotion 4 project in root `video/`. `src/script.ts` is the only home of narration; a Node script voices each scene with ElevenLabs (text-to-speech with timestamps) into a committed cache, and the cache's durations and word timings drive scene lengths and word-by-word captions. Pure timing, caption and mix logic lives in small TypeScript modules tested with `node --test`; scenes are React components built from a few shared parts.

**Tech Stack:** Remotion 4.0.549 (`remotion`, `@remotion/cli`, `@remotion/google-fonts`), React 19.3.1, TypeScript 5.9.3, Node 24 (built-in test runner and TypeScript type stripping), ElevenLabs REST API.

**Spec:** `docs/superpowers/specs/2026-12-14-genos-showcase-video-design.md` · **Decision:** DEC-021 · **System:** `brain/systems/Showcase.md`

## Global Constraints

- All new code lives under `video/`. No file outside `video/` changes until Task 10, except `brain/` checkpoints.
- Video: 1920×1080, 30 fps, total length 60–90 s. Thumbnail: 1280×720.
- `video/src/script.ts` is the only home of narration text, voice settings, padding, and sound-effect cues. No other file restates narration.
- The ElevenLabs key comes only from `ELEVENLABS_API_KEY` in the environment. Never write it to a file, log line, manifest, or commit. Never echo it.
- ElevenLabs endpoint: `POST https://api.elevenlabs.io/v1/text-to-speech/{voice_id}/with-timestamps?output_format=mp3_44100_128`, header `xi-api-key`, body `{text, model_id, voice_settings}`, response `{audio_base64, alignment: {characters, character_start_times_seconds, character_end_times_seconds}, normalized_alignment}`. Default model `eleven_multilingual_v2`.
- Committed: source, `package-lock.json`, `public/voice/` (clips and `manifest.json`), `video/thumbnail.png`. Never committed: `node_modules/`, `out/`, `public/music.mp3`, `public/sfx/`, any MP4.
- Files that `node --test` loads (`src/timing.ts`, `src/captions.ts`, `src/mix.ts`, `src/script.ts`, their tests) use only erasable TypeScript (no `enum`, no `namespace`, no parameter properties) and import local modules only with `import type` or an explicit `.ts` extension.
- Remotion audio component: `Html5Audio` from `remotion`.
- Fonts: Inter (display, captions) and JetBrains Mono (terminal, files) via `@remotion/google-fonts`.
- Motion: no element flashes (opacity or color toggling) faster than three times per second.
- Content accuracy: tool windows are generic frames with a text title, never a product's interface or logo. The "any agent" line stays "any agent that can read your repo". Commands and files shown: `kickoff`, `shutdown`, `uvx genos-cli init`, `00_PROJECT.md`, `20_PROGRESS.yaml`, `30_DECISIONS.md`, `50_ROADMAP.md`.
- Shell: commands below are written for Git Bash on Windows, run from the repository root `D:\GameOS` unless a step says `cd video`.

---

### Task 1: Scaffold the Remotion project

**Files:**
- Create: `video/package.json`, `video/tsconfig.json`, `video/remotion.config.ts`, `video/.gitignore`
- Create: `video/src/index.ts`, `video/src/Root.tsx` (temporary; replaced in Task 7), `video/src/theme.ts`, `video/src/anim.ts`
- Create: `video/public/voice/manifest.json`

**Interfaces:**
- Produces: `theme` (colors, `sans`, `mono` font families), `FPS`, `WIDTH`, `HEIGHT` from `src/theme.ts`; `useT(): {t: number; fps: number}`, `ease(t, at, dur?)`, `pop(t, at, fps)`, `typed(text, t, at, cps?)` from `src/anim.ts`; the empty manifest file.

- [x] **Step 1: Write `video/package.json`**

```json
{
  "name": "genos-showcase-video",
  "private": true,
  "type": "module",
  "scripts": {
    "dev": "remotion studio",
    "voice": "node scripts/voice.mjs",
    "test": "node --test scripts/voice-lib.test.mjs src/timing.test.ts src/captions.test.ts src/mix.test.ts",
    "typecheck": "tsc --noEmit",
    "render": "remotion render GenosShowcase out/genos.mp4 --codec=h264 --crf=18",
    "thumbnail": "remotion still Thumbnail thumbnail.png",
    "stills": "node scripts/stills.mjs"
  },
  "dependencies": {
    "@remotion/cli": "4.0.549",
    "@remotion/google-fonts": "4.0.549",
    "react": "19.3.1",
    "react-dom": "19.3.1",
    "remotion": "4.0.549"
  },
  "devDependencies": {
    "@types/node": "^24.0.0",
    "@types/react": "19.3.3",
    "typescript": "5.9.3"
  }
}
```

- [x] **Step 2: Write `video/tsconfig.json`**

```json
{
  "compilerOptions": {
    "target": "ES2022",
    "module": "ESNext",
    "moduleResolution": "bundler",
    "lib": ["DOM", "ES2023"],
    "jsx": "react-jsx",
    "strict": true,
    "noEmit": true,
    "allowImportingTsExtensions": true,
    "resolveJsonModule": true,
    "skipLibCheck": true,
    "types": ["node"]
  },
  "include": ["src"]
}
```

- [x] **Step 3: Write `video/remotion.config.ts`**

```ts
import {Config} from '@remotion/cli/config';

Config.setVideoImageFormat('jpeg');
Config.setOverwriteOutput(true);
```

- [x] **Step 4: Write `video/.gitignore`**

```
node_modules/
out/
public/music.mp3
public/sfx/
```

- [x] **Step 5: Write `video/public/voice/manifest.json`**

```json
{
  "voiceId": null,
  "modelId": null,
  "scenes": {}
}
```

- [x] **Step 6: Write `video/src/theme.ts`**

```ts
import {loadFont as loadInter} from '@remotion/google-fonts/Inter';
import {loadFont as loadMono} from '@remotion/google-fonts/JetBrainsMono';

const inter = loadInter('normal', {weights: ['400', '600', '800'], subsets: ['latin']});
const mono = loadMono('normal', {weights: ['400', '700'], subsets: ['latin']});

export const FPS = 30;
export const WIDTH = 1920;
export const HEIGHT = 1080;

export const theme = {
  bg: '#0b1020',
  panel: '#121a2e',
  panelBorder: '#24304d',
  text: '#e6ebf5',
  muted: '#8a96b3',
  blue: '#2563eb',
  blueSoft: '#60a5fa',
  teal: '#14b8a6',
  tealSoft: '#5eead4',
  green: '#22c55e',
  red: '#f87171',
  sans: inter.fontFamily,
  mono: mono.fontFamily,
};
```

- [x] **Step 7: Write `video/src/anim.ts`**

```ts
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
```

- [x] **Step 8: Write `video/src/index.ts` and a temporary `video/src/Root.tsx`**

`video/src/index.ts`:

```ts
import {registerRoot} from 'remotion';
import {Root} from './Root';

registerRoot(Root);
```

`video/src/Root.tsx` (replaced in Task 7):

```tsx
import {AbsoluteFill, Composition} from 'remotion';
import {FPS, HEIGHT, WIDTH, theme} from './theme';

const Blank = () => <AbsoluteFill style={{background: theme.bg}} />;

export const Root = () => (
  <Composition id="GenosShowcase" component={Blank} fps={FPS} width={WIDTH} height={HEIGHT} durationInFrames={FPS} />
);
```

- [x] **Step 9: Install and verify**

Run: `cd video && npm install`
Expected: completes; `video/package-lock.json` is created.

Run: `cd video && npm run typecheck`
Expected: exit 0, no output.

Run: `cd video && npx remotion compositions`
Expected: a line listing `GenosShowcase` with `30` fps, `1920x1080`, `30` frames.

- [x] **Step 10: Commit**

```bash
git add video/package.json video/package-lock.json video/tsconfig.json video/remotion.config.ts video/.gitignore video/public/voice/manifest.json video/src
git commit -m "feat(video): scaffold Remotion project for the M7 showcase"
```

---

### Task 2: Voice library (pure helpers, test-first)

**Files:**
- Create: `video/scripts/voice-lib.mjs`
- Test: `video/scripts/voice-lib.test.mjs`

**Interfaces:**
- Produces:
  - `sceneHash({narration: string, voiceId: string, modelId: string, voiceSettings: object}): string` (12 hex chars)
  - `alignmentToWords(alignment): {text: string, start: number, end: number}[]`
  - `clipDuration(alignment): number` (seconds)
  - `staleSceneIds(scenes: {id, narration}[], manifest: {voiceId, modelId, scenes}, voiceSettings): string[]`

- [x] **Step 1: Write the failing tests** in `video/scripts/voice-lib.test.mjs`

```js
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {alignmentToWords, clipDuration, sceneHash, staleSceneIds} from './voice-lib.mjs';

const settings = {stability: 0.45, similarity_boost: 0.75, style: 0.3, use_speaker_boost: true, speed: 1.05};
const base = {narration: 'Hello there.', voiceId: 'v1', modelId: 'm1', voiceSettings: settings};

test('sceneHash is stable and 12 hex chars', () => {
  assert.equal(sceneHash(base), sceneHash({...base}));
  assert.match(sceneHash(base), /^[0-9a-f]{12}$/);
});

test('sceneHash changes with narration, voice, model and settings', () => {
  const h = sceneHash(base);
  assert.notEqual(sceneHash({...base, narration: 'Hello.'}), h);
  assert.notEqual(sceneHash({...base, voiceId: 'v2'}), h);
  assert.notEqual(sceneHash({...base, modelId: 'm2'}), h);
  assert.notEqual(sceneHash({...base, voiceSettings: {...settings, speed: 1}}), h);
});

const alignment = {
  characters: ['H', 'i', ' ', 't', 'h', 'e', 'r', 'e', '.'],
  character_start_times_seconds: [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8],
  character_end_times_seconds: [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9],
};

test('alignmentToWords groups characters into words with start and end times', () => {
  assert.deepEqual(alignmentToWords(alignment), [
    {text: 'Hi', start: 0, end: 0.2},
    {text: 'there.', start: 0.3, end: 0.9},
  ]);
});

test('clipDuration is the last character end time', () => {
  assert.equal(clipDuration(alignment), 0.9);
  assert.equal(clipDuration({characters: [], character_start_times_seconds: [], character_end_times_seconds: []}), 0);
});

test('staleSceneIds flags missing, changed, and unvoiced scenes', () => {
  const scenes = [
    {id: 'a', narration: 'One.'},
    {id: 'b', narration: 'Two.'},
    {id: 'c', narration: 'Three.'},
  ];
  const hashOf = (narration) => sceneHash({narration, voiceId: 'v1', modelId: 'm1', voiceSettings: settings});
  const manifest = {
    voiceId: 'v1',
    modelId: 'm1',
    scenes: {
      a: {hash: hashOf('One.'), file: 'voice/a.mp3', durationSeconds: 1, words: []},
      b: {hash: hashOf('Old two.'), file: 'voice/b.mp3', durationSeconds: 1, words: []},
    },
  };
  assert.deepEqual(staleSceneIds(scenes, manifest, settings), ['b', 'c']);
  assert.deepEqual(staleSceneIds(scenes, {voiceId: null, modelId: null, scenes: {}}, settings), ['a', 'b', 'c']);
});
```

- [x] **Step 2: Run the tests to verify they fail**

Run: `cd video && node --test scripts/voice-lib.test.mjs`
Expected: FAIL with `Cannot find module` for `./voice-lib.mjs`.

- [x] **Step 3: Write `video/scripts/voice-lib.mjs`**

```js
import {createHash} from 'node:crypto';

/** Cache key for one scene's clip: changes when anything that changes the audio changes. */
export function sceneHash({narration, voiceId, modelId, voiceSettings}) {
  return createHash('sha256')
    .update(JSON.stringify([narration, voiceId, modelId, voiceSettings]))
    .digest('hex')
    .slice(0, 12);
}

/** ElevenLabs character alignment → words split on whitespace, with clip-relative seconds. */
export function alignmentToWords(alignment) {
  const {characters, character_start_times_seconds: starts, character_end_times_seconds: ends} = alignment;
  const words = [];
  let current = null;
  characters.forEach((ch, i) => {
    if (/\s/.test(ch)) {
      if (current) words.push(current);
      current = null;
      return;
    }
    if (!current) current = {text: '', start: starts[i], end: ends[i]};
    current.text += ch;
    current.end = ends[i];
  });
  if (current) words.push(current);
  return words;
}

/** Length of the voiced clip in seconds. */
export function clipDuration(alignment) {
  return alignment.character_end_times_seconds.at(-1) ?? 0;
}

/** Ids of scenes whose cached clip is missing or no longer matches the script. */
export function staleSceneIds(scenes, manifest, voiceSettings) {
  return scenes
    .filter((scene) => {
      const entry = manifest.scenes[scene.id];
      if (!entry || !manifest.voiceId) return true;
      const hash = sceneHash({
        narration: scene.narration,
        voiceId: manifest.voiceId,
        modelId: manifest.modelId,
        voiceSettings,
      });
      return entry.hash !== hash;
    })
    .map((scene) => scene.id);
}
```

- [x] **Step 4: Run the tests to verify they pass**

Run: `cd video && node --test scripts/voice-lib.test.mjs`
Expected: `pass 5`, `fail 0`.

- [x] **Step 5: Commit**

```bash
git add video/scripts/voice-lib.mjs video/scripts/voice-lib.test.mjs
git commit -m "feat(video): voice cache helpers (hash, alignment, staleness)"
```

---

### Task 3: Narration script and voice CLI

**Files:**
- Create: `video/src/script.ts`
- Create: `video/scripts/voice.mjs`

**Interfaces:**
- Consumes: `sceneHash`, `alignmentToWords`, `clipDuration`, `staleSceneIds` from `scripts/voice-lib.mjs` (Task 2).
- Produces (from `src/script.ts`): `type SceneId`, `type SfxName = 'whoosh' | 'pop' | 'tick'`, `type SfxCue = {atSeconds: number; name: SfxName}`, `type Scene = {id: SceneId; narration: string; targetSeconds: number; sfx: SfxCue[]}`, `SCENES: Scene[]`, `VOICE_SETTINGS`, `PADDING: {leadSeconds: number; tailSeconds: number}`.
- Produces (manifest written by `voice.mjs`): `{voiceId: string | null, modelId: string | null, scenes: Record<SceneId, {hash: string; file: string; durationSeconds: number; words: {text, start, end}[]}>}`, where `file` is relative to `video/public/` (e.g. `voice/hook-0123456789ab.mp3`).

- [x] **Step 1: Write `video/src/script.ts`** (the only home of narration)

```ts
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
```

- [x] **Step 2: Write `video/scripts/voice.mjs`**

```js
import {access, mkdir, readdir, readFile, unlink, writeFile} from 'node:fs/promises';
import {PADDING, SCENES, VOICE_SETTINGS} from '../src/script.ts';
import {alignmentToWords, clipDuration, sceneHash, staleSceneIds} from './voice-lib.mjs';

const publicDir = new URL('../public/', import.meta.url);
const voiceDir = new URL('voice/', publicDir);
const manifestUrl = new URL('manifest.json', voiceDir);
const exists = (url) => access(url).then(() => true, () => false);

async function loadManifest() {
  try {
    return JSON.parse(await readFile(manifestUrl, 'utf8'));
  } catch (error) {
    if (error.code === 'ENOENT') return {voiceId: null, modelId: null, scenes: {}};
    throw error;
  }
}

const saveManifest = (manifest) => writeFile(manifestUrl, JSON.stringify(manifest, null, 2) + '\n');

async function check() {
  const manifest = await loadManifest();
  const stale = staleSceneIds(SCENES, manifest, VOICE_SETTINGS);
  for (const scene of SCENES) {
    const entry = manifest.scenes[scene.id];
    if (entry && !stale.includes(scene.id) && !(await exists(new URL(entry.file, publicDir)))) stale.push(scene.id);
  }
  if (stale.length > 0) {
    console.error(`Voice cache out of date for: ${stale.join(', ')}. Run: npm run voice`);
    process.exit(1);
  }
  const total = SCENES.reduce(
    (sum, s) => sum + Math.max(s.targetSeconds, PADDING.leadSeconds + manifest.scenes[s.id].durationSeconds + PADDING.tailSeconds),
    0,
  );
  console.log(`Voice cache OK: ${SCENES.length} scenes, about ${total.toFixed(1)} s of video.`);
}

async function generate() {
  const key = process.env.ELEVENLABS_API_KEY;
  const voiceId = process.env.ELEVENLABS_VOICE_ID;
  const modelId = process.env.ELEVENLABS_MODEL_ID || 'eleven_multilingual_v2';
  if (!key || !voiceId) {
    console.error('Set ELEVENLABS_API_KEY and ELEVENLABS_VOICE_ID in the environment first.');
    process.exit(1);
  }

  let manifest = await loadManifest();
  if (manifest.voiceId !== voiceId || manifest.modelId !== modelId) manifest = {voiceId, modelId, scenes: {}};
  for (const id of Object.keys(manifest.scenes)) {
    if (!SCENES.some((s) => s.id === id)) delete manifest.scenes[id];
  }
  await mkdir(voiceDir, {recursive: true});

  const stale = staleSceneIds(SCENES, manifest, VOICE_SETTINGS);
  for (const scene of SCENES.filter((s) => stale.includes(s.id))) {
    const hash = sceneHash({narration: scene.narration, voiceId, modelId, voiceSettings: VOICE_SETTINGS});
    const response = await fetch(
      `https://api.elevenlabs.io/v1/text-to-speech/${voiceId}/with-timestamps?output_format=mp3_44100_128`,
      {
        method: 'POST',
        headers: {'xi-api-key': key, 'Content-Type': 'application/json'},
        body: JSON.stringify({text: scene.narration, model_id: modelId, voice_settings: VOICE_SETTINGS}),
      },
    );
    if (!response.ok) {
      console.error(`ElevenLabs returned ${response.status} for scene "${scene.id}": ${await response.text()}`);
      process.exit(1);
    }
    const body = await response.json();
    const alignment = body.alignment ?? body.normalized_alignment;
    if (!alignment) {
      console.error(`ElevenLabs returned no alignment for scene "${scene.id}".`);
      process.exit(1);
    }
    const file = `voice/${scene.id}-${hash}.mp3`;
    await writeFile(new URL(file, publicDir), Buffer.from(body.audio_base64, 'base64'));
    manifest.scenes[scene.id] = {hash, file, durationSeconds: clipDuration(alignment), words: alignmentToWords(alignment)};
    await saveManifest(manifest);
    console.log(`voiced ${scene.id}: ${manifest.scenes[scene.id].durationSeconds.toFixed(1)} s`);
  }

  await saveManifest(manifest);
  const keep = new Set(Object.values(manifest.scenes).map((entry) => entry.file.split('/').pop()));
  for (const name of await readdir(voiceDir)) {
    if (name.endsWith('.mp3') && !keep.has(name)) await unlink(new URL(name, voiceDir));
  }
  console.log(stale.length > 0 ? `Voice cache updated (${stale.length} scene(s)).` : 'Voice cache already up to date.');
}

if (process.argv.includes('--check')) await check();
else await generate();
```

- [x] **Step 3: Verify the check mode against the empty cache**

Run: `cd video && npm run voice -- --check; echo "exit=$?"`
Expected: `Voice cache out of date for: hook, reveal, kickoff, build, shutdown, handoff, anywhere, cta. Run: npm run voice` and `exit=1`.

- [x] **Step 4: Verify generation refuses to run without credentials**

Run: `cd video && env -u ELEVENLABS_API_KEY -u ELEVENLABS_VOICE_ID npm run voice; echo "exit=$?"`
Expected: `Set ELEVENLABS_API_KEY and ELEVENLABS_VOICE_ID in the environment first.` and `exit=1`. No network call, no file written (`git status --short video/public` shows nothing).

- [x] **Step 5: Typecheck and commit**

Run: `cd video && npm run typecheck`
Expected: exit 0.

```bash
git add video/src/script.ts video/scripts/voice.mjs
git commit -m "feat(video): narration script and ElevenLabs voice cache CLI"
```

---

### Task 4: Timing, captions, and audio-mix logic (test-first)

**Files:**
- Create: `video/src/timing.ts`, `video/src/captions.ts`, `video/src/mix.ts`
- Test: `video/src/timing.test.ts`, `video/src/captions.test.ts`, `video/src/mix.test.ts`

**Interfaces:**
- Produces (`src/timing.ts`): `type Word = {text: string; start: number; end: number}`, `type VoiceEntry = {hash: string; file: string; durationSeconds: number; words: Word[]}`, `type Manifest = {voiceId: string | null; modelId: string | null; scenes: Record<string, VoiceEntry>}`, `type Padding = {leadSeconds: number; tailSeconds: number}`, `type SceneSlot = {id: string; from: number; durationInFrames: number}`, `sceneFrames(targetSeconds, entry, fps, pad): number`, `layoutScenes(scenes: {id: string; targetSeconds: number}[], manifest, fps, pad): SceneSlot[]`.
- Produces (`src/captions.ts`): `fallbackWords(narration, startSeconds, durationSeconds): Word[]`, `chunkWords(words, maxWords): Word[][]`, `activeChunk(chunks, t, holdSeconds = 0.6): {chunk: Word[]; index: number} | null`.
- Produces (`src/mix.ts`): `type FrameWindow = {start: number; end: number}`, `MUSIC = {base: 0.28, ducked: 0.1, rampFrames: 8, fadeOutFrames: 60}`, `musicVolume(frame, voice: FrameWindow[], totalFrames): number`.

- [x] **Step 1: Write the failing tests**

`video/src/timing.test.ts`:

```ts
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {layoutScenes, sceneFrames, type Manifest} from './timing.ts';

const pad = {leadSeconds: 0.4, tailSeconds: 0.8};
const entry = (durationSeconds: number) => ({hash: 'h', file: 'voice/x.mp3', durationSeconds, words: []});

test('sceneFrames uses the target length when the scene is not voiced', () => {
  assert.equal(sceneFrames(7, undefined, 30, pad), 210);
});

test('sceneFrames grows to fit a longer voice clip plus padding', () => {
  assert.equal(sceneFrames(7, entry(7.5), 30, pad), 261);
});

test('sceneFrames keeps the target when the voice clip is shorter', () => {
  assert.equal(sceneFrames(7, entry(3), 30, pad), 210);
});

test('layoutScenes places scenes back to back', () => {
  const manifest: Manifest = {voiceId: 'v', modelId: 'm', scenes: {b: entry(9.8)}};
  const slots = layoutScenes(
    [
      {id: 'a', targetSeconds: 2},
      {id: 'b', targetSeconds: 3},
      {id: 'c', targetSeconds: 1},
    ],
    manifest,
    30,
    pad,
  );
  assert.deepEqual(slots, [
    {id: 'a', from: 0, durationInFrames: 60},
    {id: 'b', from: 60, durationInFrames: 330},
    {id: 'c', from: 390, durationInFrames: 30},
  ]);
});
```

`video/src/captions.test.ts`:

```ts
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {activeChunk, chunkWords, fallbackWords} from './captions.ts';

const words = fallbackWords('One two three. Four five six seven eight nine', 0, 9);

test('fallbackWords spaces words evenly over the duration', () => {
  assert.equal(words.length, 9);
  assert.deepEqual(words[0], {text: 'One', start: 0, end: 1});
  assert.deepEqual(words[8], {text: 'nine', start: 8, end: 9});
  assert.deepEqual(fallbackWords('a b', 2, 1)[1], {text: 'b', start: 2.5, end: 3});
});

test('chunkWords breaks after sentence punctuation or at the size limit', () => {
  const chunks = chunkWords(words, 4).map((chunk) => chunk.map((w) => w.text));
  assert.deepEqual(chunks, [
    ['One', 'two', 'three.'],
    ['Four', 'five', 'six', 'seven'],
    ['eight', 'nine'],
  ]);
});

test('activeChunk finds the chunk and current word at a time', () => {
  const chunks = chunkWords(words, 4);
  assert.equal(activeChunk(chunks, -0.5), null);
  assert.deepEqual(
    (({chunk, index}) => [chunk[0].text, index])(activeChunk(chunks, 1.2)!),
    ['One', 1],
  );
  assert.deepEqual(
    (({chunk, index}) => [chunk[0].text, index])(activeChunk(chunks, 3.5)!),
    ['Four', 0],
  );
  assert.deepEqual(
    (({chunk, index}) => [chunk[0].text, index])(activeChunk(chunks, 9.5)!),
    ['eight', 1],
  );
  assert.equal(activeChunk(chunks, 9.7), null);
});
```

`video/src/mix.test.ts`:

```ts
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {MUSIC, musicVolume} from './mix.ts';

const close = (actual: number, expected: number) => assert.ok(Math.abs(actual - expected) < 1e-9, `${actual} != ${expected}`);
const voice = [{start: 100, end: 200}];

test('music plays at base volume far from narration', () => {
  close(musicVolume(10, voice, 1000), MUSIC.base);
});

test('music ducks while narration plays', () => {
  close(musicVolume(150, voice, 1000), MUSIC.ducked);
});

test('music ramps between base and ducked near narration', () => {
  close(musicVolume(96, voice, 1000), (MUSIC.base + MUSIC.ducked) / 2);
  close(musicVolume(204, voice, 1000), (MUSIC.base + MUSIC.ducked) / 2);
});

test('music fades out over the last frames', () => {
  close(musicVolume(970, voice, 1000), MUSIC.base / 2);
  close(musicVolume(1000, voice, 1000), 0);
});
```

- [x] **Step 2: Run the tests to verify they fail**

Run: `cd video && node --test src/timing.test.ts src/captions.test.ts src/mix.test.ts`
Expected: FAIL with `Cannot find module` for `./timing.ts`, `./captions.ts`, `./mix.ts`.

- [x] **Step 3: Write `video/src/timing.ts`**

```ts
export type Word = {text: string; start: number; end: number};
export type VoiceEntry = {hash: string; file: string; durationSeconds: number; words: Word[]};
export type Manifest = {voiceId: string | null; modelId: string | null; scenes: Record<string, VoiceEntry>};
export type Padding = {leadSeconds: number; tailSeconds: number};
export type SceneSlot = {id: string; from: number; durationInFrames: number};

/** A scene lasts its target length, or longer if its voice clip plus padding needs it. */
export function sceneFrames(targetSeconds: number, entry: VoiceEntry | undefined, fps: number, pad: Padding): number {
  const voiced = entry ? pad.leadSeconds + entry.durationSeconds + pad.tailSeconds : 0;
  return Math.ceil(Math.max(targetSeconds, voiced) * fps - 1e-6);
}

/** Scenes back to back, in order. */
export function layoutScenes(
  scenes: {id: string; targetSeconds: number}[],
  manifest: Manifest,
  fps: number,
  pad: Padding,
): SceneSlot[] {
  let from = 0;
  return scenes.map((scene) => {
    const durationInFrames = sceneFrames(scene.targetSeconds, manifest.scenes[scene.id], fps, pad);
    const slot = {id: scene.id, from, durationInFrames};
    from += durationInFrames;
    return slot;
  });
}
```

- [x] **Step 4: Write `video/src/captions.ts`**

```ts
import type {Word} from './timing';

/** Evenly spaced word timings, used to preview captions before narration is voiced. */
export function fallbackWords(narration: string, startSeconds: number, durationSeconds: number): Word[] {
  const tokens = narration.split(/\s+/).filter(Boolean);
  const step = durationSeconds / tokens.length;
  return tokens.map((text, i) => ({text, start: startSeconds + i * step, end: startSeconds + (i + 1) * step}));
}

/** Caption lines: break after sentence punctuation, a colon or a dash, or at `maxWords`. */
export function chunkWords(words: Word[], maxWords: number): Word[][] {
  const chunks: Word[][] = [];
  let current: Word[] = [];
  for (const word of words) {
    current.push(word);
    if (current.length >= maxWords || /[.!?:—]$/.test(word.text)) {
      chunks.push(current);
      current = [];
    }
  }
  if (current.length > 0) chunks.push(current);
  return chunks;
}

/** The caption line on screen at `t` seconds and the index of its current word, or null. */
export function activeChunk(chunks: Word[][], t: number, holdSeconds = 0.6): {chunk: Word[]; index: number} | null {
  for (let i = chunks.length - 1; i >= 0; i--) {
    const chunk = chunks[i];
    if (t < chunk[0].start) continue;
    const last = chunk[chunk.length - 1];
    if (i === chunks.length - 1 && t > last.end + holdSeconds) return null;
    let index = 0;
    chunk.forEach((word, j) => {
      if (word.start <= t) index = j;
    });
    return {chunk, index};
  }
  return null;
}
```

- [x] **Step 5: Write `video/src/mix.ts`**

```ts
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
```

- [x] **Step 6: Run all tests to verify they pass**

Run: `cd video && npm test`
Expected: `fail 0`; every test from Tasks 2 and 4 passes (`pass 16`).

Run: `cd video && npm run typecheck`
Expected: exit 0.

- [x] **Step 7: Commit**

```bash
git add video/src/timing.ts video/src/captions.ts video/src/mix.ts video/src/timing.test.ts video/src/captions.test.ts video/src/mix.test.ts
git commit -m "feat(video): scene timing, caption chunking, and music ducking"
```

---

### Task 5: Shared visual components

**Files:**
- Create: `video/src/components/Window.tsx`, `Terminal.tsx`, `BrainPanel.tsx`, `Beam.tsx`, `PlanCard.tsx`, `Stamp.tsx`, `Wordmark.tsx`, `Caption.tsx`, `SceneShell.tsx` (all under `video/src/components/`)

**Interfaces:**
- Consumes: `theme` (Task 1), `useT`, `ease`, `pop`, `typed` (Task 1), `chunkWords`, `activeChunk` (Task 4), `type Word` (Task 4).
- Produces:
  - `Window: FC<{title: string; x: number; y: number; w: number; h: number; highlight?: number; children?: ReactNode}>`
  - `type TermLine = {at: number; text: string; kind: 'cmd' | 'out' | 'ok'}`; `Terminal: FC<{title: string; lines: TermLine[]; x: number; y: number; w: number; h: number; highlight?: number}>`
  - `BRAIN_FILES` (the four file names); `type Glow = {file: number; from: number; to: number; mode: 'read' | 'write'}`; `brainRow(i, x, y): {x: number; y: number}` (left-edge center of row `i`); `BrainPanel: FC<{x: number; y: number; w: number; glows?: Glow[]; appearAt?: number}>`
  - `Beam: FC<{from: {x: number; y: number}; to: {x: number; y: number}; at: number; dur?: number; color?: string}>`
  - `PlanCard: FC<{x: number; y: number; w: number; tasks: string[]; at: number; ticks: number[]}>`
  - `Stamp: FC<{text: string; at: number; x: number; y: number}>`
  - `Wordmark: FC<{at: number; size: number; x: number; y: number}>` (`x`, `y` = center)
  - `Caption: FC<{words: Word[]}>`
  - `SceneShell: FC<{children: ReactNode}>`

- [x] **Step 1: Write `video/src/components/Window.tsx`**

```tsx
import type {FC, ReactNode} from 'react';
import {theme} from '../theme';

/** A generic app window: dark panel, three neutral dots, centered text title. No product chrome. */
export const Window: FC<{title: string; x: number; y: number; w: number; h: number; highlight?: number; children?: ReactNode}> = ({
  title,
  x,
  y,
  w,
  h,
  highlight = 0,
  children,
}) => (
  <div
    style={{
      position: 'absolute',
      left: x,
      top: y,
      width: w,
      height: h,
      background: theme.panel,
      border: `2px solid ${highlight > 0 ? theme.blueSoft : theme.panelBorder}`,
      borderRadius: 18,
      overflow: 'hidden',
      boxShadow: `0 30px 80px rgba(0,0,0,0.45), 0 0 ${40 * highlight}px rgba(96,165,250,${0.5 * highlight})`,
    }}
  >
    <div style={{height: 52, display: 'flex', alignItems: 'center', padding: '0 20px', borderBottom: `1px solid ${theme.panelBorder}`}}>
      <div style={{display: 'flex', gap: 10}}>
        {[0, 1, 2].map((i) => (
          <div key={i} style={{width: 14, height: 14, borderRadius: 7, background: '#3a4566'}} />
        ))}
      </div>
      <div style={{flex: 1, textAlign: 'center', marginRight: 62, fontFamily: theme.sans, fontSize: 22, color: theme.muted}}>{title}</div>
    </div>
    <div style={{padding: 28}}>{children}</div>
  </div>
);
```

- [x] **Step 2: Write `video/src/components/Terminal.tsx`**

```tsx
import type {FC} from 'react';
import {ease, typed, useT} from '../anim';
import {theme} from '../theme';
import {Window} from './Window';

export type TermLine = {at: number; text: string; kind: 'cmd' | 'out' | 'ok'};

/** A Window whose body shows commands typing out and output lines fading in. */
export const Terminal: FC<{title: string; lines: TermLine[]; x: number; y: number; w: number; h: number; highlight?: number}> = ({
  title,
  lines,
  ...frame
}) => {
  const {t} = useT();
  return (
    <Window title={title} {...frame}>
      <div style={{fontFamily: theme.mono, fontSize: 30, lineHeight: 1.6, color: theme.text}}>
        {lines
          .filter((line) => t >= line.at)
          .map((line, i) => {
            if (line.kind === 'cmd') {
              const shown = typed(line.text, t, line.at);
              const typing = shown.length < line.text.length;
              return (
                <div key={i}>
                  <span style={{color: theme.blueSoft}}>{'> '}</span>
                  {shown}
                  {typing ? <span style={{color: theme.blueSoft}}>▍</span> : null}
                </div>
              );
            }
            return (
              <div key={i} style={{opacity: ease(t, line.at, 0.3), color: line.kind === 'ok' ? theme.green : theme.muted}}>
                {line.kind === 'ok' ? '✓ ' : ''}
                {line.text}
              </div>
            );
          })}
      </div>
    </Window>
  );
};
```

- [x] **Step 3: Write `video/src/components/BrainPanel.tsx`**

```tsx
import type {FC} from 'react';
import {ease, pop, useT} from '../anim';
import {theme} from '../theme';

export const BRAIN_FILES = ['00_PROJECT.md', '20_PROGRESS.yaml', '30_DECISIONS.md', '50_ROADMAP.md'] as const;

export type Glow = {file: number; from: number; to: number; mode: 'read' | 'write'};

const ROW_TOP = 90;
const ROW_STEP = 84;
const ROW_HEIGHT = 68;

/** Left-edge center of row `i` for a panel placed at (x, y): where beams attach. */
export const brainRow = (i: number, x: number, y: number) => ({x, y: y + ROW_TOP + i * ROW_STEP + ROW_HEIGHT / 2});

/** The brain/ folder: four file rows that glow when read (soft teal) or written (solid teal). */
export const BrainPanel: FC<{x: number; y: number; w: number; glows?: Glow[]; appearAt?: number}> = ({x, y, w, glows = [], appearAt}) => {
  const {t, fps} = useT();
  return (
    <div style={{position: 'absolute', left: x, top: y, width: w}}>
      <div style={{height: ROW_TOP, fontFamily: theme.sans, fontSize: 40, fontWeight: 800, color: theme.tealSoft}}>brain/</div>
      {BRAIN_FILES.map((name, i) => {
        const glow = glows.find((g) => g.file === i && t >= g.from && t <= g.to + 0.4);
        const level = glow ? Math.min(ease(t, glow.from, 0.15), 1 - ease(t, glow.to, 0.4)) : 0;
        const write = glow?.mode === 'write';
        const enter = appearAt === undefined ? 1 : Math.min(1, pop(t, appearAt + i * 0.25, fps));
        return (
          <div
            key={name}
            style={{
              position: 'absolute',
              top: ROW_TOP + i * ROW_STEP,
              width: w,
              height: ROW_HEIGHT,
              display: 'flex',
              alignItems: 'center',
              padding: '0 24px',
              borderRadius: 12,
              fontFamily: theme.mono,
              fontSize: 28,
              color: level > 0.5 ? theme.text : theme.muted,
              border: `2px solid ${level > 0 ? (write ? theme.teal : theme.tealSoft) : theme.panelBorder}`,
              background: write ? `rgba(20,184,166,${0.35 * level})` : `rgba(94,234,212,${0.12 * level})`,
              boxShadow: `0 0 ${30 * level}px rgba(20,184,166,${0.45 * level})`,
              opacity: enter,
              transform: `translateY(${(1 - enter) * 40}px)`,
            }}
          >
            {name}
          </div>
        );
      })}
    </div>
  );
};
```

- [x] **Step 4: Write `video/src/components/Beam.tsx`**

```tsx
import type {FC} from 'react';
import {AbsoluteFill} from 'remotion';
import {ease, useT} from '../anim';
import {theme} from '../theme';

type Point = {x: number; y: number};
const lerp = (a: Point, b: Point, p: number): Point => ({x: a.x + (b.x - a.x) * p, y: a.y + (b.y - a.y) * p});

/** A dot with a short trail travelling from `from` to `to` between `at` and `at + dur`. */
export const Beam: FC<{from: Point; to: Point; at: number; dur?: number; color?: string}> = ({from, to, at, dur = 0.5, color = theme.tealSoft}) => {
  const {t} = useT();
  const p = ease(t, at, dur);
  if (t < at || p >= 1) return null;
  const head = lerp(from, to, p);
  const tail = lerp(from, to, Math.max(0, p - 0.25));
  return (
    <AbsoluteFill>
      <svg width="100%" height="100%" viewBox="0 0 1920 1080">
        <line x1={tail.x} y1={tail.y} x2={head.x} y2={head.y} stroke={color} strokeWidth={5} strokeLinecap="round" opacity={0.6} />
        <circle cx={head.x} cy={head.y} r={9} fill={color} />
      </svg>
    </AbsoluteFill>
  );
};
```

- [x] **Step 5: Write `video/src/components/PlanCard.tsx`**

```tsx
import type {FC} from 'react';
import {ease, pop, useT} from '../anim';
import {theme} from '../theme';

/** A plan file card that slides in at `at`; task i is checked from `ticks[i]` seconds (use Infinity for never). */
export const PlanCard: FC<{x: number; y: number; w: number; tasks: string[]; at: number; ticks: number[]}> = ({x, y, w, tasks, at, ticks}) => {
  const {t, fps} = useT();
  const enter = ease(t, at, 0.5);
  return (
    <div
      style={{
        position: 'absolute',
        left: x,
        top: y,
        width: w,
        padding: '26px 32px',
        background: theme.panel,
        border: `2px solid ${theme.panelBorder}`,
        borderRadius: 18,
        boxShadow: '0 30px 80px rgba(0,0,0,0.5)',
        opacity: enter,
        transform: `translateX(${(1 - enter) * 120}px)`,
      }}
    >
      <div style={{fontFamily: theme.mono, fontSize: 24, color: theme.muted, marginBottom: 18}}>docs/plans/m2-auth.md</div>
      {tasks.map((task, i) => {
        const checked = pop(t, ticks[i] ?? Infinity, fps);
        return (
          <div key={task} style={{display: 'flex', alignItems: 'center', gap: 18, height: 58, fontFamily: theme.sans, fontSize: 32, color: theme.text}}>
            <div
              style={{
                width: 34,
                height: 34,
                borderRadius: 8,
                border: `3px solid ${checked > 0 ? theme.green : theme.muted}`,
                background: checked > 0 ? theme.green : 'transparent',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                color: theme.bg,
                fontSize: 26,
                fontWeight: 800,
              }}
            >
              <span style={{transform: `scale(${checked})`}}>✓</span>
            </div>
            <span style={{color: checked > 0.5 ? theme.muted : theme.text}}>{task}</span>
          </div>
        );
      })}
    </div>
  );
};
```

- [x] **Step 6: Write `video/src/components/Stamp.tsx` and `Wordmark.tsx`**

`video/src/components/Stamp.tsx`:

```tsx
import type {FC} from 'react';
import {interpolate} from 'remotion';
import {pop, useT} from '../anim';
import {theme} from '../theme';

/** A rubber-stamp badge that lands at `at` (scales down from 2.2× with a slight tilt). */
export const Stamp: FC<{text: string; at: number; x: number; y: number}> = ({text, at, x, y}) => {
  const {t, fps} = useT();
  const s = pop(t, at, fps);
  if (s <= 0) return null;
  return (
    <div
      style={{
        position: 'absolute',
        left: x,
        top: y,
        padding: '14px 34px',
        border: `6px solid ${theme.green}`,
        borderRadius: 16,
        color: theme.green,
        fontFamily: theme.sans,
        fontSize: 60,
        fontWeight: 800,
        opacity: Math.min(1, s * 2),
        transform: `scale(${interpolate(s, [0, 1], [2.2, 1])}) rotate(-8deg)`,
      }}
    >
      {text}
    </div>
  );
};
```

`video/src/components/Wordmark.tsx`:

```tsx
import type {FC} from 'react';
import {interpolate} from 'remotion';
import {pop, useT} from '../anim';
import {theme} from '../theme';

/** The "genOS" wordmark, centered on (x, y), springing in at `at`. */
export const Wordmark: FC<{at: number; size: number; x: number; y: number}> = ({at, size, x, y}) => {
  const {t, fps} = useT();
  const s = pop(t, at, fps);
  return (
    <div
      style={{
        position: 'absolute',
        left: x,
        top: y,
        transform: `translate(-50%, -50%) scale(${interpolate(s, [0, 1], [0.6, 1])})`,
        opacity: Math.min(1, s * 1.5),
        fontFamily: theme.sans,
        fontSize: size,
        fontWeight: 800,
        letterSpacing: '-0.03em',
        whiteSpace: 'nowrap',
      }}
    >
      <span style={{color: theme.text}}>gen</span>
      <span style={{color: theme.blue}}>OS</span>
    </div>
  );
};
```

- [x] **Step 7: Write `video/src/components/Caption.tsx` and `SceneShell.tsx`**

`video/src/components/Caption.tsx`:

```tsx
import type {FC} from 'react';
import {useT} from '../anim';
import {activeChunk, chunkWords} from '../captions';
import {theme} from '../theme';
import type {Word} from '../timing';

/** Burned-in caption line at the bottom; the current word is highlighted. */
export const Caption: FC<{words: Word[]}> = ({words}) => {
  const {t} = useT();
  const active = activeChunk(chunkWords(words, 6), t);
  if (!active) return null;
  return (
    <div style={{position: 'absolute', left: 0, right: 0, bottom: 64, textAlign: 'center'}}>
      <div
        style={{
          display: 'inline-block',
          padding: '14px 28px',
          borderRadius: 16,
          background: 'rgba(11,16,32,0.78)',
          fontFamily: theme.sans,
          fontSize: 54,
          fontWeight: 800,
          lineHeight: 1.25,
        }}
      >
        {active.chunk.map((word, i) => (
          <span
            key={`${word.start}-${word.text}`}
            style={{
              marginRight: i < active.chunk.length - 1 ? 16 : 0,
              padding: '0 8px',
              borderRadius: 10,
              color: i === active.index ? theme.bg : i < active.index ? theme.text : theme.muted,
              background: i === active.index ? theme.tealSoft : 'transparent',
            }}
          >
            {word.text}
          </span>
        ))}
      </div>
    </div>
  );
};
```

`video/src/components/SceneShell.tsx`:

```tsx
import type {FC, ReactNode} from 'react';
import {AbsoluteFill} from 'remotion';
import {ease, useT} from '../anim';

/** Every scene fades and settles in over its first quarter second. */
export const SceneShell: FC<{children: ReactNode}> = ({children}) => {
  const {t} = useT();
  const p = ease(t, 0, 0.25);
  return <AbsoluteFill style={{opacity: p, transform: `scale(${1.02 - 0.02 * p})`}}>{children}</AbsoluteFill>;
};
```

- [x] **Step 8: Typecheck**

Run: `cd video && npm run typecheck`
Expected: exit 0.

- [x] **Step 9: Commit**

```bash
git add video/src/components
git commit -m "feat(video): shared components (window, terminal, brain panel, captions)"
```

---

### Task 6: Scenes 1–4 (hook, reveal, kickoff, build)

**Files:**
- Create: `video/src/scenes/Hook.tsx`, `Reveal.tsx`, `Kickoff.tsx`, `Build.tsx` (under `video/src/scenes/`)

**Interfaces:**
- Consumes: components and helpers from Tasks 1 and 5.
- Produces: `Hook`, `Reveal`, `Kickoff`, `Build`, each `FC` with no props. All timings are seconds from the scene start; content stays above y = 860 (captions sit below).

- [x] **Step 1: Write `video/src/scenes/Hook.tsx`**

```tsx
import type {FC} from 'react';
import {AbsoluteFill, interpolate} from 'remotion';
import {ease, pop, typed, useT} from '../anim';
import {theme} from '../theme';

const SLAM = ['Every.', 'Single.', 'Session.'];

export const Hook: FC = () => {
  const {t, fps} = useT();
  const glitching = t > 3.0 && t < 3.8;
  const jitter = glitching ? Math.sin(t * 90) * 14 : 0;
  const reply = ease(t, 1.6, 0.3) * (1 - ease(t, 3.6, 0.25));
  return (
    <AbsoluteFill style={{fontFamily: theme.sans}}>
      <div
        style={{
          position: 'absolute',
          right: 260,
          top: 170,
          padding: '22px 34px',
          borderRadius: 28,
          background: theme.blue,
          color: '#ffffff',
          fontSize: 46,
          fontWeight: 600,
          opacity: ease(t, 0.2, 0.2),
        }}
      >
        {typed('Where were we?', t, 0.3, 18)}
      </div>
      <div
        style={{
          position: 'absolute',
          left: 260,
          top: 330,
          maxWidth: 1000,
          padding: '22px 34px',
          borderRadius: 28,
          background: theme.panel,
          border: `2px solid ${theme.panelBorder}`,
          color: theme.text,
          fontSize: 42,
          opacity: reply,
          transform: `translateX(${jitter}px)`,
          textShadow: glitching ? `4px 0 ${theme.red}, -4px 0 ${theme.blueSoft}` : 'none',
        }}
      >
        I don't have context from previous sessions.
      </div>
      <div style={{position: 'absolute', top: 560, left: 0, right: 0, display: 'flex', justifyContent: 'center', gap: 48}}>
        {SLAM.map((word, i) => {
          const s = pop(t, 4.0 + i * 0.6, fps);
          return (
            <div
              key={word}
              style={{
                fontSize: 130,
                fontWeight: 800,
                color: i === SLAM.length - 1 ? theme.blueSoft : theme.text,
                opacity: Math.min(1, s * 1.5),
                transform: `scale(${interpolate(s, [0, 1], [1.8, 1])})`,
              }}
            >
              {word}
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};
```

- [x] **Step 2: Write `video/src/scenes/Reveal.tsx`**

```tsx
import type {FC} from 'react';
import {AbsoluteFill} from 'remotion';
import {BrainPanel} from '../components/BrainPanel';
import {Wordmark} from '../components/Wordmark';

export const Reveal: FC = () => (
  <AbsoluteFill>
    <Wordmark at={0.2} size={200} x={960} y={250} />
    <BrainPanel x={675} y={430} w={570} appearAt={2.0} />
  </AbsoluteFill>
);
```

- [x] **Step 3: Write `video/src/scenes/Kickoff.tsx`**

```tsx
import type {FC} from 'react';
import {AbsoluteFill} from 'remotion';
import {Beam} from '../components/Beam';
import {BrainPanel, brainRow, type Glow} from '../components/BrainPanel';
import {PlanCard} from '../components/PlanCard';
import {Terminal} from '../components/Terminal';

const BRAIN = {x: 1240, y: 160};
const TERMINAL_PORT = {x: 1110, y: 320};
export const PLAN_TASKS = ['Write failing auth test', 'Implement login', 'Refactor session store', 'Wire logout'];

const reads: Glow[] = [0, 1, 2, 3].map((file) => ({file, from: 1.8 + file * 0.5, to: 2.7 + file * 0.5, mode: 'read'}));

export const Kickoff: FC = () => (
  <AbsoluteFill>
    <Terminal
      title="Claude Code"
      x={110}
      y={120}
      w={1000}
      h={640}
      lines={[
        {at: 0.5, text: 'kickoff', kind: 'cmd'},
        {at: 1.5, text: 'Reading brain/…', kind: 'out'},
        {at: 4.2, text: 'Active milestone: M2 · Auth flow', kind: 'out'},
        {at: 5.0, text: 'Plan saved: docs/plans/m2-auth.md', kind: 'ok'},
      ]}
    />
    <BrainPanel x={BRAIN.x} y={BRAIN.y} w={570} glows={reads} />
    {reads.map((g) => (
      <Beam key={g.file} from={brainRow(g.file, BRAIN.x, BRAIN.y)} to={TERMINAL_PORT} at={g.from} />
    ))}
    <PlanCard x={560} y={470} w={620} tasks={PLAN_TASKS} at={6.0} ticks={[Infinity, Infinity, Infinity, Infinity]} />
  </AbsoluteFill>
);
```

- [x] **Step 4: Write `video/src/scenes/Build.tsx`**

```tsx
import type {FC} from 'react';
import {AbsoluteFill, interpolate} from 'remotion';
import {ease, pop, useT} from '../anim';
import {PlanCard} from '../components/PlanCard';
import {Window} from '../components/Window';
import {theme} from '../theme';
import {PLAN_TASKS} from './Kickoff';

const DIFF = [
  '+ export async function login(user, pass) {',
  '+   const account = await accounts.find(user);',
  '+   if (!account) throw new AuthError("unknown");',
  '+   await verify(pass, account.hash);',
  '+   return sessions.create(account.id);',
  '+ }',
  '- const session = globalSession;',
  '+ const session = sessions.current();',
  '+ test("login rejects a wrong password", …)',
  '+ test("login creates a session", …)',
  '+ test("logout clears the session", …)',
  '+ export function logout(id) {',
  '+   return sessions.end(id);',
  '+ }',
];

export const Build: FC = () => {
  const {t, fps} = useT();
  const badge = pop(t, 4.2, fps);
  const scroll = ease(t, 5.0, 4.0) * 360;
  return (
    <AbsoluteFill>
      <PlanCard x={180} y={150} w={820} tasks={PLAN_TASKS} at={-1} ticks={[1.0, 2.0, 3.0, Infinity]} />
      <div
        style={{
          position: 'absolute',
          left: 180,
          top: 560,
          padding: '16px 30px',
          borderRadius: 40,
          background: 'rgba(34,197,94,0.15)',
          border: `3px solid ${theme.green}`,
          color: theme.green,
          fontFamily: theme.sans,
          fontSize: 44,
          fontWeight: 800,
          opacity: Math.min(1, badge * 1.5),
          transform: `scale(${interpolate(badge, [0, 1], [0.5, 1])})`,
        }}
      >
        ✓ 12 tests passed
      </div>
      <Window title="auth.ts" x={1120} y={150} w={640} h={600}>
        <div style={{transform: `translateY(${-scroll}px)`, fontFamily: theme.mono, fontSize: 22, lineHeight: 1.7, opacity: ease(t, 4.8, 0.3)}}>
          {DIFF.map((line, i) => (
            <div key={i} style={{color: line.startsWith('-') ? theme.red : theme.green, whiteSpace: 'pre'}}>
              {line}
            </div>
          ))}
        </div>
      </Window>
    </AbsoluteFill>
  );
};
```

- [x] **Step 5: Typecheck and commit**

Run: `cd video && npm run typecheck`
Expected: exit 0.

```bash
git add video/src/scenes/Hook.tsx video/src/scenes/Reveal.tsx video/src/scenes/Kickoff.tsx video/src/scenes/Build.tsx
git commit -m "feat(video): scenes 1-4 (hook, reveal, kickoff, build)"
```

---

### Task 7: Scenes 5–8, the main composition, and the thumbnail

**Files:**
- Create: `video/src/scenes/Shutdown.tsx`, `Handoff.tsx`, `Anywhere.tsx`, `Cta.tsx`, `index.ts` (under `video/src/scenes/`)
- Create: `video/src/Main.tsx`, `video/src/Thumbnail.tsx`
- Modify: `video/src/Root.tsx` (replace the Task 1 placeholder entirely)

**Interfaces:**
- Consumes: everything from Tasks 1–6; `SCENES`, `PADDING`, `type SfxName`, `type SceneId` (Task 3); `layoutScenes`, `type Manifest` (Task 4); `fallbackWords` (Task 4); `musicVolume` (Task 4).
- Produces: compositions `GenosShowcase` (1920×1080, 30 fps, duration from `layoutScenes`) and `Thumbnail` (1280×720 still); `type MainProps = {hasMusic: boolean; sfx: SfxName[]}`.

- [x] **Step 1: Write `video/src/scenes/Shutdown.tsx`**

```tsx
import type {FC} from 'react';
import {AbsoluteFill} from 'remotion';
import {Beam} from '../components/Beam';
import {BrainPanel, brainRow} from '../components/BrainPanel';
import {Stamp} from '../components/Stamp';
import {Terminal} from '../components/Terminal';
import {theme} from '../theme';

const BRAIN = {x: 1240, y: 160};

export const Shutdown: FC = () => (
  <AbsoluteFill>
    <Terminal
      title="Claude Code"
      x={110}
      y={120}
      w={1000}
      h={640}
      lines={[
        {at: 0.5, text: 'shutdown', kind: 'cmd'},
        {at: 1.4, text: 'Updating brain/20_PROGRESS.yaml', kind: 'out'},
        {at: 3.0, text: 'session_summary: "M2: task 4 next"', kind: 'ok'},
      ]}
    />
    <BrainPanel x={BRAIN.x} y={BRAIN.y} w={570} glows={[{file: 1, from: 2.2, to: 4.5, mode: 'write'}]} />
    <Beam from={{x: 1110, y: 320}} to={brainRow(1, BRAIN.x, BRAIN.y)} at={1.8} color={theme.teal} />
    <Stamp text="Sanity Gate ✓" at={5.0} x={1250} y={590} />
  </AbsoluteFill>
);
```

- [x] **Step 2: Write `video/src/scenes/Handoff.tsx`**

```tsx
import type {FC} from 'react';
import {AbsoluteFill, interpolate} from 'remotion';
import {ease, useT} from '../anim';
import {Beam} from '../components/Beam';
import {BrainPanel, brainRow, type Glow} from '../components/BrainPanel';
import {Terminal} from '../components/Terminal';
import {theme} from '../theme';

const BRAIN = {x: 1240, y: 160};
const reads: Glow[] = [0, 1, 2, 3].map((file) => ({file, from: 3.8 + file * 0.4, to: 4.6 + file * 0.4, mode: 'read'}));

export const Handoff: FC = () => {
  const {t} = useT();
  const cardX = interpolate(t, [0, 0.35, 1.5, 1.8], [-700, 0, 0, 700], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const cardOpacity = 1 - ease(t, 1.55, 0.25);
  const main = ease(t, 1.8, 0.35);
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', opacity: cardOpacity}}>
        <div style={{transform: `translateX(${cardX}px)`, fontFamily: theme.sans, fontSize: 150, fontWeight: 800, color: theme.text}}>
          Next day
        </div>
      </AbsoluteFill>
      <AbsoluteFill style={{opacity: main, transform: `translateX(${(1 - main) * 300}px)`}}>
        <Terminal
          title="Cursor"
          x={110}
          y={120}
          w={1000}
          h={640}
          lines={[
            {at: 2.6, text: 'kickoff', kind: 'cmd'},
            {at: 3.6, text: 'Reading brain/…', kind: 'out'},
            {at: 6.2, text: 'You were mid-work on M2, task 4.', kind: 'out'},
            {at: 7.0, text: 'Resuming.', kind: 'ok'},
          ]}
        />
        <BrainPanel x={BRAIN.x} y={BRAIN.y} w={570} glows={reads} />
        {reads.map((g) => (
          <Beam key={g.file} from={brainRow(g.file, BRAIN.x, BRAIN.y)} to={{x: 1110, y: 320}} at={g.from} />
        ))}
        <div
          style={{
            position: 'absolute',
            left: 1240,
            top: 620,
            padding: '12px 26px',
            borderRadius: 40,
            border: `3px solid ${theme.tealSoft}`,
            color: theme.tealSoft,
            fontFamily: theme.sans,
            fontSize: 34,
            fontWeight: 600,
            opacity: ease(t, 8.2, 0.4),
          }}
        >
          zero chat history needed
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
```

- [x] **Step 3: Write `video/src/scenes/Anywhere.tsx`**

```tsx
import type {FC} from 'react';
import {AbsoluteFill, interpolate} from 'remotion';
import {pop, useT} from '../anim';
import {theme} from '../theme';

const TOOLS = ['Claude Code', 'Cursor', 'Antigravity', 'Codex'];
const CHIPS = ['Markdown', 'YAML', 'Git', 'Obsidian'];

export const Anywhere: FC = () => {
  const {t, fps} = useT();
  const any = pop(t, 1.5, fps);
  return (
    <AbsoluteFill style={{fontFamily: theme.sans}}>
      {TOOLS.map((name, i) => {
        const s = pop(t, 0.3 + i * 0.2, fps);
        return (
          <div
            key={name}
            style={{
              position: 'absolute',
              left: 210 + i * 380,
              top: 200,
              width: 340,
              height: 150,
              borderRadius: 20,
              background: theme.panel,
              border: `2px solid ${theme.panelBorder}`,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              fontSize: 42,
              fontWeight: 800,
              color: theme.text,
              opacity: Math.min(1, s * 1.5),
              transform: `scale(${interpolate(s, [0, 1], [0.7, 1])})`,
            }}
          >
            {name}
          </div>
        );
      })}
      <div
        style={{
          position: 'absolute',
          left: 210,
          top: 390,
          width: 1480,
          height: 130,
          borderRadius: 20,
          border: `3px dashed ${theme.tealSoft}`,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          fontSize: 48,
          fontWeight: 800,
          color: theme.tealSoft,
          opacity: Math.min(1, any * 1.5),
          transform: `scale(${interpolate(any, [0, 1], [0.85, 1])})`,
        }}
      >
        + any agent that can read your repo
      </div>
      <div style={{position: 'absolute', top: 590, left: 0, right: 0, display: 'flex', justifyContent: 'center', gap: 28}}>
        {CHIPS.map((chip, i) => {
          const s = pop(t, 3.0 + i * 0.2, fps);
          return (
            <div
              key={chip}
              style={{
                padding: '12px 30px',
                borderRadius: 40,
                background: 'rgba(37,99,235,0.18)',
                border: `2px solid ${theme.blue}`,
                color: theme.blueSoft,
                fontFamily: theme.mono,
                fontSize: 34,
                opacity: Math.min(1, s * 1.5),
                transform: `translateY(${(1 - Math.min(1, s)) * 30}px)`,
              }}
            >
              {chip}
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};
```

- [x] **Step 4: Write `video/src/scenes/Cta.tsx`**

```tsx
import type {FC} from 'react';
import {AbsoluteFill} from 'remotion';
import {ease, pop, useT} from '../anim';
import {Terminal} from '../components/Terminal';
import {Wordmark} from '../components/Wordmark';
import {theme} from '../theme';

export const Cta: FC = () => {
  const {t, fps} = useT();
  const copied = pop(t, 2.4, fps);
  const flash = ease(t, 2.4, 0.15) * (1 - ease(t, 2.7, 0.5));
  return (
    <AbsoluteFill>
      <Terminal title="Terminal" x={360} y={150} w={1200} h={240} highlight={flash} lines={[{at: 0.4, text: 'uvx genos-cli init', kind: 'cmd'}]} />
      <div
        style={{
          position: 'absolute',
          left: 1380,
          top: 120,
          padding: '8px 20px',
          borderRadius: 30,
          background: theme.blue,
          color: '#ffffff',
          fontFamily: theme.sans,
          fontSize: 28,
          fontWeight: 600,
          opacity: Math.min(1, copied * 1.5) * (1 - ease(t, 3.4, 0.3)),
        }}
      >
        Copied
      </div>
      <Wordmark at={3.4} size={150} x={960} y={560} />
      <div
        style={{
          position: 'absolute',
          left: 0,
          right: 0,
          top: 680,
          textAlign: 'center',
          fontFamily: theme.mono,
          fontSize: 40,
          color: theme.muted,
          opacity: ease(t, 4.0, 0.4),
        }}
      >
        github.com/verdenef/genOS
      </div>
    </AbsoluteFill>
  );
};
```

- [x] **Step 5: Write `video/src/scenes/index.ts`**

```ts
import type {FC} from 'react';
import type {SceneId} from '../script';
import {Anywhere} from './Anywhere';
import {Build} from './Build';
import {Cta} from './Cta';
import {Handoff} from './Handoff';
import {Hook} from './Hook';
import {Kickoff} from './Kickoff';
import {Reveal} from './Reveal';
import {Shutdown} from './Shutdown';

export const SCENE_COMPONENTS: Record<SceneId, FC> = {
  hook: Hook,
  reveal: Reveal,
  kickoff: Kickoff,
  build: Build,
  shutdown: Shutdown,
  handoff: Handoff,
  anywhere: Anywhere,
  cta: Cta,
};
```

- [x] **Step 6: Write `video/src/Main.tsx`**

```tsx
import type {FC} from 'react';
import {AbsoluteFill, Html5Audio, Sequence, staticFile, useVideoConfig} from 'remotion';
import manifestJson from '../public/voice/manifest.json';
import {fallbackWords} from './captions';
import {Caption} from './components/Caption';
import {SceneShell} from './components/SceneShell';
import {musicVolume} from './mix';
import {SCENE_COMPONENTS} from './scenes';
import {PADDING, SCENES, type SfxName} from './script';
import {theme} from './theme';
import {layoutScenes, type Manifest} from './timing';

const manifest = manifestJson as Manifest;

export type MainProps = {hasMusic: boolean; sfx: SfxName[]};

export const Main: FC<MainProps> = ({hasMusic, sfx}) => {
  const {fps, durationInFrames} = useVideoConfig();
  const slots = layoutScenes(SCENES, manifest, fps, PADDING);
  const lead = Math.round(PADDING.leadSeconds * fps);
  const voiceWindows = slots.flatMap((slot) => {
    const entry = manifest.scenes[slot.id];
    return entry ? [{start: slot.from + lead, end: slot.from + lead + Math.ceil(entry.durationSeconds * fps)}] : [];
  });

  return (
    <AbsoluteFill style={{background: theme.bg}}>
      {SCENES.map((scene, i) => {
        const slot = slots[i];
        const Scene = SCENE_COMPONENTS[scene.id];
        const entry = manifest.scenes[scene.id];
        const words = entry
          ? entry.words.map((w) => ({...w, start: w.start + PADDING.leadSeconds, end: w.end + PADDING.leadSeconds}))
          : fallbackWords(scene.narration, PADDING.leadSeconds, scene.targetSeconds - PADDING.leadSeconds - PADDING.tailSeconds);
        return (
          <Sequence key={scene.id} name={scene.id} from={slot.from} durationInFrames={slot.durationInFrames}>
            <SceneShell>
              <Scene />
            </SceneShell>
            <Caption words={words} />
            {entry ? (
              <Sequence from={lead}>
                <Html5Audio src={staticFile(entry.file)} />
              </Sequence>
            ) : null}
            {scene.sfx
              .filter((cue) => sfx.includes(cue.name))
              .map((cue, j) => (
                <Sequence key={j} from={Math.round(cue.atSeconds * fps)}>
                  <Html5Audio src={staticFile(`sfx/${cue.name}.mp3`)} volume={0.5} />
                </Sequence>
              ))}
          </Sequence>
        );
      })}
      {hasMusic ? <Html5Audio src={staticFile('music.mp3')} loop volume={(f) => musicVolume(f, voiceWindows, durationInFrames)} /> : null}
    </AbsoluteFill>
  );
};
```

- [x] **Step 7: Write `video/src/Thumbnail.tsx`**

```tsx
import type {FC} from 'react';
import {AbsoluteFill} from 'remotion';
import {BrainPanel} from './components/BrainPanel';
import {Wordmark} from './components/Wordmark';
import {theme} from './theme';

/** 1280×720 YouTube/README thumbnail: wordmark, promise, and a glowing brain/. */
export const Thumbnail: FC = () => (
  <AbsoluteFill style={{background: theme.bg}}>
    <Wordmark at={-10} size={170} x={330} y={230} />
    <div
      style={{
        position: 'absolute',
        left: 80,
        top: 340,
        width: 600,
        fontFamily: theme.sans,
        fontSize: 58,
        fontWeight: 800,
        lineHeight: 1.15,
        color: theme.text,
      }}
    >
      Your AI never starts from <span style={{color: theme.tealSoft}}>zero</span> again.
    </div>
    <BrainPanel x={720} y={170} w={480} glows={[{file: 1, from: -10, to: 100, mode: 'write'}]} />
  </AbsoluteFill>
);
```

- [x] **Step 8: Replace `video/src/Root.tsx`**

```tsx
import {Composition, Still, staticFile} from 'remotion';
import manifestJson from '../public/voice/manifest.json';
import {Main, type MainProps} from './Main';
import {PADDING, SCENES, type SfxName} from './script';
import {FPS, HEIGHT, WIDTH} from './theme';
import {Thumbnail} from './Thumbnail';
import {layoutScenes, type Manifest} from './timing';

const manifest = manifestJson as Manifest;
const SFX_NAMES: SfxName[] = ['whoosh', 'pop', 'tick'];

const hasFile = async (path: string): Promise<boolean> => {
  try {
    const response = await fetch(staticFile(path), {method: 'HEAD'});
    return response.ok;
  } catch {
    return false;
  }
};

const defaultProps: MainProps = {hasMusic: false, sfx: []};

export const Root = () => (
  <>
    <Composition
      id="GenosShowcase"
      component={Main}
      fps={FPS}
      width={WIDTH}
      height={HEIGHT}
      durationInFrames={1}
      defaultProps={defaultProps}
      calculateMetadata={async ({props}) => {
        const slots = layoutScenes(SCENES, manifest, FPS, PADDING);
        const last = slots[slots.length - 1];
        const present = await Promise.all(SFX_NAMES.map((name) => hasFile(`sfx/${name}.mp3`)));
        return {
          durationInFrames: last.from + last.durationInFrames,
          props: {...props, hasMusic: await hasFile('music.mp3'), sfx: SFX_NAMES.filter((_, i) => present[i])},
        };
      }}
    />
    <Still id="Thumbnail" component={Thumbnail} width={1280} height={720} />
  </>
);
```

- [x] **Step 9: Typecheck and list compositions**

Run: `cd video && npm run typecheck`
Expected: exit 0.

Run: `cd video && npx remotion compositions`
Expected: `GenosShowcase` at 30 fps, 1920x1080, **2250** frames (75 s: the unvoiced target lengths 7+7+12+10+10+14+8+7), and `Thumbnail` at 1280x720.

- [x] **Step 10: Commit**

```bash
git add video/src
git commit -m "feat(video): scenes 5-8, main composition with audio mix, thumbnail"
```

---

### Task 8: Preview verification (stills, packaging boundary, coverage)

**Files:**
- Create: `video/scripts/stills.mjs`

**Interfaces:**
- Consumes: `SCENES`, `PADDING` (Task 3), `layoutScenes` (Task 4), the manifest.
- Produces: `npm run stills` → `video/out/stills/<scene>.png`, one frame per scene at 70% of its length.

- [x] **Step 1: Write `video/scripts/stills.mjs`**

```js
import {execFileSync} from 'node:child_process';
import {readFile} from 'node:fs/promises';
import {PADDING, SCENES} from '../src/script.ts';
import {layoutScenes} from '../src/timing.ts';

const manifest = JSON.parse(await readFile(new URL('../public/voice/manifest.json', import.meta.url), 'utf8'));
for (const slot of layoutScenes(SCENES, manifest, 30, PADDING)) {
  const frame = slot.from + Math.floor(slot.durationInFrames * 0.7);
  console.log(`${slot.id}: frame ${frame}`);
  execFileSync('npx', ['remotion', 'still', 'GenosShowcase', `out/stills/${slot.id}.png`, `--frame=${frame}`], {
    stdio: 'inherit',
    shell: process.platform === 'win32',
  });
}
```

- [x] **Step 2: Render the stills**

Run: `cd video && npm run stills`
Expected: eight lines `<scene>: frame N` and eight PNGs in `video/out/stills/`.

- [x] **Step 3: Inspect every still** (coordinator, not a subagent)

Open each `video/out/stills/<scene>.png` with the Read tool and check, writing findings into the task report:
- Nothing overlaps the caption band (bottom ~200 px) except the caption itself.
- Text is legible: no clipping inside windows, no line wrapping out of a box, glyphs `✓` `·` `…` `—` render (not tofu boxes).
- Contrast: muted text on the panel is readable; the highlighted caption word is readable.
- Content accuracy against the Global Constraints (generic window titles only, exact commands and file names).

Fix any defect in the scene or component file, re-run `npm run stills`, and re-inspect until clean.

- [x] **Step 4: Render a full preview and verify the format**

Run: `cd video && npm run render`
Expected: `out/genos.mp4` written. (Unvoiced preview: no narration; music only if `public/music.mp3` exists.)

Run: `cd video && npx remotion compositions`
Expected: `GenosShowcase` 1920x1080, 30 fps, 2250 frames.

- [x] **Step 5: Verify the packaging boundary**

Run:
```bash
rm -rf "$TEMP/genos-build" && uv build --out-dir "$TEMP/genos-build" && \
  tar -tzf "$TEMP"/genos-build/*.tar.gz | grep -c '/video/' ; \
  python -c "import zipfile,glob,sys; n=[f for w in glob.glob(sys.argv[1]+'/*.whl') for f in zipfile.ZipFile(w).namelist() if '/video/' in f or f.startswith('video/')]; print(len(n))" "$TEMP/genos-build"
```
Expected: `0` and `0` (no `video/` file in the sdist or the wheel).

- [x] **Step 6: Verify brain health and coverage**

Run: `python guides/scripts/doctor.py brain --budget && python guides/scripts/doctor.py brain --coverage`
Expected: `OK: brain is healthy.`, BOOT overhead under 32768, and coverage OK (`video/` is mapped by `Showcase.md`'s Runtime References).

Run: `python -m pytest -q`
Expected: the existing genOS suite passes unchanged.

- [x] **Step 7: Commit**

```bash
git add video/scripts/stills.mjs video/src
git commit -m "test(video): per-scene stills and preview render checks"
```

---

### Task 9: Voice, music, final render, and thumbnail (human gate)

**Files:**
- Create (generated): `video/public/voice/<scene>-<hash>.mp3` ×8, update `video/public/voice/manifest.json`
- Create (generated): `video/thumbnail.png`
- Human-supplied, not committed: `video/public/music.mp3`, optional `video/public/sfx/{whoosh,pop,tick}.mp3`

**Interfaces:**
- Consumes: `npm run voice` (Task 3), `npm run stills` (Task 8), `npm run render`, `npm run thumbnail`.

- [ ] **Step 1: Human supplies credentials and audio**

Ask the human to, in their own terminal (never paste the key into chat):
- set `ELEVENLABS_API_KEY` and `ELEVENLABS_VOICE_ID` (and optionally `ELEVENLABS_MODEL_ID`) in the environment the agent's shell inherits, or run `npm run voice` themselves from `video/`;
- place the Google Flow track at `video/public/music.mp3`;
- optionally place `whoosh.mp3`, `pop.mp3`, `tick.mp3` in `video/public/sfx/`;
- confirm their ElevenLabs plan and the music's terms allow use in a public YouTube video.

Do not proceed until the human confirms.

- [ ] **Step 2: Generate and check the voice cache**

Run: `cd video && npm run voice`
Expected: `voiced <scene>: N.N s` for each of the eight scenes, then `Voice cache updated (8 scene(s)).`

Run: `cd video && npm run voice -- --check`
Expected: `Voice cache OK: 8 scenes, about NN.N s of video.` with NN.N between 60 and 90. If above 90, shorten narration in `src/script.ts` (or lower a `targetSeconds`), re-run `npm run voice`, and re-check.

- [ ] **Step 3: Re-inspect stills with real timing**

Run: `cd video && npm run stills`
Inspect every still as in Task 8 Step 3; additionally confirm the caption shown matches the narration at that moment.

- [ ] **Step 4: Final render and format check**

Run: `cd video && npm test && npm run typecheck && npm run render && npx remotion compositions`
Expected: tests pass, typecheck exit 0, `out/genos.mp4` written, `GenosShowcase` 1920x1080 at 30 fps with a frame count between 1800 and 2700.

- [ ] **Step 5: Render the thumbnail**

Run: `cd video && npm run thumbnail`
Expected: `video/thumbnail.png` (1280×720). Inspect it with the Read tool for legibility.

- [ ] **Step 6: Human review of the video**

Ask the human to watch `video/out/genos.mp4` (send it with SendUserFile) and approve it or list changes. Apply changes in `src/script.ts` or the scene files, then repeat Steps 2–5. Do not proceed without an explicit approval.

- [ ] **Step 7: Commit the voice cache and thumbnail**

Run: `git status --short video/` and confirm no `music.mp3`, `sfx/`, `out/`, or `.mp4` is listed.

```bash
git add video/public/voice video/thumbnail.png
git commit -m "feat(video): ElevenLabs narration cache and thumbnail"
```

- [ ] **Step 8: Verify a clean checkout renders without a key**

Run:
```bash
rm -rf "$TEMP/genos-clean" && git clone -q . "$TEMP/genos-clean" && cd "$TEMP/genos-clean/video" && npm ci && \
  env -u ELEVENLABS_API_KEY -u ELEVENLABS_VOICE_ID npm run voice -- --check && \
  env -u ELEVENLABS_API_KEY npx remotion render GenosShowcase out/clean.mp4 --frames=0-89
```
Expected: `Voice cache OK…` and a 90-frame render succeeds with no ElevenLabs credentials present.

---

### Task 10: README hero and Showcase status (human gate: YouTube URL)

**Files:**
- Modify: `README.md` (insert after the badge block, before the `**genOS** is a universal…` paragraph)
- Modify: `brain/systems/Showcase.md` (Status)

- [ ] **Step 1: Human uploads and provides the URL**

Ask the human to upload `video/out/genos.mp4` to YouTube (optionally also drag it into a GitHub issue/README edit for inline playback) and paste the final video URL. Do not edit the README before a real URL exists.

- [ ] **Step 2: Insert the README hero**

Insert, on its own lines after the last badge line and its following blank line, replacing `<URL>` with the human's exact URL:

```markdown
<p align="center">
  <a href="<URL>"><img src="video/thumbnail.png" alt="Watch: genOS in 75 seconds" width="720"></a>
</p>
```

- [ ] **Step 3: Set the Showcase system status**

In `brain/systems/Showcase.md`, change the Status line from `` `unstarted` `` to `` `stable` ``.

- [ ] **Step 4: Verify**

Run: `python guides/scripts/doctor.py brain && python -m pytest -q guides/scripts/test_kernel_layout.py`
Expected: `OK: brain is healthy.` and the layout tests pass (README markers unchanged).

Open the README on GitHub after pushing (human) or preview locally and confirm the thumbnail renders and links to the URL.

- [ ] **Step 5: Commit**

```bash
git add README.md brain/systems/Showcase.md
git commit -m "docs(readme): genOS showcase video hero"
```

Then run `shutdown`: verify every M7 completion criterion in `brain/50_ROADMAP.md` against evidence before marking M7 `done`.
