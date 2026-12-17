# Decisions

Authoritative decision log. AI records entries; humans approve intent-affecting decisions.
See `AGENTS.md` → Ownership.

Record a decision when intent, architecture, or constraints change in a way future agents cannot infer from runtime environment or source code.

**ID format:** `DEC-001`, `DEC-002`, …  
**Status:** `proposed` | `accepted` | `superseded` | `rejected`

Do not duplicate implementation details. Link to systems or runtime paths when useful.
Keep the Index in sync with entries below. Do not leave blank placeholder rows.

---

## Index

| ID | Status | Date | Title |
|----|--------|------|-------|
| DEC-001 | accepted | 2026-11-09 | Plain-Text Keyword Command Architecture |
| DEC-002 | accepted | 2026-11-10 | Timeless 3-Tier Model Guidance |
| DEC-003 | accepted | 2026-11-09 | Hard Persona Gate and Ponytail Restraint Filter |
| DEC-004 | accepted | 2026-11-09 | Dual-Method Framework Auto-Updater with Strict Brain Shielding |
| DEC-005 | accepted | 2026-11-10 | Copy-Pasteable Execution Handoff Blocks |
| DEC-006 | accepted | 2026-11-10 | Graphify Code Topology Integration |
| DEC-007 | accepted | 2026-11-10 | Zero-App Agency Agents Auto-Installer & Clean Core |
| DEC-008 | accepted | 2026-11-10 | Verify-First & Plan-Gated Framework Updater |
| DEC-009 | accepted | 2026-11-12 | Automatic Workforce Gap Check & Kernel Subcommand Routing |
| DEC-010 | accepted | 2026-11-12 | Codebase-Aware Graphify Recommendation in Setup & Update |
| DEC-011 | accepted | 2026-11-16 | Downstream genOS Sidecar Git Isolation |
| DEC-012 | accepted | 2026-11-17 | Mandatory Recommended Execution Designation & Ephemeral Scratch Isolation |
| DEC-013 | accepted | 2026-11-17 | Critical Evaluation of Human Proposals |
| DEC-014 | accepted | 2026-12-12 | Sidecar Tracks the Runtime Kernel |
| DEC-015 | accepted | 2026-12-12 | Lean Kernel with On-Demand Protocol Homes and a BOOT Overhead Budget |
| DEC-016 | accepted | 2026-12-13 | genos-cli Package Bundles the Kernel and Updates from It |
| DEC-017 | accepted | 2026-12-13 | Old Installs Finish Upgrading in a Second Pass |
| DEC-018 | accepted | 2026-12-13 | SHUTDOWN Moves to Its Own Protocol Home |
| DEC-019 | accepted | 2026-12-13 | Agency Installs Record the Catalog Commit |
| DEC-020 | accepted | 2026-12-14 | Brownfield Digest Has One Home and a Coverage Check |
| DEC-022 | accepted | 2026-12-14 | Showcase Audio Is Generated Blips, Not Narration |
| DEC-021 | superseded | 2026-12-14 | Showcase Video Rendered from Code, Outside the Package |
| DEC-023 | accepted | 2026-12-15 | Non-Blocking 24h-Cached PyPI Update Discovery |
| DEC-024 | accepted | 2026-12-17 | File Ownership for Scope Checks, and One Commit per Batch Task |
| DEC-025 | accepted | 2026-12-17 | One Brain Format, with Progress Scoped to the Branch |

---

## Template

```markdown
### DEC-XXX: Title
- **Status:** proposed
- **Date:** YYYY-MM-DD
- **Reason:**
- **Impact:**
- **Supersedes:** none
```

---

## Decisions

<!-- Entries go below. Newest first preferred. -->

### DEC-025: One Brain Format, with Progress Scoped to the Branch
- **Status:** accepted
- **Date:** 2026-12-17
- **Reason:** `20_PROGRESS.yaml` holds one session, so two branches (two people, or one person with two agents) lose each other's handoff on merge, and both can pick the same next `DEC` / `TASK` number without Doctor noticing.
- **Impact:**
  - genOS has no team mode and no separate team brain. The active progress file is `brain/progress/<branch>.yaml` when it exists, otherwise `20_PROGRESS.yaml`.
  - IDs are allocated across all known branches, and duplicates fail Doctor. The entry that has not been merged yet is the one that is renumbered.
  - Conflicts in the decision log and backlog are resolved at landing. Git's `merge=union` is rejected: it silently undid a finished task and an accepted decision in testing.
  - A decision binds the team when its branch merges. The project owner approves intent, program-level roadmap, workforce and kernel changes.
  - Design, evidence and rejected alternatives: `docs/superpowers/specs/2026-12-17-m10-team-collaboration-design.md`.
- **Supersedes:** none

### DEC-024: File Ownership for Scope Checks, and One Commit per Batch Task
- **Status:** accepted
- **Date:** 2026-12-17
- **Reason:** 4.3 let one in-scope system authorize edits to files another system also owns, and let a batch commit code while its brain update stayed uncommitted.
- **Impact:**
  - The most specific Runtime Reference decides who owns a file. Systems that list it equally specifically share it, and all of them must be in `systems_in_scope`. A file nobody lists is not authorized.
  - In a batch, the scope check is mandatory and runs on the staged snapshot. A task is done only when one commit holds its code, tests and brain updates.
  - A transaction journal, stack inventory profiles and namespaced agent IDs were considered and not built (see the M9 plan).
- **Supersedes:** none

### DEC-023: Non-Blocking 24h-Cached PyPI Update Discovery
- **Status:** accepted
- **Date:** 2026-12-15
- **Reason:** After Day 0 `genos init`, most sessions happen exclusively in AI chat (`kickoff`, `shutdown`, `doctor`) rather than the terminal CLI, so users have no visibility when a new genOS release ships. Conversely, users who installed `genos-cli` globally via `pipx` or `uv tool` can get a false "Already up to date" from `genos update` because it compares against its own older bundled kernel. Update checks must never touch `brain/` or dirty `git status`, must never add bytes to `AGENTS.md` BOOT overhead ([[30_DECISIONS|DEC-015]]), and must never run in pre-commit hooks, CI, or offline Sanity Gates. Human-approved 2026-12-15.
- **Impact:** `guides/scripts/doctor.py` owns stdlib PyPI version discovery (`https://pypi.org/pypi/genos-cli/json`, 1.5 s timeout, 24 h TTL cache in OS user cache dir `%LOCALAPPDATA%/genos`, `~/Library/Caches/genos`, `${XDG_CACHE_HOME:-~/.cache}/genos`, or `GENOS_CACHE_DIR`), opt-in via `--check-update` (`--no-check-update` to suppress). Skips immediately on `--template`, truthy `CI`, or truthy `GENOS_NO_UPDATE_CHECK`; network/cache errors fail silently and never alter exit codes. Comparing cached `latest` against live local `AGENTS.md` silences notices immediately after an upgrade. Wired into on-demand `guides/prompts/workflow-kickoff.md` and `guides/prompts/doctor.md` (0 BOOT overhead bytes), interactive TTY `genos doctor`, and `genos update` (warning when PyPI has a release newer than `plan.bundled`). `hook.py`, `workflow-shutdown.md`, `workflow-batch.md`, and CI remain 100% offline. Owned by [[Kernel]] and [[Updater]].
- **Supersedes:** none

### DEC-022: Showcase Audio Is Generated Blips, Not Narration
- **Status:** accepted
- **Date:** 2026-12-14
- **Reason:** The burned-in word-by-word captions already carry the whole message, and many viewers watch muted. Game-style dialogue blips (one per caption word) fit the video's chat/terminal look, and drop the ElevenLabs key, voice cache, voice-id setup and voice licensing. Human-approved on 2026-12-14 after Tasks 1-8 of the M7 plan. Amended the same day after the human's preview review: word-by-word captions pulled attention from the visuals and per-word blips sounded unlike games, so dialogue became a typewriter text box and the beat effects came from ElevenLabs.
- **Impact:** Keeps DEC-021 except its audio: no ElevenLabs narration and no voice cache. The blip is the human's own game UI sound (`video/assets/sfx/type-blip.wav`, chosen 2026-12-14), resampled by a script in `video/` into four slightly varied pitches; beat effects (whoosh, pop, tick) were generated once with ElevenLabs sound generation (`video/scripts/sfx-eleven.mjs`, key from the environment) and committed as `video/assets/sfx/*.wav`. `npm run sfx` derives `video/public/sfx/` from these committed sources, so renders need no key. Dialogue is one short line per scene in a game-style text box that types out character by character, blipping every few letters while it types and falling silent once the line is complete; the text lives only in `video/src/script.ts`. Music stays human-supplied, gitignored and optional. The rest of DEC-021 stands: Remotion in root `video/`, never in the sdist or wheel; YouTube upload by the human; `video/thumbnail.png` as README hero. Owned by [[Showcase]].
- **Supersedes:** DEC-021

### DEC-021: Showcase Video Rendered from Code, Outside the Package
- **Status:** superseded
- **Date:** 2026-12-14
- **Reason:** M7 needs a visual that shows a new user the genOS workflow. A YouTube video shown as a README thumbnail reaches visitors where they land (GitHub cannot embed a player; PyPI renders no video). Rendering from code keeps it re-renderable when the workflow changes. Human-approved with the M7 spec on 2026-12-14.
- **Impact:** A Remotion project in root `video/` renders a ~75 s 16:9 motion-graphics video; `video/src/script.ts` is the only home of its narration. ElevenLabs narration is generated with the human's key from the environment and cached in `video/public/voice/` (committed), so renders need no key. Music is human-supplied and gitignored. The MP4 is uploaded to YouTube by the human and never committed; `video/thumbnail.png` is the README hero. `video/` never ships in the genOS sdist or wheel. Owned by [[Showcase]].
- **Supersedes:** none

### DEC-020: Brownfield Digest Has One Home and a Coverage Check
- **Status:** accepted
- **Date:** 2026-12-14
- **Reason:** A genOS install into a mature codebase has no systematic digest. `setup-init.md` covers it in one sentence ("scan the source … and reverse-engineer them into starter `brain/systems/*.md`"); nothing checks coverage or limits size; BOOT step 11 proposes systems only from `00_PROJECT`, `50_ROADMAP` and `30_DECISIONS`, never from code; and an existing install with thin systems has no way to re-digest. Human-approved with the M6 plan (decision gates D1-D3) on 2026-12-14.
- **Impact:**
  - One protocol home, `guides/prompts/digest.md` (DEC-015 style). `setup-init.md` Phase 1 step 4, a `kickoff digest` route in `workflow-kickoff.md`, and AGENTS.md BOOT step 11 (when source code exists) only point to it.
  - `guides/scripts/doctor.py --coverage` lists each source area (a top-level directory with tracked code files, plus direct children of `src/`, `lib/`, `packages/`, `apps/`, `services/`, `cmd/`, `internal/`) that no system file's Runtime References names and that `## Excluded Paths` in `brain/systems/README.md` does not list with a reason. It exits 1 and lists the uncovered areas. A system covers an area by naming the area or any path inside it; a container with code directly in it (e.g. `src/main.rs`) is itself an area, covered by naming the container or one of those direct files; an exclusion must name the area exactly.
  - A new `digest` checker stage, and checker-graded live runs on a pinned open-source codebase, prove the protocol before release 4.2.
- **Supersedes:** none

### DEC-019: Agency Installs Record the Catalog Commit
- **Status:** accepted
- **Date:** 2026-12-13
- **Reason:** `install_agent.py` fetched the catalog's moving `main`, so two installs of one agent could differ and neither recorded what it got (TASK-009 F12). Human-approved with the M5 plan (decision gate D2) on 2026-12-13.
- **Impact:** The installer resolves `--ref` (default `main`) to a commit SHA, fetches the persona from that SHA, and writes `source=msitarzewski/agency-agents/<rel>@<sha>` in the provenance marker; `--ref <sha>` reinstalls it. `PROVENANCE_PREFIX` is unchanged, so older markers still count. Profiles keep `/blob/main/` URLs.
- **Supersedes:** none

### DEC-018: SHUTDOWN Moves to Its Own Protocol Home
- **Status:** accepted
- **Date:** 2026-12-13
- **Reason:** SHUTDOWN had two homes, `AGENTS.md` and `guides/prompts/workflow-shutdown.md`, and they had diverged: only the prompt file set `last_updated` and verified completion criteria, and only `AGENTS.md` refused to activate a next milestone with `_TBD_` criteria. BOOT overhead was within 295 bytes of the 32 KiB budget ([[30_DECISIONS|DEC-015]]; 437 when M5 was planned), and BOOT never needs the SHUTDOWN details. Human-approved with the M5 plan (decision gate D1) on 2026-12-13.
- **Impact:** The SHUTDOWN protocol (State Updates, Sanity Gate, Post-Gate, advancing milestones) moves verbatim from `AGENTS.md` into `guides/prompts/workflow-shutdown.md`, its only home, plus what only the old prompt file had: set `last_updated`, verify every completion criterion before `done` (the `_TBD_` guard stays), the session report contents, and no implementation source edits. `AGENTS.md` keeps a short SHUTDOWN section and a Commands row naming that file. The `genos-shutdown` skill and rule, `.cursor/rules/genos.mdc`, `guides/guide.md`, `workflow-kickoff.md`, `workflow-batch.md`, `doctor.py`, [[Kernel]], and test docstrings point to it; `test_kernel_layout.py` enforces the one home. BOOT overhead drops by about 3.8 KB. Amends the [[30_DECISIONS|DEC-015]] Impact list of protocol homes.
- **Supersedes:** none

### DEC-017: Old Installs Finish Upgrading in a Second Pass
- **Status:** accepted
- **Date:** 2026-12-13
- **Reason:** Up to 3.3 the update protocol lived in each project's own `AGENTS.md`, so a 3.x install upgrades with an outdated file list, misses files added later, and never fixes the shielded sidecar `.gitignore`, which before [[30_DECISIONS|DEC-014]] kept the kernel out of git. Upstream reaches an old install only through files its updater copies and rereads, and every 3.x updater rereads the new `AGENTS.md`. Human-approved 2026-12-13; v1/v2 out of scope.
- **Impact:** `AGENTS.md` BOOT step 1 checks for 4.x kernel files and, if any is missing, runs the upstream `update.md`. `doctor.py` reports an incomplete upgrade and a pre-DEC-014 sidecar `.gitignore`; `--fix` appends the missing allowlist lines (custom lines kept). `genos update` accepts 3.0/3.1 kernels. Changelog upgrade steps become reference only.
- **Supersedes:** none

### DEC-016: genos-cli Package Bundles the Kernel and Updates from It
- **Status:** accepted
- **Date:** 2026-12-13
- **Reason:** M4.3 needs one-command install and upgrade. `genos` is taken on PyPI, so the package is `genos-cli` (console scripts `genos` and `genos-cli`). Bundling the kernel into the wheel with hatchling `force-include` keeps this repository the only copy, and updating from the bundled kernel needs no download code and installs exactly the files a release tested. Human-approved at M4.3 kickoff, along with skipping a devops Agency agent (DEC-007 clean core).
- **Impact:** `init` copies the bundled kernel, scaffolds `brain/` from `templates/brain/`, and never overwrites existing files. `update` (`uvx genos-cli@latest update`) syncs only shipped files, honors the Strict Shield List, and refuses downgrades; `guides/prompts/update.md` stays for migrations from genOS 3.1 and older. Package version equals the `AGENTS.md` Framework Version; a matching `v*` tag publishes to PyPI through trusted publishing.
- **Supersedes:** none

### DEC-015: Lean Kernel with On-Demand Protocol Homes and a BOOT Overhead Budget
- **Status:** accepted
- **Date:** 2026-12-12
- **Reason:** A BOOT read ~100 KB (~25k tokens) before any work. `AGENTS.md` was 42 KB, ~19 KB of which were protocols used by only one command, and BOOT read all of `30_DECISIONS.md`, which grows with every decision. The Update and Batch protocols also had two homes (`AGENTS.md` and `guides/prompts/`), and Bootstrapping duplicated `guides/guide.md`. The M4 spec's rule of reading every decision linked from an in-scope system would have saved nothing here, because this repository's in-scope systems link all 14 decisions. Approved by the human at M4.2 kickoff on 2026-12-12.
- **Impact:**
  - Each on-demand protocol gets one home, reusing existing files instead of a new `guides/protocols/` folder: Framework Update → `guides/prompts/update.md` (still self-contained for legacy pastes); Autonomous Batch → `guides/prompts/workflow-batch.md`; Doctor details → new `guides/prompts/doctor.md`; kickoff routing, Hard Persona Gate detail, and Model & Session Guidance → `guides/prompts/workflow-kickoff.md`; Bootstrapping → `guides/guide.md`. The `AGENTS.md` Commands table names the file to read before each command, and the lifecycle skills and rules point to the same files.
  - BOOT reads the `30_DECISIONS.md` Index plus every `proposed` entry. An `accepted` entry is opened only when the task touches it; system files already carry each decision's effect as invariants.
  - `brain/systems/README.md` is navigation only. System authoring guidance moves to `guides/guide.md` → Systems.
  - `doctor.py --budget` measures BOOT overhead (the BOOT read set minus `systems_in_scope` files, which each session chooses and which do not grow with history) and fails above 32 KiB. Sizes are counted with CRLF normalized to LF, so Linux and Windows checkouts agree (approved by the human on 2026-12-12 when a CRLF checkout measured 521 bytes more). This repository's CI enforces it; downstream CI may opt in.
  - Trade-offs accepted: `kickoff`, `doctor`, `batch`, and `update` now read one more file, and skipping that read degrades the command (mitigated by "read before executing" wording and `test_kernel_layout.py`). Index-first loading can miss a relevant accepted decision that no system file cites.
  - Rejected alternatives: a new `guides/protocols/` folder (it would make a third copy of Update and Batch); capping the full read set at 40 KB (CI would fail whenever a session scoped more systems).
  - Delivered by M4.2 in [[50_ROADMAP.md]]. Governed by [[Kernel]] and [[Updater]].
- **Supersedes:** none

### DEC-014: Sidecar Tracks the Runtime Kernel
- **Status:** accepted
- **Date:** 2026-12-12
- **Reason:** The DEC-011 sidecar allowlist (`/*`, `!/brain/`, `!/.gitignore`) left `genOS/AGENTS.md` and every runtime file untracked. A fresh clone of a downstream project therefore had a brain but no kernel: root `CLAUDE.md` pointed at a missing file, the installed framework version was unrecorded, and a bad `update` could not be rolled back with git. This broke the cross-machine half of the zero-history recovery goal. Found by the 2026-12-11 workflow audit; human approved the recommendation on 2026-12-12.
- **Impact:**
  - `templates/sidecar.gitignore` allowlist extends to the runtime kernel set: `AGENTS.md`, `CHANGELOG.md`, `LICENSE`, `THIRD_PARTY_NOTICES.md`, `guides/`, `integrations/`, `profiles/`, plus `brain/` and `.gitignore`. Setup-only scaffolding (`templates/`, `README.md`) stays ignored.
  - Sidecar installs create a root `AGENTS.md` pointer (or append one to an existing root `AGENTS.md`) so Antigravity and Codex auto-load the kernel; `.cursor/rules/genos.mdc` names both root and `genOS/` locations.
  - Trade-offs accepted: framework updates now appear as diffs in downstream commits (auditable, revertible); teammates on different genOS versions see merge conflicts in `AGENTS.md` instead of silently diverging; roughly 150 KB of markdown is added to downstream repos.
  - Rejected alternative: tracking only a version string and re-fetching the kernel after clone. It needs network access, and Tier 1 IDEs would boot without a kernel until the fetch ran.
  - Delivered by M3 in [[50_ROADMAP.md]]. Governed by [[Kernel]] and [[Updater]].
- **Supersedes:** none (amends the [[30_DECISIONS|DEC-011]] allowlist; DEC-011's goal of keeping setup scaffolding out of downstream commits still holds)

### DEC-013: Critical Evaluation of Human Proposals
- **Status:** accepted
- **Date:** 2026-11-17
- **Reason:** AI agents consistently defaulted to agreeing with human proposals without critically evaluating risks, trade-offs, or alternatives — a known sycophancy failure mode. In observed sessions, this led to implementing flawed approaches (e.g., baking platform-specific model names into cross-IDE handoff blocks), only to walk them back 1–2 messages later after the agent itself identified the issue it should have caught upfront.
- **Impact:**
  - Added a `## Critical evaluation of proposals` section to `AGENTS.md` requiring agents to state at least one concrete risk, trade-off, or alternative before agreeing with any proposal that changes how the system works (architecture, workflow, protocol, tool choice, scope).
  - Explicitly requires "I checked for [X, Y, Z] and found none" when no issues exist — silence is not evaluation.
  - Scoped to decision points only (not routine tasks) to avoid performative deliberation on trivial requests.
  - Governed by [[Kernel]].
- **Supersedes:** none

### DEC-012: Mandatory Recommended Execution Designation & Ephemeral Scratch Isolation
- **Status:** accepted
- **Date:** 2026-11-17
- **Reason:** In multi-session handoffs, AI planners frequently output multiple copy-pasteable execution command blocks without explicitly designating which method was recommended for the specific plan, forcing operators to ask follow-up questions in chat. Additionally, ephemeral execution scratch (.superpowers/ review packages and briefs, .claude/ telemetry and session caches, .worktrees/) and root AI harness files frequently leaked into git repositories during commits.
- **Impact:**
  - Mandated that planners must evaluate task independence and codebase constraints, explicitly designate exactly ONE execution method as `(Recommended)` with a 1-sentence rationale, and present that recommended command block first and prominent.
  - Added universal ignore rules for ephemeral execution scratch (`.superpowers/`, `.claude/`, `*.tmp`) to root `.gitignore` and `templates/project-root.gitignore`.
  - Updated Day 0 setup (`setup-init.md`) to verify root repository hygiene and provide an optional AI harness isolation path so downstream projects can track only project code and `genOS/brain/`.
  - Governed by [[Kernel]] and [[Skills]].
- **Supersedes:** none

### DEC-011: Downstream genOS Sidecar Git Isolation
- **Status:** accepted
- **Date:** 2026-11-16
- **Reason:** Downstream projects embedding genOS as a sidecar (`genOS/`) experienced repository clutter and merge conflicts because git recursively tracked all framework scaffolding (`guides/`, `profiles/`, `templates/`, `integrations/`, `AGENTS.md`, etc.). In downstream projects, only `genOS/brain/` represents project-specific semantic truth.
- **Impact:** Added `templates/sidecar.gitignore` with strict allowlist rules (`/*`, `!/brain/`, `!/.gitignore`). Automated sidecar git isolation in Day 0 setup (`setup-init.md`) by verifying and deploying `genOS/.gitignore` when genOS is in a subfolder. Updated 1-prompt auto-install workflows and manual setup in `guides/guide.md` and `README.md` to copy the template, and provided cleanup commands (`git rm -r --cached`) for existing repositories. Governed by [[Kernel]] and [[Updater]].
- **Supersedes:** none

### DEC-010: Codebase-Aware Graphify Recommendation in Setup & Update
- **Status:** accepted
- **Date:** 2026-11-12
- **Reason:** In greenfield vs mature repos, users onboarding to genOS with existing codebases were not prompted to map code topology unless they manually read optional setup docs. Pure prose manuscripts or blank repos do not need AST graphs, but hybrid code + paper or mature code repositories benefit immensely from pre-mapped call graphs during planning ([[30_DECISIONS|DEC-006]]).
- **Impact:** Keyed Graphify recommendation off actual codebase presence in Day 0 setup (`setup-init.md`), framework `update` (`AGENTS.md`, `guides/prompts/update.md`), and `kickoff tooling` without adding new commands or scripts; preserved approval gate, local `--code-only`, zero brain contamination, and verify-first short-circuit; scoped hybrid repos to code paths while ignoring prose/manuscript folders; governed by [[Updater]], [[Skills]], and [[Kernel]].
- **Supersedes:** none

### DEC-009: Automatic Workforce Gap Check & Kernel Subcommand Routing
- **Status:** accepted
- **Date:** 2026-11-12
- **Reason:**
  While genOS v3.2 established the Hard Persona Gate ([[30_DECISIONS|DEC-003]]) and zero-dependency Agency Agents installer ([[30_DECISIONS|DEC-007]]), workforce audits were only executed during initial project setup (`integrations/agency_agents.md`) and relied on static intent (`[[00_PROJECT.md]]`, `[[50_ROADMAP.md]]`). As active development progressed, new domain disciplines (e.g., security audits, accessibility, payment integrations, statistics) emerged in active milestones or user intent without being caught until human operators manually noticed the gap. Furthermore, while `guides/prompts/workflow-kickoff.md` supported `kickoff workforce` and `kickoff tooling` prompts, they lacked native routing in `AGENTS.md` `## Commands` and `### Kickoff Smart Routing`.
- **Impact:**
  - Wired native kernel routing in `AGENTS.md` for `kickoff workforce` (progress-based workforce re-audit) and `kickoff tooling` (MCP server configuration refresh) without introducing new top-level commands, preserving the 6 canonical plain-text commands ([[30_DECISIONS|DEC-001]]).
  - Enforced an automatic **Workforce Gap Check** within the Hard Persona Gate during every `kickoff`: compares active milestone, `systems_in_scope`, and user intent against `[[60_AGENTS.md]]` (including Deferred Agents); if an uncovered discipline emerges, the agent queries `guides/scripts/install_agent.py --list <keyword>` and seeks explicit human approval before planning.
  - Expanded project audit scope in `integrations/agency_agents.md` to evaluate live execution state (`[[20_PROGRESS.yaml]]`'s `working_on` and `systems_in_scope`) and active `brain/systems/*.md` documents.
  - Formalized workforce lifecycle management: promoting `Deferred Agents` when their designated milestone activates and retiring completed Milestone Agents under mandatory human approval.
  - Governed by [[Workforce]] and [[Kernel]].
- **Supersedes:** none

### DEC-008: Verify-First & Plan-Gated Framework Updater
- **Status:** accepted
- **Date:** 2026-11-10
- **Reason:**
  Blindly overwriting framework files during `update` offered no drift verification, no short-circuit when already up to date, and failed on legacy `v1`/`v2` repositories whose old `AGENTS.md` lacked Doctor/Update rules, left obsolete prompts behind, or missed repository-root `CLAUDE.md`/`.agents/`/`.cursor/` wiring.
- **Impact:**
  - Added a `> **Framework Version:** 3.2` marker in `AGENTS.md`.
  - Upgraded `AGENTS.md` and `guides/prompts/update.md` to a self-contained 5-phase flow: Read-Only Fetch -> Verify Drift (stop cleanly if current) -> Propose Upgrade & Migration Plan and Wait for Approval -> Apply Approved Core Updates + Obsolete Prompt Pruning + Root Bootstrapping -> Run Doctor using the newly updated `AGENTS.md`.
  - Preserved strict Brain, custom profile, and project Agency Agent shielding ([[30_DECISIONS|DEC-004]], [[30_DECISIONS|DEC-007]]).
  - Aligned `.agents/skills/genos-update/SKILL.md`, `.cursor/rules/genos-update.mdc`, `[[Updater]]`, `README.md`, and `guides/guide.md`.
- **Supersedes:** none

### DEC-007: Zero-App Agency Agents Auto-Installer & Clean Core
- **Status:** accepted
- **Date:** 2026-11-10
- **Reason:**
  Previously, onboarding domain specialist agents into genOS required users to download and run the third-party Agency Agents desktop application, followed by manual format conversions. Furthermore, repository checkouts carried 14 project-specific `.mdc` rule leftovers from earlier game development projects, polluting non-game codebases and conflating core framework rules with downstream project agents.
- **Impact:**
  - Built a zero-dependency Python 3 stdlib auto-installer (`guides/scripts/install_agent.py`) supporting catalog search (`--list`), repo-root autodetection, and dual-target installation into `.agents/skills/<slug>/SKILL.md` and `.cursor/rules/<slug>.mdc`.
  - Preserved upstream persona markdown verbatim with safely quoted YAML frontmatter.
  - Retained the human approval gate: AI agents audit project requirements and recommend agents, but cannot install without explicit human consent.
  - Purged 14 project-specific `.mdc` leftovers from `.cursor/rules/`, establishing a clean core repository containing only framework-essential rules (`genos*`, `ponytail`, `graphify`).
  - Implemented update shielding across `AGENTS.md` and `guides/prompts/update.md`: future framework updates refresh core rules/skills only and strictly preserve project-installed Agency Agents.
  - Governed by [[Workforce]], [[Updater]], and [[Kernel]].
- **Supersedes:** none

### DEC-006: Graphify Code Topology Integration
- **Status:** accepted
- **Date:** 2026-11-10
- **Reason:** In large or sprawling codebases, navigating call chains and calculating blast radius with standard text search (`grep`, file globs) requires multiple tool turns and high token usage. Pre-mapped local AST call graphs accelerate pre-planning exploration without context rot.
- **Impact:** Integrated Graphify (PyPI `graphifyy[mcp]`, CLI `graphify extract . --code-only` / `graphify update .`, MCP `graphify-mcp --graph graphify-out/graph.json`) as an optional Pre-Planning Code Topology Hook during `kickoff`. Added `.agents/skills/graphify/SKILL.md`, `.cursor/rules/graphify.mdc`, and `profiles/templates/mcp-graphify.json` plus `recommended_mcps` across stack profiles. Enforced zero Brain contamination (graph artifacts stay in `graphify-out/`, gitignored, never in `brain/`), explicit `--code-only` offline privacy, mandatory Grep confirmation for string/asset references and `INFERRED` edges, and silent fallback to native text tools when Graphify is unconfigured.
- **Supersedes:** none

### DEC-005: Copy-Pasteable Execution Handoff Blocks
- **Status:** accepted
- **Date:** 2026-11-10
- **Reason:**
  In multi-session AI software development, context window degradation is the leading driver of instruction drift, forgotten invariants, and subtle hallucination. While genOS mandates cold-start session resets after planning via [[20_PROGRESS.yaml]], human operators frequently experienced friction transitioning between the planning session and the fresh execution session. Manually formulating the execution command often resulted in omitted execution flags (e.g., omitting subagent workflows or failing to pass the exact plan path).
- **Impact:**
  - Planners must conclude every `kickoff` plan with copy-pasteable execution command blocks.
  - Standard copy-pasteable command formats are supported:
    1. Standard sequential execution: `kickoff execute the approved plan: <path-to-plan>`
    2. Subagent-driven execution: `kickoff execute the approved plan: <path-to-plan> using subagent-driven-development`
    3. Subagent-driven execution with tier routing: `kickoff execute the approved plan: <path-to-plan> using subagent-driven-development; Flagship for design tasks and all reviewers, Balanced for known-cause fixes, Fast only for mechanical steps` (uses DEC-002 timeless tiers for cross-IDE resilience)
  - Eliminates human friction when transitioning between a Flagship model session (planning) and a fresh execution session.
  - Formalized in `AGENTS.md` under Model & Session Guidance; integrated into [[Kernel]] and [[Workforce]].
- **Supersedes:** none

### DEC-004: Dual-Method Framework Auto-Updater with Strict Brain Shielding
- **Status:** accepted
- **Date:** 2026-11-09
- **Reason:**
  Downstream projects adopting genOS require a seamless, automated method to receive framework enhancements (`AGENTS.md`, `guides/`, official `profiles/`, `.agents/skills/`, `.cursor/rules/`) as genOS evolves. However, downstream projects are cloned or installed in varying environments: some track upstream git remotes (`origin` or `upstream`), while others are standalone repos or extracted archives without git remote tracking. Most critically, any framework updater must guarantee zero data loss or overwrite of the project's living brain files or custom code.
- **Impact:**
  - Implemented the `update` command protocol with dual-method framework fetching:
    1. Git remote fetch if tracking `verdenef/genOS`.
    2. GitHub main release zip archive download and unpack (`_genOS_Update/`) for non-tracking projects.
  - Enforced strict brain shielding: the updater MUST NEVER touch or overwrite `brain/` (`[[00_PROJECT.md]]`, `[[20_PROGRESS.yaml]]`, `[[30_DECISIONS.md]]`, `[[40_BACKLOG.md]]`, `[[50_ROADMAP.md]]`, `[[60_AGENTS.md]]`, and `brain/systems/*.md`), `.obsidian/`, custom `profiles/`, or user source code.
  - Automatically runs the Doctor Diagnostic Checklist immediately post-update to verify brain integrity.
  - Governed by [[Updater]] and [[Kernel]].
- **Supersedes:** none

### DEC-003: Hard Persona Gate and Ponytail Restraint Filter
- **Status:** accepted
- **Date:** 2026-11-09
- **Reason:**
  Autonomous AI agents frequently hallucinate compliance with specialized roles or skip restraint principles during planning, causing bloated architectures, unnecessary dependencies, and premature abstractions. Agents often rely on generic training data rather than adhering to repo-specific skills and constraints.
- **Impact:**
  - Enforced the **Hard Persona Gate (Pre-Planning)** in the `kickoff` protocol: agents MUST read `[[60_AGENTS.md]]`, physically open and read active agent rule definition files (`.cursor/rules/<agent>.mdc` or `.agents/skills/<agent>/SKILL.md`) before formulating a plan, and cite 2-3 governing rules.
  - Integrated the **Ponytail Restraint Filter**: agents must explicitly evaluate the Ladder of Restraint (Rung 1: YAGNI -> Rung 2: Reuse existing code -> Rung 3: Stdlib/primitives -> Rung 4: Minimal one-liner) to prune unnecessary complexity before proposing implementation plans.
  - Prevents over-engineering, enforces codebase minimalism, and aligns multi-agent operations with project standards.
  - Enforced across [[Kernel]], [[Workforce]], and [[Skills]].
- **Supersedes:** none

### DEC-002: Timeless 3-Tier Model Guidance
- **Status:** accepted
- **Date:** 2026-11-10
- **Reason:**
  Hardcoding specific model release identifiers (such as `claude-3-5-sonnet-20241022` or `gpt-4o-2024-08-06`) directly into framework rules leads to rapid obsolescence as model vendors release updates every few months. Additionally, different phases of development exhibit drastically different reasoning requirements: planning and kickoff require deep reasoning; implementation requires fast, standard code generation; and shutdown, doctor, or status audits only need lightweight verification.
- **Impact:**
  - Replaced hardcoded model strings with a timeless 3-tier capability model:
    1. **Flagship / Deep Reasoning Tier:** High reasoning effort / thinking mode for `kickoff`, architectural planning, and autonomous `batch`. Always requires a new session.
    2. **Balanced / Standard Tier:** Standard reasoning for daily feature implementation, iterative coding, and debugging. Continued session allowed if context remains clean.
    3. **Fast / Lightweight Tier:** Minimal overhead for `shutdown`, `doctor`, and `status`.
  - Added explicit cross-platform mapping across Claude Desktop/Code, Antigravity/Gemini, and Cursor/OpenAI in `AGENTS.md`.
  - Enforced the rule that fresh sessions are always preferred over context compaction.
  - Managed by [[Kernel]] and referenced by [[Workforce]].
- **Supersedes:** none

### DEC-001: Plain-Text Keyword Command Architecture
- **Status:** accepted
- **Date:** 2026-11-09
- **Reason:**
  Prior workflows relied on users typing slash-commands (e.g. `/kickoff`), pasting verbose workflow prompt files from `guides/prompts/`, or using IDE-specific `@`-mentions. This created user friction, required memorizing complex paths, and caused compatibility issues across diverse IDEs (Antigravity, Cursor, Claude Code, Codex) that support different command syntaxes.
- **Impact:**
  - Replaced prompt-pasting with 6 first-class plain-text keyword commands: `kickoff`, `shutdown`, `doctor`, `status`, `batch`, and `update`.
  - Commands are detected case-insensitively at the beginning of user messages (`<command>` or `<command> <user intent>`).
  - Optional user intent following a command (e.g., `kickoff add login flow`) automatically scopes session execution while preserving full BOOT sequence and roadmap validation.
  - Preserved backward compatibility with `@`-mentions for prompt files in `guides/prompts/`.
  - Documented as core command loop in `AGENTS.md` and managed by [[Kernel]].
- **Supersedes:** none
