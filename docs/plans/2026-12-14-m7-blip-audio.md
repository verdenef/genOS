# M7 Blip Audio Plan (replaces narration; amends 2026-12-14-m7-showcase-video.md)

> For agentic workers: execute with superpowers:subagent-driven-development. Steps use `- [ ]`.

**Goal:** Replace ElevenLabs narration with game-style dialogue blips (one quiet, pitch-varied blip per caption word) and code-generated beat effects, per DEC-022. Remove the voice pipeline. Everything else in the video stays.

**Why:** Human decision 2026-12-14 (DEC-022, spec amendment at the top of `docs/superpowers/specs/2026-12-14-genos-showcase-video-design.md`). The original plan's Tasks 1-8 are done (through 2c794fd); its Task 9 (voice) is replaced by Task B3 below; its Task 10 (README hero) still follows.

## Global constraints (in addition to the original plan's, except those about ElevenLabs/voice)

- All code changes stay under `video/`. Video: 1920×1080, 30 fps, 60–90 s (scene lengths are the `targetSeconds` in `script.ts`, total 75 s).
- `video/src/script.ts` is the only home of the on-screen dialogue (caption) text, scene lengths and beat cues.
- Generated audio files are deterministic (same bytes on every run), committed under `video/public/sfx/`, WAV 16-bit PCM mono 44.1 kHz, small (each under 64 KB). No human-supplied or downloaded sound files. No network.
- No API keys anywhere. A clean checkout renders without any environment variable.
- Music stays optional, human-supplied, gitignored (`public/music.mp3`); the MP4 is never committed.
- Files loaded by `node --test` use only erasable TypeScript and import local modules with `import type` or an explicit `.ts`.
- Blips are quiet under the visuals (volume ≈ 0.35 of full), never louder than the beat effects, and none play on a word that lands within 0.12 s of a beat cue (the cue covers it).

---

### Task B1: Sound-effect generator (test-first)

**Files:** create `video/scripts/sfx-lib.mjs`, `video/scripts/sfx-lib.test.mjs`, `video/scripts/sfx.mjs`; generated `video/public/sfx/{blip-0,blip-1,blip-2,blip-3,pop,tick,whoosh}.wav`; modify `video/package.json` (add `"sfx": "node scripts/sfx.mjs"`, add `scripts/sfx-lib.test.mjs` to `test`), `video/.gitignore` (remove the `public/sfx/` line).

**Interfaces (sfx-lib.mjs, pure, no I/O):**
- `SAMPLE_RATE = 44100`
- `encodeWav(samples: Float32Array, sampleRate = SAMPLE_RATE): Buffer` — RIFF/WAVE, fmt chunk PCM (1), mono, 16-bit, little-endian; samples clamped to [-1, 1].
- `blip(pitchHz: number, seconds = 0.05): Float32Array` — soft game-dialogue voice: square wave mixed with a sine (square at most ~40%), ~3 ms attack, exponential decay, peak ≈ 0.6.
- `pop(): Float32Array` (~0.12 s, quick downward pitch sweep), `tick(): Float32Array` (~0.03 s, bright click), `whoosh(): Float32Array` (~0.45 s, seeded deterministic noise through a one-pole filter whose cutoff sweeps up then down, smooth envelope).
- `SFX: Record<string, () => Float32Array>` naming every output file (`blip-0`..`blip-3` at four pitches a small musical step apart, e.g. 494, 554, 622, 659 Hz; `pop`, `tick`, `whoosh`).

**Tests (write first, see them fail, then implement):** WAV header fields and data size (`2 × samples`); clamping of out-of-range samples; each sound's duration within ±5 ms of its target; peak ≤ 1 and > 0.1; deterministic (two calls produce identical bytes); no click at the end (last 5 ms all |x| < 0.01) and starts near 0.

**sfx.mjs:** default writes every `SFX` entry to `public/sfx/<name>.wav`; `--check` regenerates in memory and exits 1 listing any file that is missing or differs (exit 0 and `SFX OK: 7 files` otherwise).

- [ ] Tests fail first (module missing), then pass; `npm run sfx` writes 7 files; `npm run sfx -- --check` exits 0; `npm run typecheck` exit 0.
- [ ] Commit: `feat(video): code-generated dialogue blips and beat effects` (source, tests, package.json, .gitignore, the 7 WAV files).

### Task B2: Remove narration; caption timing, blip schedule, mix

**Files:**
- Delete: `video/scripts/voice.mjs`, `video/scripts/voice-lib.mjs`, `video/scripts/voice-lib.test.mjs`, `video/public/voice/` (manifest).
- Modify: `video/src/script.ts`, `video/src/timing.ts` (+ test), `video/src/captions.ts` (+ test), `video/src/mix.ts` (+ test), `video/src/Main.tsx`, `video/src/Root.tsx`, `video/scripts/stills.mjs`, `video/package.json` (drop `voice`, update `test`).
- Create: `video/src/blips.ts`, `video/src/blips.test.ts`.

**script.ts:** drop `VOICE_SETTINGS` and `PADDING`. `Scene = {id: SceneId; caption: string; targetSeconds: number; sfx: SfxCue[]; wordTimes?: number[]}` (rename `narration` → `caption`, same text). Add `CAPTION_WINDOW = {leadSeconds: 0.4, tailSeconds: 0.8}` and `BLIP = {volume: 0.35, variants: 4, skipNearCueSeconds: 0.12}`. Give `hook` explicit `wordTimes` so "Every. Single. Session." land on the slam beats: `[0.6, 1.0, 1.4, 1.8, 2.2, 2.6, 4.0, 4.6, 5.2]` (its 9 words). Effect cues use the generated files (`whoosh` | `pop` | `tick`).

**timing.ts:** `type Word`, `type SceneSlot`; `layoutScenes(scenes: {id; targetSeconds}[], fps): SceneSlot[]` — back to back, `durationInFrames = Math.round(targetSeconds * fps)`. No manifest, no padding.

**captions.ts:** keep `fallbackWords`, `chunkWords`, `activeChunk`; add `sceneWords(scene, window): Word[]` — with `wordTimes` (must equal the word count, else throw): start = wordTimes[i], end = next start (last: start + 0.6, capped at `targetSeconds - tailSeconds`); otherwise `fallbackWords(caption, lead, targetSeconds - lead - tail)`.

**blips.ts:** `blipSchedule(words: Word[], cues: {atSeconds: number}[], opts = BLIP): {atSeconds: number; variant: number}[]` — one entry per word start, skipping words within `skipNearCueSeconds` of any cue; `variant` deterministic from the word text, never the same variant twice in a row.

**mix.ts:** no narration ducking. `musicVolume(frame, totalFrames)` = `MUSIC.base` with a fade-in over the first `fadeInFrames` (15) and a fade-out over the last `fadeOutFrames` (60) that reaches exactly 0 on the last rendered frame (`totalFrames - 1`).

**Main.tsx / Root.tsx:** per scene: `SceneShell` + `Caption` (from `sceneWords`) + beat cues (`sfx/<name>.wav`, volume 0.5) + blips (`sfx/blip-<variant>.wav`, volume `BLIP.volume`), each in a `Sequence` at its frame. Remove all manifest/voice code and the sfx HEAD probe (the files are committed); keep the `music.mp3` probe and `loopVolumeCurveBehavior="extend"`. `MainProps = {hasMusic: boolean}`. Composition length from `layoutScenes` (2250 frames).

**stills.mjs:** use `layoutScenes(SCENES, 30)`; keep one still per scene at 70%.

**Tests (test-first for the new and changed pure functions):** timing (rounding, back to back, 2250 total for SCENES); sceneWords (explicit and fallback timing, count mismatch throws, last-word cap); blipSchedule (one per word, skips near cues incl. the hook slams, no repeated variant, deterministic); musicVolume (fade-in, base, fade-out hits 0 at totalFrames-1); a SCENES sanity test (ids unique, total 60–90 s, every `wordTimes` length matches its caption and ascends, every cue inside its scene).

- [ ] Tests fail first, then pass; `npm run typecheck` exit 0; `git grep -n -i "eleven\|voice" video/` finds nothing except none.
- [ ] Commit: `feat(video): blip dialogue audio replaces narration`.

### Task B3 (coordinator): verify, preview, human review

- [ ] `npx remotion compositions` → GenosShowcase 1920x1080 30 fps 2250 frames.
- [ ] `npm run stills`; inspect every still (captions, no overlaps, Hook slam words on screen).
- [ ] `npm run render`; ffprobe shows an AAC audio stream; loudness sane (no clipping) via ffmpeg `volumedetect`.
- [ ] Send the preview MP4 to the human with the music status; human supplies `public/music.mp3` (optional) and approves, or lists changes.
- [ ] `npm run thumbnail`; inspect `video/thumbnail.png`; final render with music; clean-clone check: `git clone` to a temp dir, `npm ci`, `npm run sfx -- --check`, render frames 0–89 with no env vars.
- [ ] Commit `video/thumbnail.png`; packaging check (no `video/` in sdist or wheel); then the original plan's Task 10 (README hero after the human's YouTube URL).
