# M7 Dialogue Box Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development to implement this plan task-by-task.

**Goal:** Replace the word-by-word captions and per-word blips with a game-style typewriter dialogue box, and use the ElevenLabs beat effects, as amended in [[30_DECISIONS|DEC-022]].

**Why:** In the preview review, the human found that the moving word-by-word caption pulled attention away from the visuals, and that a blip per word sounded unlike game dialogue. Games type text letter by letter, blip while typing, and go quiet when the line is complete.

**Base:** `1fe4e6e` plus the coordinator's ElevenLabs assets (`video/assets/sfx/{whoosh,pop,tick}.wav`, `video/scripts/sfx-eleven.mjs`).

### Task 1: Typewriter dialogue box

**Files:**
- `video/src/script.ts`
- `video/src/captions.ts` → `video/src/dialogue.ts`
- `video/src/blips.ts`
- `video/src/components/Caption.tsx` → `DialogueBox.tsx`
- `video/src/Main.tsx`
- `video/scripts/sfx.mjs`, `sfx-lib.mjs`
- the tests for each

**Script:** `caption` becomes `line`, one short line per scene. Drop `wordTimes`. Add `startSeconds` per scene, defaulting to 0.5. The lines are:

| Scene | Line |
|---|---|
| hook | "Your AI forgets everything." |
| reveal | "genOS gives your project a brain." |
| kickoff | "Type kickoff. It reads the brain and plans." |
| build | "You approve. It builds and tests." |
| shutdown | "Type shutdown. It saves where it stopped." |
| handoff | "Next day. New IDE. It picks up where you left off." |
| anywhere | "Any agent that reads your repo. Just files." |
| cta | "One command. Never start from zero again." |

The hook's "Every. Single. Session." slams stay visual, with their pops. Scene lengths and cues are unchanged.

**Typing:**
- `DIALOGUE = {charsPerSecond: 30, blipEvery: 3, pauseAfterPunctuation: 0.12, ...}` (pure).
- `typeSchedule(line, startSeconds, opts)` returns per-character reveal times. A short pause follows `.`, `,` and `?`.
- `typedBlips(schedule, cues, opts)` returns a blip on every `blipEvery`-th letter or digit character, never on spaces or punctuation. It skips any time within `skipNearCueSeconds` of a beat cue and uses the existing varied-variant rule (deterministic, no repeats, no sing-song).
- Typing must finish at least 1.5 s before the scene ends, which a test checks for every scene.
- Once a line is complete, nothing else plays: no blips after the last character.

**DialogueBox:**
- A rounded dark panel in the bottom band, kept below y=860 and the same width as the old caption band.
- It shows the typed prefix of the line with a soft blinking ▍ cursor while typing, then the full line, which stays still.
- The panel fades in about 0.2 s before typing starts and fades out over the last 0.3 s of the scene.
- Use the theme fonts and colours. There is no per-word highlight.

**Effects:**
- `sfx.mjs` derives `public/sfx/{whoosh,pop,tick}.wav` by copying the committed `assets/sfx/<name>.wav` sources byte for byte, when a source is present.
- The synthesized versions remain only as a fallback when a source is missing.
- `--check` still passes.
- Blips are unchanged: four variants from `type-blip.wav`.

**Mix:**
- Blip volume is about 0.3, since there are more of them than with word blips.
- Cues play at 0.5.
- The music fades are unchanged.

**Verify:**
- `npm test` and `npm run typecheck` pass.
- `npm run sfx -- --check` passes.
- No implementer runs Remotion. The coordinator renders stills and the preview.

**Commit:** `feat(video): typewriter dialogue box with typing blips and ElevenLabs effects`. Do not push.

### Task 2: Coordinator render and human review

- Render the stills and inspect the dialogue box in every scene.
- Render the preview and check the audio levels.
- Send the preview to the human. After approval, continue with Task 3 of `2026-12-14-m7-blip-audio.md` (thumbnail, clean-clone check) and Task 10 of the original M7 plan.
