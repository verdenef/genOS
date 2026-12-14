# M7 Full-Capabilities Showcase Video Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Expand the 75 s genOS showcase video into an 11-scene (`110 s`, `3300` frames at 30 fps) neutral-carbon + vivid-red HUD product showcase covering brownfield digest, Obsidian wikilinks, specialist personas, Graphify AST topology, Ponytail restraint, tiered SDD/batch + QA loop, Sanity Gate budget, cross-IDE handoff, shielded updates + hooks, 7 stack profiles, and root/sidecar install, then render and verify the final MP4, thumbnail, clean-clone, and packaging boundary.

**Architecture:** All dialogue lines, scene durations, and SFX beat cues stay centralized in `video/src/script.ts`. Task 1 upgrades `theme.ts` and shared components from muddy maroon/salmon to cool neutral carbon surfaces (`#09090c` / `#121318` / `#1a1c24`) with high-chroma vivid crimson (`#ef233c` / `#ff3b5c`) and emerald-mint (`#34d399`), plus subtle crimson radial studio backlighting and specular card rims. Three focused new scenes (`Digest.tsx`, `Stack.tsx`, `Shield.tsx`) and targeted upgrades to existing scenes reuse those primitives, `snap()` / critically damped `pop()` in `anim.ts`, and curved cubic-Bezier `Beam` traces. Pure unit tests (`node --test`) verify scene lengths, frame layout (`3300` frames), dialogue box width (`<= 51` chars / `<= 1486 px`), typing tail (`>= 1.5 s`), and deterministic blip pacing before Remotion renders stills and `out/genos.mp4`.

**Tech Stack:** Remotion 4.0.549, React 19, TypeScript 5.9, Node 24 (`node --test`), committed WAV SFX (`video/assets/sfx/`), Python (`uv build` packaging check).

## Global Constraints

- **Palette:** Cool neutral carbon/graphite surfaces (`video/src/theme.ts`: `bg: '#09090c'`, `panel: '#121318'`, `panelElevated: '#1a1c24'`, `panelBorder: '#282b37'`, `dot: '#3d4152'`, `text: '#f4f5f8'`, `muted: '#9499ad'`) with high-chroma vivid red hero accents (`crimson: '#ef233c'`, `crimsonDark: '#991b1b'`, `crimsonSoft: '#ff3b5c'`, `rose: '#ffe4e8'`) and cool emerald-mint (`green: '#34d399'`) for passing checks/diffs. Never use muddy maroon-tinted neutrals (`#0b0608`, `#150b0e`, `#3a1a22`, `#a3858e`), washed-out salmon (`#f87171`), `theme.blue`, `theme.teal`, or navy/cyan hex values anywhere in `video/src/`.
- **Signature `GenosIcon`:** Preset A (`1.45:1` ANSI QWERTY `G → E → N → O → S` polyline in `viewBox="0 0 256 184"`: `M 116 92 L 44 17.44 L 164 166.56 L 236 17.44 L 20 92`). Thin clean line (`strokeWidth={3.2}`, round caps/joins, `#ef233c → #ff3b5c → #ffe4e8` horizontal gradient, `stdDeviation="3.2"` red glow, subtle `0.22` halo), zero vertex dots, zero box, zero keyboard wireframe or letters. Animated via brief red laser-trace flash (`pathLength={1}`) in `Wordmark` (`Reveal`, `Cta`), static in `Thumbnail`.
- **Motion & Connectors:** Zero-bounce `snap()` expo-out curves and critically damped `pop()`; curved cubic-Bezier fiber-optic `Beam` traces; no zoom-out scale slams or tilted rubber stamps.
- **Layout Safe Zone:** All scene visuals stay at or above `y = 820` (`DialogueBox` occupies `y >= 860`). Keep `BrainPanel` at 4 core rows (`570 px`) so `Shutdown` and `Thumbnail` never overflow.
- **Single Source of Truth:** Dialogue lines, scene lengths, and SFX cues live only in `video/src/script.ts`. Every `line` must be `<= 51` characters (`estimatedWidth <= 1486 px`) and finish typing `>= 1.5 s` before its scene ends, with no `> 4` alternating two-pitch blip runs (`blips.test.ts`).
- **Audio:** Reuse committed `video/assets/sfx/{type-blip,whoosh,pop,tick}.wav` (`npm run sfx -- --check` must pass). Zero ElevenLabs API calls; never print, log, or write `ELEVENLABS_API_KEY`.
- **Accuracy (`brain/systems/Showcase.md`):** Keep `"any agent that can read your repo"` wording; generic window frames only; commands match genOS 4.2.1; never invent a YouTube URL.
- **Git:** Commit per task on `main`. Do not push.

---

### Task 1: Neutral-Carbon Surfaces, Vivid-Red Accent Overhaul & `GenosIcon`

**Files:**
- Create: `video/src/icon.ts`
- Create: `video/src/icon.test.ts`
- Create: `video/src/components/GenosIcon.tsx`
- Modify: `video/package.json` (add `src/icon.test.ts` to `"test"` script)
- Modify: `video/src/theme.ts`
- Modify: `video/src/Main.tsx`
- Modify: `video/src/components/Window.tsx`
- Modify: `video/src/components/PlanCard.tsx`
- Modify: `video/src/components/BrainPanel.tsx`
- Modify: `video/src/components/DialogueBox.tsx`
- Modify: `video/src/components/Stamp.tsx`
- Modify: `video/src/components/Wordmark.tsx`
- Modify: `video/src/Thumbnail.tsx`
- Modify: `video/src/scenes/Build.tsx`

- [ ] **Step 1: Write failing geometry tests in `video/src/icon.test.ts` (TDD red)**
  - Add `src/icon.test.ts` to `video/package.json` `"test"` script.
  - Test `GENOS_ICON_POINTS` (`G, E, N, O, S`), `GENOS_ICON_VIEWBOX` (`0 0 256 184`), and `GENOS_ICON_PATH`:
    - Verifies exact 5-vertex polyline order (`G → E → N → O → S`), exact ANSI X rank ordering (`S.x < E.x < G.x < N.x < O.x`), row Y rank ordering (`E.y === O.y < G.y === S.y < N.y`), and `~1.45:1` bounding-box aspect ratio (`Math.abs(width / height - 1.45) < 0.02`).
  - Run `npm test` from `video/` to confirm failure before implementing `icon.ts`.
- [ ] **Step 2: Create `video/src/icon.ts` and `video/src/components/GenosIcon.tsx`**
  - `video/src/icon.ts`:
    - `export const GENOS_ICON_VIEWBOX = '0 0 256 184';`
    - `export const GENOS_ICON_POINTS = [{k:'G',x:116,y:92},{k:'E',x:44,y:17.44},{k:'N',x:164,y:166.56},{k:'O',x:236,y:17.44},{k:'S',x:20,y:92}] as const;`
    - `export const GENOS_ICON_PATH = 'M 116 92 L 44 17.44 L 164 166.56 L 236 17.44 L 20 92';`
  - `video/src/components/GenosIcon.tsx`:
    - Renders SVG (`viewBox={GENOS_ICON_VIEWBOX}`) using `useId()` for unique `<linearGradient>` (`#ef233c` 0%, `#ff3b5c` 60%, `#ffe4e8` 100%) and `<filter>` (`<feGaussianBlur stdDeviation="3.2" />` merged behind `SourceGraphic`) IDs.
    - Supports `at?: number` (defaults to `-10` static): when `t < at`, returns empty spacer box; draws via `pathLength={1}`, `strokeDasharray="1"`, `strokeDashoffset={1 - snap(t, at, 0.52)}`, with a brief laser-flash boost (`flash = at < 0 ? 0 : ease(t, at, 0.14) * (1 - ease(t, at + 0.28, 0.32))`) raising the `strokeWidth={8}` `#ef233c` under-halo opacity from `0.22` to `0.58`. Core line stays thin (`strokeWidth={3.2}`, `strokeLinecap="round"`, `strokeLinejoin="round"`), zero vertex dots, zero outer box, zero keyboard/letters.
- [ ] **Step 3: Replace muddy maroon neutrals and salmon accents in `video/src/theme.ts`**
  - Update `theme` to cool carbon/graphite surfaces + high-chroma pure crimson + cool emerald-mint:
    ```ts
    export const theme = {
      bg: '#09090c',
      panel: '#121318',
      panelElevated: '#1a1c24',
      panelBorder: '#282b37',
      dot: '#3d4152',
      text: '#f4f5f8',
      muted: '#9499ad',
      crimson: '#ef233c',
      crimsonDark: '#991b1b',
      crimsonSoft: '#ff3b5c',
      rose: '#ffe4e8',
      green: '#34d399',
      red: '#fb7185',
      sans: inter.fontFamily,
      mono: mono.fontFamily,
    };
    ```
- [ ] **Step 4: Add studio backlight, specular surface separation, and `[GenosIcon] genOS` lockup**
  - `video/src/Main.tsx`: add a non-interactive radial studio backlight layer behind the scene `<Sequence>` list (`background: 'radial-gradient(ellipse 75% 55% at 50% 38%, rgba(239, 35, 60, 0.09) 0%, rgba(153, 27, 27, 0.03) 45%, transparent 72%)'`, `pointerEvents: 'none'`).
  - `video/src/components/Window.tsx`: add subtle title-bar fill (`background: 'rgba(255,255,255,0.025)'`) and top specular rim (`inset 0 1px 0 rgba(255,255,255,0.06)` in `boxShadow`, keeping highlight glow `rgba(239,35,60,${0.5 * highlight})`).
  - `video/src/components/PlanCard.tsx`: use `background: theme.panelElevated`, `border: '1.5px solid #343848'`, and `boxShadow: '0 32px 80px rgba(0,0,0,0.72), inset 0 1px 0 rgba(255,255,255,0.08)'` so overlapping cards cleanly lift off `Terminal`.
  - `video/src/components/BrainPanel.tsx`: give inactive file rows `background: theme.panel` + `boxShadow: 'inset 0 1px 0 rgba(255,255,255,0.04)'` and active read/write rows high-chroma crimson (`rgba(239,35,60,...)` / `rgba(255,59,92,...)`) glow.
  - `video/src/components/DialogueBox.tsx`, `video/src/components/Stamp.tsx`, `video/src/scenes/Build.tsx`: replace remaining maroon gradient bases (`rgba(28,13,18,...)` / `rgba(22,11,14,...)`) with neutral carbon gradients (`rgba(26,28,36,0.96)` → `rgba(16,17,23,0.96)`) and update `Stamp` / `Build` green borders/glows to match `#34d399`.
  - `video/src/components/Wordmark.tsx`: pair `<GenosIcon at={at} width={Math.round(size * 0.96)} />` cleanly to the left of `genOS` (`display: 'flex', alignItems: 'center', gap: Math.round(size * 0.14)`), and in `video/src/Thumbnail.tsx` adjust `Wordmark` (`size={136} x={365} y={230}`) so `[GenosIcon] genOS` has clean margin before `BrainPanel`.
- [ ] **Step 5: Verify tests, typecheck, and visually inspect comparison stills**
  - Run from `video/`: `npm test; npm run typecheck`.
  - Render comparison stills for `kickoff` (`npx remotion still GenosShowcase out/stills/kickoff.png --frame=671`), `hook-full` (`--frame=174`), `reveal` (`--frame=255`), and `thumbnail` (`npx remotion still Thumbnail out/stills/thumbnail-preview.png`), and inspect all four via `read_file` to confirm crisp neutral-carbon separation, vivid red accents, and exact `GenosIcon` thin red-to-white gradient laser trace.
- [ ] **Step 6: Commit Task 1 on `main` (do not push)**
  - `git add video/package.json video/src/icon.ts video/src/icon.test.ts video/src/components/GenosIcon.tsx video/src/theme.ts video/src/Main.tsx video/src/components/Window.tsx video/src/components/PlanCard.tsx video/src/components/BrainPanel.tsx video/src/components/DialogueBox.tsx video/src/components/Stamp.tsx video/src/components/Wordmark.tsx video/src/Thumbnail.tsx video/src/scenes/Build.tsx`
  - `git commit -m "feat(video): neutral carbon surfaces, vivid red accents, and G-E-N-O-S signature icon"`

---

### Task 2: 11-Scene Script, Timing Contract & Scene Registry (`110 s` / `3300` frames)

**Files:**
- Modify: `video/src/script.test.ts`
- Modify: `video/src/timing.test.ts`
- Modify: `video/src/script.ts`
- Create: `video/src/scenes/Digest.tsx`
- Create: `video/src/scenes/Stack.tsx`
- Create: `video/src/scenes/Shield.tsx`
- Modify: `video/src/scenes/index.ts`

- [ ] **Step 1: Update `video/src/script.test.ts` and `video/src/timing.test.ts` with the 11-scene (`3300` frames / `110 s`) contract**
  - In `video/src/script.test.ts`:
    - Update `'the video runs 60–90 s'` → `'the video runs 90–130 s'` asserting `total >= 90 && total <= 130`.
    - Update `'each scene has one short dialogue line'` to check the exact 11 `[id, line]` pairs:
      1. `['hook', 'Your AI forgets everything.']`
      2. `['reveal', 'genOS gives your project a brain.']`
      3. `['digest', 'Existing repo? kickoff digest maps every system.']`
      4. `['kickoff', 'Type kickoff. It reads the brain and plans.']`
      5. `['stack', 'Personas, AST call graphs, and senior restraint.']`
      6. `['build', 'Tiered subagents build, test, and audit each task.']`
      7. `['shutdown', 'Type shutdown. Sanity Gate saves clean state.']`
      8. `['handoff', 'Next day. New IDE. It picks up where you left off.']`
      9. `['shield', 'Upgrade anytime. Your brain stays 100% shielded.']`
      10. `['anywhere', 'Any agent that reads your repo. 7 stack profiles.']`
      11. `['cta', 'One command. Root or sidecar. Never start at zero.']`
    - Update `'scene lengths are unchanged'` to `[7, 8, 11, 11, 12, 12, 10, 12, 11, 9, 7]`.
  - In `video/src/timing.test.ts`:
    - Update `'SCENES lay out to 2250 frames (75 s) at 30 fps'` → `'SCENES lay out to 3300 frames (110 s) at 30 fps'` asserting `last.from + last.durationInFrames === 3300`.
- [ ] **Step 2: Run `npm test` from `video/` to confirm tests fail (TDD red)**
  - Expected: FAIL on `script.test.ts` and `timing.test.ts`.
- [ ] **Step 3: Update `video/src/script.ts` with `SceneId`, `SCENES` (11 scenes, `110 s`), and beat cues**
  - `SceneId`: `'hook' | 'reveal' | 'digest' | 'kickoff' | 'stack' | 'build' | 'shutdown' | 'handoff' | 'shield' | 'anywhere' | 'cta'`.
  - Use these scene durations and `sfx` cues:
    - `hook` (`7 s`): `pop` at `4.0`, `4.6`, `5.2`
    - `reveal` (`8 s`): `whoosh` at `0.2`, `pop` at `2.0`, `tick` at `4.5`
    - `digest` (`11 s`): `whoosh` at `0.4`, `tick` at `2.6`, `tick` at `3.2`, `tick` at `3.8`, `pop` at `6.4`
    - `kickoff` (`11 s`): `whoosh` at `6.0`
    - `stack` (`12 s`): `tick` at `1.0`, `tick` at `3.4`, `tick` at `5.8`, `whoosh` at `7.4`, `pop` at `8.2`
    - `build` (`12 s`): `tick` at `1.2`, `tick` at `2.4`, `tick` at `3.6`, `tick` at `4.6`, `pop` at `5.0`
    - `shutdown` (`10 s`): `pop` at `5.0`
    - `handoff` (`12 s`): `whoosh` at `0.0`, `whoosh` at `1.5`
    - `shield` (`11 s`): `whoosh` at `1.2`, `tick` at `3.6`, `pop` at `6.5`
    - `anywhere` (`9 s`): `pop` at `1.5`, `tick` at `4.0`
    - `cta` (`7 s`): `pop` at `2.4`, `whoosh` at `3.4`
- [ ] **Step 4: Create typed placeholder scenes `Digest.tsx`, `Stack.tsx`, `Shield.tsx` and register in `video/src/scenes/index.ts`**
  - Each placeholder exports `const <Name>: FC = () => <AbsoluteFill />;` and is mapped in `SCENE_COMPONENTS`.
- [ ] **Step 5: Run `npm test` and `npm run typecheck` from `video/`**
  - Expected: all unit tests pass (`0` failed, including `dialogue.test.ts` width/tail checks and `blips.test.ts` anti-sing-song checks) and `tsc --noEmit` exits `0`.
- [ ] **Step 6: Commit Task 2 on `main` (do not push)**
  - `git add video/src/script.ts video/src/script.test.ts video/src/timing.test.ts video/src/scenes/index.ts video/src/scenes/Digest.tsx video/src/scenes/Stack.tsx video/src/scenes/Shield.tsx`
  - `git commit -m "feat(video): expand script and scene contract to 11-scene 110s full showcase"`

---

### Task 3: Onboarding & Brownfield Digest + Obsidian Graph (`Reveal.tsx`, `Digest.tsx`)

**Files:**
- Modify: `video/src/scenes/Reveal.tsx`
- Implement: `video/src/scenes/Digest.tsx`

- [ ] **Step 1: Upgrade `video/src/scenes/Reveal.tsx` (`8 s`)**
  - Shift `Wordmark` to `y={195}` (`size={190}`) and `BrainPanel` to `x={675} y={330} w={570} appearAt={2.0}` (keeping `BrainPanel` at 4 core rows).
  - At `t = 4.5` (`snap(t, 4.5, 0.38)` + `ease(t, 4.5, 0.16)`), glide in a centered bottom row (`top: 760`) of 3 subtle dark-red pills (`40_BACKLOG.md`, `60_AGENTS.md`, `systems/*.md`) with `fontFamily: theme.mono`, staying safely above `DialogueBox` (`y >= 860`).
- [ ] **Step 2: Implement `video/src/scenes/Digest.tsx` (`11 s`)**
  - Left column (`x=110, y=120, w=560, h=640`): `Terminal` titled `"Claude Code"` with lines:
    - `{at: 0.4, text: 'kickoff digest', kind: 'cmd'}`
    - `{at: 1.4, text: 'Scanning src/auth, src/api, src/db…', kind: 'out'}`
    - `{at: 4.5, text: 'Approved 3 systems → brain/systems/', kind: 'ok'}`
  - Right column (`x=720, y=120, w=1100, h=460`): `Window` titled `"Obsidian Graph · brain/systems/"` rendering a clean SVG node-and-edge graph (`[[Auth]]`, `[[Api]]`, `[[Database]]`, `[[DEC-020]]`, `[[M6]]`) whose nodes illuminate at `2.6`, `3.2`, `3.8`, `4.6` s via `snap()`, connected by subtle crimson `[[wikilink]]` edges.
  - Three curved `Beam` traces from the left terminal (`x=670, y=280`) to the 3 system nodes in the graph at `2.6`, `3.2`, `3.8` s (`color={theme.crimsonSoft}`).
  - Bottom-right verification card (`at={6.4}`, aligned beneath the graph): `<Stamp text="doctor --coverage · 100% mapped ✓" at={6.4} x={720} y={606} w={1100} />`.
- [ ] **Step 3: Verify tests, typecheck, and visually inspect stills for `reveal` and `digest`**
  - Run from `video/`: `npm test; npm run typecheck`.
  - Render stills for `reveal` (at `30 * 7 + 30 * 5.8 = 384`) and `digest` (at `30 * 15 + 30 * 7.5 = 675`), inspect both PNGs with `read_file` to verify zero overlap, crisp alignment, and dark-red HUD consistency.
- [ ] **Step 4: Commit Task 3 on `main` (do not push)**
  - `git add video/src/scenes/Reveal.tsx video/src/scenes/Digest.tsx`
  - `git commit -m "feat(video): add brownfield digest and Obsidian graph scene"`

---

### Task 4: 5-Layer Pre-Planning Stack & Tiered SDD/QA Build (`Kickoff.tsx`, `Stack.tsx`, `Build.tsx`)

**Files:**
- Modify: `video/src/scenes/Kickoff.tsx`
- Implement: `video/src/scenes/Stack.tsx`
- Modify: `video/src/scenes/Build.tsx`

- [ ] **Step 1: Upgrade `video/src/scenes/Kickoff.tsx` (`11 s`)**
  - Add `{at: 3.4, text: 'BOOT budget: 28.7 / 32 KiB ✓', kind: 'out'}` before `Active milestone: M2 · Auth flow` (`at: 4.3`) and `Plan saved: docs/plans/m2-auth.md` (`at: 5.1`), keeping the `PlanCard` slide-in at `at={6.0}`.
- [ ] **Step 2: Implement `video/src/scenes/Stack.tsx` (`12 s`)**
  - Left column (`x=110, w=860`): 3 stacked dark-red HUD gate cards (`height: 170`, `y = 140, 340, 540`) revealed sequentially via `snap()`:
    1. `at=1.0`: **1 · Workforce Persona Gate** (`60_AGENTS.md` · `install_agent.py` — *domain rules read from disk, clean core*)
    2. `at=3.4`: **2 · Graphify AST Topology** (`--code-only` offline call graph — *callers, callees & blast radius*)
    3. `at=5.8`: **3 · Ponytail Restraint** (`YAGNI → Reuse → Stdlib` — *prunes bloat before coding*)
  - Right column (`x=1100, y=140, w=710, h=570`): `Window` titled `"Execution Handoff · 3-Tier Routing"` entering at `7.4 s` (`snap(t, 7.4, 0.42)`), displaying the 3 timeless tier rows (`Flagship` → Plan & Architecture; `Balanced` → SDD / Daily Build; `Fast` → Shutdown & Doctor) plus a bottom copy-pasteable `kickoff execute the approved plan: …` mono chip (`at=8.2`).
  - Curved `Beam` traces (`x=970 → x=1100`) firing from each gate card into the routing window at `7.4`, `7.65`, `7.9` s.
- [ ] **Step 3: Upgrade `video/src/scenes/Build.tsx` (`12 s`)**
  - Keep `PlanCard` at `x=180, y=150, w=820` with ticks `[1.2, 2.4, 3.6, 4.6]` and scrolling `auth.ts` diff `Window` on the right (`x=1100, y=150, w=740, h=600`).
  - Replace the single bottom badge with two sleek status pills (`y=520`) + the `✓ 12 tests passed · QA Approved` HUD card (`y=624, at=5.0`):
    - Pill 1 (`x=180, at=0.8`): `Builder · Balanced Tier (TDD)`
    - Pill 2 (`x=600, at=3.2`): `QA Auditor · Review ✓` (green border)
    - Card (`x=180, w=820, at=5.0`): `<Stamp text="12 tests passed · QA Approved ✓" at={5.0} x={180} y={620} w={820} />` (reusing `Stamp` cleanly — zero duplicate card CSS!).
- [ ] **Step 4: Verify tests, typecheck, and visually inspect stills for `kickoff`, `stack`, `build`**
  - Run from `video/`: `npm test; npm run typecheck`.
  - Render stills for `kickoff` (`frame = 30 * 26 + 30 * 8 = 1020`), `stack` (`frame = 30 * 37 + 30 * 9 = 1380`), `build` (`frame = 30 * 49 + 30 * 8 = 1710`) and inspect via `read_file`.
- [ ] **Step 5: Commit Task 4 on `main` (do not push)**
  - `git add video/src/scenes/Kickoff.tsx video/src/scenes/Stack.tsx video/src/scenes/Build.tsx`
  - `git commit -m "feat(video): add 5-layer planning stack and tiered SDD/QA build visuals"`

---

### Task 5: Sanity Gate Budget, Shielded Updates, Stack Profiles & Sidecar CTA (`Shutdown.tsx`, `Handoff.tsx`, `Shield.tsx`, `Anywhere.tsx`, `Cta.tsx`)

**Files:**
- Modify: `video/src/scenes/Shutdown.tsx`
- Implement: `video/src/scenes/Shield.tsx`
- Modify: `video/src/scenes/Anywhere.tsx`
- Modify: `video/src/scenes/Cta.tsx`
- (Check `video/src/scenes/Handoff.tsx` — verify all cues fit within `12 s`)

- [ ] **Step 1: Upgrade `video/src/scenes/Shutdown.tsx` (`10 s`)**
  - Add `{at: 2.2, text: 'doctor.py brain --budget: 28.7 / 32 KiB ✓', kind: 'out'}` before `session_summary` (`at: 3.3`), keeping `<Stamp text="Sanity Gate ✓" at={5.0} x={BRAIN.x} y={606} w={570} />`.
- [ ] **Step 2: Implement `video/src/scenes/Shield.tsx` (`11 s`)**
  - Left column:
    - `Terminal` titled `"genos-cli"` at `x=110, y=130, w=960, h=470` with lines:
      - `{at: 0.4, text: 'uvx genos-cli@latest update', kind: 'cmd'}`
      - `{at: 1.6, text: 'Kernel drift: v4.1 → v4.2.1 (dry-run plan)', kind: 'out'}`
      - `{at: 3.6, text: 'pre-commit hook + doctor --fix: 0 errors', kind: 'ok'}`
      - `{at: 4.8, text: 'Shielded: brain/, .obsidian/, custom agents', kind: 'ok'}`
    - `<Stamp text="Kernel Updated · Brain Intact ✓" at={6.5} x={110} y={626} w={960} />`
  - Right column:
    - Glowing crimson **Strict Brain Shield** frame (`x=1196, y=130, w=614, h=580`, rounded border `2px solid theme.crimson`, pulsing softly on `t >= 1.2`) wrapping `<BrainPanel x={1218} y={180} w={570} />` plus a top shield header badge `STRICT BRAIN SHIELD · 0 FILES TOUCHED`.
    - Incoming update `Beam` (`from={{x: 1070, y: 360}} to={{x: 1192, y: 360}} at={1.2} dur={0.6}`) stopping right at the shield's outer edge.
- [ ] **Step 3: Upgrade `video/src/scenes/Anywhere.tsx` (`9 s`) and `video/src/scenes/Cta.tsx` (`7 s`)**
  - In `Anywhere.tsx`: add `'7 Stack Profiles'` highlighted pill (crimson accent border + subtle crimson glow, `at=4.0`) to the chips row alongside `Markdown`, `YAML`, `Git`, `Obsidian` (keep total chip row centered and well within `1920 px`).
  - In `Cta.tsx`: update terminal line to `{at: 0.4, text: 'uvx genos-cli init --sidecar', kind: 'cmd'}` plus `{at: 1.5, text: 'or at repo root: uvx genos-cli init', kind: 'out'}` (`Terminal` height `260` so both fit cleanly).
- [ ] **Step 4: Verify tests, typecheck, and visually inspect stills for `shutdown`, `handoff`, `shield`, `anywhere`, `cta`**
  - Run from `video/`: `npm test; npm run typecheck`.
  - Run `npm run stills` and inspect `shutdown.png`, `handoff.png`, `shield.png`, `anywhere.png`, and `cta.png` with `read_file`.
- [ ] **Step 5: Commit Task 5 on `main` (do not push)**
  - `git add video/src/scenes/Shutdown.tsx video/src/scenes/Shield.tsx video/src/scenes/Anywhere.tsx video/src/scenes/Cta.tsx`
  - `git commit -m "feat(video): add shielded updates scene, stack profiles, and sidecar CTA"`

---

### Task 6: Full 110 s Render, Thumbnail, Clean-Clone Check, Packaging Check & Human Approval Gate

**Files:**
- Create/Update: `video/thumbnail.png` (committed)
- Update on human URL: `README.md`, `brain/systems/Showcase.md`, `brain/20_PROGRESS.yaml`, `brain/50_ROADMAP.md`

- [ ] **Step 1: Run full unit + SFX + typecheck suite from `video/`**
  - `npm run sfx -- --check` (`SFX OK: 7 files`)
  - `npm test` (`0` failures)
  - `npm run typecheck` (exit `0`)
- [ ] **Step 2: Render all 11 stills, `video/thumbnail.png`, and full `out/genos.mp4`**
  - `npm run stills` — visually check all remaining stills (`hook.png`, `reveal.png`, etc.).
  - `npm run thumbnail` — inspect `video/thumbnail.png` via `read_file` to confirm dark-red palette and clean 1280×720 layout.
  - `npm run render` — verify `out/genos.mp4` via `npx remotion ffprobe -v error -show_entries stream=codec_type,codec_name,width,height,r_frame_rate,nb_frames -of compact out/genos.mp4` (`h264`, `1920x1080`, `30/1` fps, `3300` frames + `aac`).
- [ ] **Step 3: Clean-clone verification (no API key, no `music.mp3`)**
  - Clear `ELEVENLABS_API_KEY` in a subshell/temp env, temporarily move `video/public/music.mp3` out (or test in a clean temp `git clone` with `npm ci`), run `npm run sfx -- --check`, and render frames `0-89` (`npx remotion render GenosShowcase out/clean-check.mp4 --frames=0-89`); restore `music.mp3` and delete `clean-check.mp4` afterward.
- [ ] **Step 4: Python packaging check (`uv build`)**
  - Run `uv build` from repo root and inspect both the `.tar.gz` (sdist) and `.whl` (wheel) file lists (`tar -tzf` / `python -m zipfile -l`) to confirm zero `video/` files ship in either artifact. Remove `dist/` if untracked/clean.
- [ ] **Step 5: Commit `video/thumbnail.png` on `main` (do not push) and await human approval + YouTube URL**
  - `git add video/thumbnail.png`
  - `git commit -m "feat(video): render dark-red README thumbnail"`
  - Present [genos.mp4](file:///d:/GameOS/video/out/genos.mp4) and [thumbnail.png](file:///d:/GameOS/video/thumbnail.png) to the user.
  - **STOP until the user approves `out/genos.mp4` and provides the real YouTube URL (never invent a URL).**
- [ ] **Step 6: Finalize README hero and `Showcase.md` after YouTube URL is provided**
  - Add the clickable hero (`[![genOS Showcase](video/thumbnail.png)](<YOUTUBE_URL>)`) under the badges in `README.md`.
  - Update `brain/systems/Showcase.md` Status to `stable` and verify `doctor.py brain --budget` + `python -m pytest`.
  - Commit (`docs: add README showcase hero and mark Showcase stable`), then run `shutdown` when closing M7.
