# genOS Showcase Video — Design

**Date:** 2026-12-14
**Milestone:** M7 — Visual Workflow Animation
**Status:** awaiting human review
**Approach:** Code-rendered motion-graphics video (Remotion), ElevenLabs narration, YouTube-hosted, README thumbnail hero

> **Amendment 2026-12-14 (DEC-022, human-approved):** no ElevenLabs narration. Captions are timed from `script.ts`; each caption word plays a generated, pitch-varied dialogue blip (game-style), and whoosh/pop/tick effects are generated from code and committed. Everything about narration clips, the voice pipeline (4.4), voice cache, ElevenLabs key, and ducking under narration is superseded; scene lengths are the target times in section 3. Music stays human-supplied and optional.

> **Amendment 2026-12-14 (Full-Stack Showcase & Dark-Red HUD, human-approved):** Expanded from an 8-scene (~75 s) intro to an 11-scene (`~126 s`, allowed window `90–130 s`) full-capabilities showcase covering brownfield codebase digest + Obsidian `[[wikilink]]` graph, the 5-layer pre-planning stack (specialist workforce personas, offline Graphify AST topology, Ponytail restraint, timeless 3-tier model routing), autonomous SDD/batch execution with QA review, live Claude Desktop (Opus) → `brain/` → Antigravity cross-agent handoff, shielded framework upgrades + pre-commit hook/Doctor enforcement, 7 stack profiles, third-party OSS repository credits (`obra/superpowers`, `msitarzewski/agency-agents`, `Graphify-Labs/graphify`, `DietrichGebert/ponytail`), bespoke HUD geometric glyphs, top lifecycle progress rail, and root/sidecar one-command install. Added the signature `GenosIcon` (Preset A `1.45:1` ANSI QWERTY `G → E → N → O → S` clean thin polyline with `#ef233c → #ff3b5c → #ffe4e8` red-to-white gradient and brief laser-trace flash, with zero keyboard/letters). Visual palette updated to cool neutral carbon/graphite surfaces (#09090c canvas with subtle crimson radial studio backlight, #121318 panels, #1a1c24 elevated cards, #282b37 slate borders, #9499ad muted slate) paired with high-chroma vivid red accents (#ef233c primary red, #991b1b deep crimson, #ff3b5c electric crimson highlight, #ffe4e8 crisp rose pill text) and cool emerald-mint (#34d399) for semantic PASS checks, curved cubic-Bezier fiber-optic Beam traces, and zero-bounce expo-out kinetic HUD motion.

---

## 1. Goal

A new visitor to the genOS README understands, in about 110 seconds, what genOS does across its full workflow: AI agents forget between sessions; genOS keeps a `brain/` of plain files in the repo; `kickoff digest` maps existing codebases into Obsidian-linked systems; `kickoff` enforces specialist personas, offline Graphify AST topology, Ponytail restraint, and 3-tier model routing; tiered subagents (`batch` / SDD) build and QA-audit each task; `shutdown` persists state behind a Sanity Gate; the next IDE resumes with zero chat history; and `uvx genos-cli@latest update` upgrades the kernel while strictly shielding `brain/`.

**Style:** clean neutral-carbon + vivid-red HUD motion-graphics showcase (`#09090c` / `#121318` / `#1a1c24` surfaces, `#ef233c` / `#ff3b5c` vivid red accents, semantic `#34d399` emerald-mint PASS green): crisp expo-out kinetic type (`snap()`), real UI snippets (terminal, files, checkboxes, SVG graphs), curved cubic-Bezier fiber-optic `Beam` traces, quick beats every 2–3 seconds, and a game-style typewriter dialogue box. No characters or mascots: the product carries the story.

**Out of scope:** a vertical 9:16 cut and AI-generated video footage.

## 2. Format

| Property | Value |
|---|---|
| Aspect / size | 16:9, 1920×1080 |
| Frame rate | 30 fps |
| Length | about 126 s (must stay within 90–130 s) |
| Narration | ElevenLabs text-to-speech, one clip per scene |
| Captions | Burned in, word-by-word highlight driven by ElevenLabs timestamps; the video works muted |
| Music | Human-supplied track made in Google Flow, ducked under narration |
| Sound effects | Optional: royalty-free files the human supplies; without them the motion carries the beats |
| Hosting | Human uploads the MP4 to YouTube; the README shows the committed thumbnail linking to the video |

GitHub READMEs cannot embed a YouTube player, and PyPI renders no video, so the README hero is an image link, not an embed.

## 3. Storyboard

Times are targets; real scene lengths come from the narration clip lengths (section 4.4).

| # | Scene | Time | On screen | Dialogue Box (`<= 50` chars) |
|---|---|---|---|---|
| 1 | `hook` | 0–8 s | `SESSION #3 · NEW CHAT` context meter wipes to `MEMORY: 0 KB · WIPED`; chat bubble types "Where were we?"; reply "I don't have context from previous sessions" glitches out; kinetic baseline reveal "Every. Single. Session." with crimson accent line. | `"Your AI forgets everything."` |
| 2 | `reveal` | 8–16 s | Brief red laser trace draws the signature `G → E → N → O → S` `GenosIcon` (no keyboard/letters) beside the `genOS` wordmark; `brain/` core files (`00_PROJECT.md`, `20_PROGRESS.yaml`, `30_DECISIONS.md`, `50_ROADMAP.md`) + `+ 40_BACKLOG.md · 60_AGENTS.md · systems/` pill row. | `"genOS gives your project a brain."` |
| 3 | `digest` | 16–27 s | `kickoff digest` maps `src/{auth,api,db}` via curved `Beam` traces into `brain/systems/*.md`; Obsidian `[[wikilink]]` graph lights up; `doctor --coverage · 100% mapped` PASS card. | `"Existing repo? kickoff digest maps every system."` |
| 4 | `kickoff` | 27–38 s | `Claude Code` (CLI HUD glyph) types `kickoff`; curved `Beam` reads `brain/`; `BOOT budget: 28.7 / 32 KiB`; `PlanCard` slides in with `- [ ]` tasks. | `"Type kickoff. It reads the brain and plans."` |
| 5 | `stack` | 38–53 s | 3 sequential HUD gates with OSS repo badges: Workforce Persona Gate (`msitarzewski/agency-agents`), Graphify AST Topology (`Graphify-Labs/graphify`), and Ponytail Restraint (`DietrichGebert/ponytail`) → curved `Beam` into Timeless 3-Tier Routing (`obra/superpowers`). | `"Personas, AST call graphs, and senior restraint."` |
| 6 | `build` | 53–67 s | `Builder · Balanced Tier (TDD)` and `QA Auditor · Review ✓` badges + `obra/superpowers` attribution drive `PlanCard` ticks alongside scrolling `auth.ts` diff → `✓ 12 tests passed · QA Approved` HUD card. | `"Tiered subagents build, test, and audit each task."` |
| 7 | `shutdown` | 67–77 s | `shutdown` types; `doctor.py brain --budget: 28.7 / 32 KiB ✓`; curved crimson `Beam` writes `20_PROGRESS.yaml`; `Sanity Gate` `PASS` HUD card lands flush under `brain/`. | `"Type shutdown. Sanity Gate saves clean state."` |
| 8 | `handoff` | 77–93 s | `"Different agent. Same brain."` wipe (`startSeconds: 2.8`); `Claude Desktop · Opus` (planner glyph) plans and updates `brain/`; `Antigravity` (agent glyph) runs `kickoff execute plan`, reads all four `brain/` files with `ZERO CHAT HISTORY NEEDED`, and resumes Task 1. | `"Switch agents or harnesses. Same brain, zero loss."` |
| 9 | `shield` | 93–105 s | `uvx genos-cli@latest update` (`v4.1 → v4.2.1`) + `pre-commit hook + doctor --fix ✓` + `Kernel Updated · Brain Intact` PASS card; update beam deflects off glowing crimson Strict Brain Shield (`0 FILES TOUCHED`). | `"Upgrade anytime. Your brain stays 100% shielded."` |
| 10 | `anywhere` | 105–117 s | `Claude Code`, `Cursor`, `Antigravity`, `Codex` (bespoke HUD glyphs) + `+ any agent that can read your repo` + highlighted `7 Stack Profiles` pill and all 7 domain profile badges (`web-fullstack` … `academic-research`). | `"Any agent that reads your repo. 7 stack profiles."` |
| 11 | `cta` | 117–126 s | `uvx genos-cli init --sidecar` (and root command) + `Copied` flash; `GenosIcon` + `genOS` wordmark lockup, `github.com/verdenef/genOS`, and `INTEGRATES` OSS repo credit strip. | `"One command. Root or sidecar. Never start at zero."` |

**Accuracy rules for the content:**

- The "any agent" claim stays as worded: genOS needs an agent with read and write access to the repository's files. It must not say or imply that it works in a web chat without file access.
- IDE and tool windows are generic window frames with a text title. They do not reproduce any product's interface, logo, or icon.
- Commands, file names, and messages shown match genOS 4.2.x (`kickoff`, `shutdown`, `uvx genos-cli init`, the four brain files named above).

## 4. Architecture

### 4.1 Location and packaging boundary

A self-contained Remotion project in `video/` at the repository root. The genOS sdist and wheel never include it: `pyproject.toml` lists their contents explicitly, and `video/` is not in either list. No genOS kernel file references `video/`.

### 4.2 Layout

```
video/
  package.json          remotion, @remotion/cli, react, react-dom, typescript; scripts below
  tsconfig.json
  remotion.config.ts
  .gitignore            node_modules/, out/, public/music.mp3, public/sfx/
  src/
    index.ts            registerRoot
    Root.tsx            Compositions: "GenosShowcase" (video), "Thumbnail" (still)
    script.ts           single source: per scene id, narration, caption text, beat cues
    timing.ts           scene durations from voice manifest (+ padding)
    components/         Terminal, BrainPanel, Caption, PlanCard, Stamp, Wordmark
    scenes/             Hook, Reveal, Kickoff, Build, Shutdown, Handoff, Anywhere, Cta
  scripts/
    voice.mjs           ElevenLabs generation and --check
    voice-lib.mjs       pure helpers: hashing, manifest diff, word timings from alignment
    voice-lib.test.mjs  node:test unit tests for voice-lib
  public/
    voice/              <scene>-<hash>.mp3 and manifest.json (committed)
    music.mp3           human-supplied, gitignored
    sfx/                optional, human-supplied, gitignored
  out/                  render output, gitignored (thumbnail is copied out, see 4.6)
```

### 4.3 Single source of truth

`src/script.ts` holds every scene's narration, caption text, and beat cues, plus the ElevenLabs voice settings (stability, similarity, style, speed). Voice clips, captions, and scene timing all derive from it; no narration text is duplicated anywhere else.

### 4.4 Voice pipeline

`npm run voice` runs `scripts/voice.mjs`:

- Reads `ELEVENLABS_API_KEY` and `ELEVENLABS_VOICE_ID` from the environment (optional `ELEVENLABS_MODEL_ID`). The key is never written to any file, log, or manifest.
- For each scene, hashes narration text + voice id + model id + voice settings. If `public/voice/manifest.json` already has that hash, it skips the scene.
- Otherwise it calls ElevenLabs text-to-speech with timestamps, writes `public/voice/<scene>-<hash>.mp3`, converts the character alignment into word start and end times, and records hash, file, duration, and words in the manifest. It deletes the scene's superseded clip.
- `npm run voice -- --check` makes no network calls; it exits non-zero if any scene's clip is missing or its hash no longer matches `script.ts`.

`src/timing.ts` sets each scene's length to its clip duration plus fixed lead-in and tail padding, so the whole video retimes when narration changes. Remotion's `calculateMetadata` sums the scenes into the composition length.

### 4.5 Audio mix

Narration clips play at their scene starts. `public/music.mp3` plays under the whole video at low volume, ducked further while narration plays, with a fade-out over the last two seconds. If `public/music.mp3` is absent, the video renders without music. Sound effects from `public/sfx/` are placed at beat cues only when the files exist.

### 4.6 Visual system

- Cool neutral carbon/graphite canvas (`#09090c` with subtle crimson radial studio backlight), crisp dark-graphite panels (`#121318` windows, `#1a1c24` elevated overlapping cards, `#282b37` slate borders, `#9499ad` muted slate), high-chroma vivid red accents (`#ef233c` / `#ff3b5c` / `#ffe4e8`), and cool emerald-mint (`#34d399`) for passing checks and diffs.
- Signature `GenosIcon`: ANSI QWERTY `G → E → N → O → S` polyline (`1.45:1` Preset A, `viewBox="0 0 256 184"`, thin `3.2` stroke, `#ef233c → #ff3b5c → #ffe4e8` red-to-white gradient, soft crimson glow, zero vertex dots, zero box, zero keyboard/letters), laser-traced into lockup with `genOS`.
- Type: Inter for display and dialogue box, JetBrains Mono for terminal and file text, both SIL OFL, loaded through `@remotion/google-fonts`.
- Motion: zero-bounce expo-out `snap()` entrances and critically damped `pop()`, curved cubic-Bezier fiber-optic `Beam` traces, one camera move per beat at most, and no flashing faster than three times per second.
- Dialogue box: single-line typewriter panel in the bottom band (`y >= 860`, lines `<= 51` characters), fading out cleanly without overlapping scene content.

### 4.7 Outputs and commands

| Command | Result |
|---|---|
| `npm run dev` | Remotion Studio preview |
| `npm run voice` / `npm run voice -- --check` | Generate or check narration clips |
| `npm test` | `node --test scripts/` |
| `npm run typecheck` | `tsc --noEmit` |
| `npm run render` | `out/genos.mp4` |
| `npm run thumbnail` | Renders the `Thumbnail` still and copies it to `video/thumbnail.png` (committed) |

**Committed:** source, `public/voice/` (clips and manifest), `video/thumbnail.png`. A clean checkout renders without an ElevenLabs key. **Not committed:** `node_modules/`, `out/`, music, sound effects.

### 4.8 README

After the human uploads `out/genos.mp4` to YouTube and provides the URL, the README gets a hero directly under the badges: `video/thumbnail.png` as an image linking to the YouTube video. No README change happens before a real URL exists.

## 5. Brain changes

- **New system `brain/systems/Showcase.md`** (from `SYSTEM.md`), indexed in `brain/systems/README.md`. Invariants: `video/script.ts` is the only home of narration text; `video/` never ships in the genOS package; when the kickoff or shutdown flow, the brain file names, or the install command change, re-check the script and re-render.
- **`50_ROADMAP.md` M7:** Systems set to `Showcase`; this spec linked; the completion criteria in section 7 added.
- **`30_DECISIONS.md`:** DEC-021 records the showcase video choices (code-rendered with Remotion in an unshipped `video/`, ElevenLabs narration with a committed voice cache, YouTube hosting with a README thumbnail).

## 6. Verification

1. `npm test`: `voice-lib` unit tests pass (hash stability, manifest diff, alignment-to-words), written test-first.
2. `npm run voice -- --check` exits 0.
3. `npm run typecheck` exits 0.
4. `npm run render` succeeds; the composition is 1920×1080, 30 fps, and 60–90 s long.
5. A still is rendered at the midpoint of each scene and inspected for layout, caption fit, and contrast.
6. `uv build` once; the sdist and wheel file lists contain nothing under `video/`.
7. The human watches `out/genos.mp4` and approves it.

## 7. Completion criteria added to M7

1. `video/` renders `out/genos.mp4`: 1920×1080, 30 fps, 90–130 s, the eleven scenes in section 3, dark-red HUD theme, game-style typewriter dialogue box with blips, committed ElevenLabs beat effects, and optional music.
2. The voice cache is committed, and a clean checkout renders without an ElevenLabs key.
3. `video/thumbnail.png` is committed, and the README hero links it to the uploaded YouTube video (depends on the human's upload and URL).
4. The genOS sdist and wheel contain no `video/` files.
5. `brain/systems/Showcase.md` exists and is indexed.
6. The human approves the final video.

## 8. Risks

- **Staleness:** the video shows 4.2.x commands and files. The `Showcase` invariant makes the re-render trigger explicit; the narrow story (kickoff, shutdown, handoff, install) keeps churn low.
- **Remotion license:** free for individuals and companies of up to three people; a larger organization rendering it needs a Remotion company license.
- **ElevenLabs terms and cost:** generating narration uses the human's plan credits, and plan terms govern attribution and commercial use of the audio; the human confirms them before publishing.
- **Music license:** the human confirms the Flow track's terms allow use in a public YouTube video.
- **Repository size:** voice clips add roughly 1–2 MB, and the thumbnail well under 1 MB; the MP4 itself is never committed.
