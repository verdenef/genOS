# Roadmap

Authoritative long-term development roadmap and **sole source of truth for milestone definitions**.
AI-owned. See `AGENTS.md` → Ownership.

**This file owns:** milestone IDs, objectives, deliverables, completion criteria, dependencies, and lifecycle status.  
**This file does not own:** live session execution state (that is `20_PROGRESS.yaml` only).

Do not copy milestone criteria into Progress or Backlog. Progress stores only `current_milestone` (ID) plus execution RAM.

**Status values:** `planned` | `active` | `done` | `cancelled`

**ID conventions:**
- Program milestones: `M1`, `M2`, … (or named phases: `EVAL`, `RC`, etc.)
- Child milestones: `M1.1`, `M1.2`, … under a parent

---

## Index

| ID | Parent | Status | Title |
|----|--------|--------|-------|
| M1 | — | done | Core Kernel & Brain Architecture (v1 - v2) |
| M2 | — | done | genOS v3 Ergonomics, Superpowers Integration & Self-Hosting |
| M3 | — | done | Workflow Hardening |
| M4 | — | done | Real-World Readiness |
| M4.1 | M4 | done | Enforcement |
| M4.2 | M4 | done | Token Efficiency |
| M4.3 | M4 | done | CLI Distribution |
| M4.4 | M4 | done | Workflow Proof |
| M5 | — | done | Workflow Consistency |
| M6 | — | done | Brownfield Codebase Digest |
| M7 | — | done | Visual Workflow Animation |
| M8 | — | done | genOS 4.3 Reliability & Update Discovery |
| M8.1 | M8 | done | Update Discovery |
| M8.2 | M8 | done | Reliability & Enforcement |
| M9 | — | done | genOS 4.4 Transaction Safety & Execution Integrity |
| M10 | — | active | genOS 4.5 Team Collaboration |
| M10.1 | M10 | done | Unique IDs |
| M10.2 | M10 | done | Branch Progress |
| M10.3 | M10 | active | Coordination |
| M10.4 | M10 | planned | Partner Setup & Proof |

---

## Suggested sequence

`M1` -> `M2` -> `M3` -> `M4` (`M4.1` -> `M4.2` -> `M4.3` -> `M4.4`) -> `M5` -> `M6` -> `M7` -> `M8` (`M8.1` -> `M8.2`) -> `M9` -> `M10` (`M10.1` -> `M10.2` -> `M10.3` -> `M10.4`)

M3 (Workflow Hardening) was inserted before CLI distribution so the CLI does not package broken protocols. The former M3 (Package Distribution) is now M4.

---

## M1 — Core Kernel & Brain Architecture (v1 - v2)

- **Status:** done
- **Objective:** Establish the zero-context-loss Project Brain architecture, single source of truth ownership rules, YAML progress execution RAM, Obsidian wikilink compatibility, and basic Doctor audit.
- **Deliverables & Completion Criteria:**
  - Strict ownership rules defined in `AGENTS.md` eliminating duplicate state across brain files.
  - Project Brain partitioned into intent (`[[00_PROJECT.md]]`), execution RAM (`[[20_PROGRESS.yaml]]`), decisions (`[[30_DECISIONS.md]]`), ad-hoc backlog (`[[40_BACKLOG.md]]`), roadmap (`[[50_ROADMAP.md]]`), and workforce (`[[60_AGENTS.md]]`).
  - Obsidian wikilink compatibility (`[[wikilink]]`) standardized across internal references for Graph View visualization.
  - Automated diagnostic checklist and Doctor protocol validating YAML structure, milestone pointers, and index synchronization.
  - Single source of truth enforcement verified across multiple development sessions.
- **Done when:** Core kernel specification and brain architecture are fully verified, complete, and operating reliably across multiple sessions.

---

## M2 — genOS v3 Ergonomics, Superpowers Integration & Self-Hosting

- **Status:** done
- **Objective:** Overhaul genOS ergonomics with plain-text keyword commands, timeless model tiers, Hard Persona Gate + Ponytail restraint filter, 1-click framework updating with strict Brain shielding, copy-paste execution handoffs, and self-hosted dogfooding.
- **Deliverables:**
  - Plain-text keyword commands (`kickoff`, `shutdown`, `doctor`, `status`, `batch`, `update`) supported with optional user intent directives ([[30_DECISIONS|DEC-001]]).
  - Pre-planning Hard Persona Gate requiring physical inspection of active agent definitions and Ponytail Ladder of Restraint evaluation ([[30_DECISIONS|DEC-003]]).
  - Timeless 3-Tier Model Guidance (Flagship, Balanced, Fast) mapping platform models to cognitive complexity ([[30_DECISIONS|DEC-002]]).
  - Dual-method framework auto-updater (`upstream` git tracking or GitHub release archive) with strict shielding of `brain/` and user files ([[30_DECISIONS|DEC-004]]).
  - Copy-pasteable execution handoff blocks output at planning conclusion for frictionless fresh-session transitions ([[30_DECISIONS|DEC-005]]).
  - Graphify Code Topology Hook ([[30_DECISIONS|DEC-006]]) with dedicated skill and multi-IDE MCP profile presets.
  - Zero-dependency Agency Agents stdlib auto-installer (`guides/scripts/install_agent.py`) fetching approved personas into dual `.agents/skills/` and `.cursor/rules/` formats with clean core repository and update shielding ([[30_DECISIONS|DEC-007]]).
  - Verify-first & plan-gated framework updater (`AGENTS.md` Framework Version `3.2`, self-contained `guides/prompts/update.md`) verifying drift, halting cleanly when current, and supporting legacy `v1`/`v2` migrations after explicit approval ([[30_DECISIONS|DEC-008]]).
  - Automatic Workforce Gap Check during kickoff and native kernel subcommand routing (`kickoff workforce` / `kickoff tooling`) with progress-based lifecycle audits ([[30_DECISIONS|DEC-009]]).
  - Codebase-aware Graphify recommendation during Day 0 setup and framework update for existing codebases with approval-gated local extraction and verify-first short-circuit ([[30_DECISIONS|DEC-010]]).
  - Downstream genOS sidecar Git isolation via nested templates/sidecar.gitignore and Day 0 setup automation ([[30_DECISIONS|DEC-011]]).
  - Mandatory Recommended Execution Designation in kickoff handoffs and ephemeral scratch isolation ([[30_DECISIONS|DEC-012]]).
  - Critical evaluation of human proposals before agreeing — anti-sycophancy principle ([[30_DECISIONS|DEC-013]]).
  - Self-hosted Project Brain in `d:\GameOS` with clean starter templates preserved in `templates/brain/`.
  - Canonical system definitions for `Kernel`, `Updater`, `Skills`, and `Workforce` in `brain/systems/`.
- **Done when:** Self-hosting brain is fully initialized, all canonical systems defined, and passes Doctor with 100% clean check.
- **Closed:** 2026-12-12 — completion criteria were met; remaining workflow gaps found by the 2026-12-11 audit moved to M3.

---

## M3 — Workflow Hardening

- **Status:** done
- **Objective:** Make every genOS command work end-to-end exactly as specified, with deterministic verification, so cold-start recovery no longer depends on the agent improvising or the human remembering to run `shutdown`.
- **Deliverables:**
  - Execution checkpointing: `active_plan` and `working_on` written when execution starts; BOOT reads `git status` / `git log` to detect work done since `last_updated`.
  - Kickoff **Execute** route so `kickoff execute the approved plan: <path>` starts execution instead of re-planning; Hard Persona Gate scoped to agents relevant to the milestone or intent.
  - Kernel-owned `batch` protocol (no circular reference), QA gate wired to `install_agent.py`, Todo-only auto-selection, per-task commits.
  - `workflow-shutdown.md` supports pausing mid-milestone.
  - One milestone schema across `AGENTS.md`, `templates/brain/50_ROADMAP.md`, and this roadmap.
  - Deterministic stdlib validator `guides/scripts/doctor.py` with tests, used by Doctor and the Sanity Gate.
  - Sidecar tracks the runtime kernel and root discovery resolves `genOS/AGENTS.md` ([[30_DECISIONS|DEC-014]]).
  - Updater: path-scoped git apply, no re-adding pruned profiles, `CHANGELOG.md`, Framework Version `3.3`.
  - Data fixes: profile agent IDs, installer provenance, roster categories, Obsidian decision links, broken guide links, duplicate plans.
- **Completion criteria:**
  - `python -m pytest guides/scripts -q` passes with 0 failures.
  - `python guides/scripts/doctor.py brain` exits 0 and `python guides/scripts/doctor.py templates/brain --template` exits 0.
  - Every `recommended_agents` id in `profiles/*/profile.yaml` appears in `python guides/scripts/install_agent.py --list` output.
  - No bare decision wikilinks remain under `brain/` (every decision link uses the `[[30_DECISIONS|DEC-XXX]]` alias form).
  - `AGENTS.md` shows Framework Version `3.3` and `CHANGELOG.md` has a `3.3` entry.
- **Dependencies:** M2
- **Systems:** Kernel, Updater, Skills, Workforce
- **Plan:** `docs/superpowers/plans/2026-12-12-genos-workflow-hardening.md`

---

## M4 — Real-World Readiness

- **Status:** done
- **Objective:** genOS works correctly for users who do not know its rules, keeps per-session token cost bounded, and installs with one command, so it is ready for wide real-world adoption.
- **Deliverables:**
  - Child milestones `M4.1` Enforcement, `M4.2` Token Efficiency, `M4.3` CLI Distribution, and `M4.4` Workflow Proof, delivered in that order.
- **Completion criteria:**
  - `M4.1`, `M4.2`, `M4.3`, and `M4.4` are all `done`.
- **Dependencies:** M3
- **Systems:** Kernel, Updater, Skills, Workforce
- **Spec:** `docs/superpowers/specs/2026-12-12-genos-real-world-readiness-design.md`
- **Deferred:** team collaboration (`TASK-001` in [[40_BACKLOG]]).

---

## M4.1 — Enforcement

- **Status:** done
- **Objective:** Brain integrity is enforced automatically instead of relying on the agent remembering to run Doctor or SHUTDOWN.
- **Deliverables:**
  - `doctor.py --fix` for mechanical, lossless repairs only (missing keys, `null` lists, bare decision links).
  - New `doctor.py` checks: Empty Brain detection and `schema_version` match.
  - Git pre-commit hook that runs `doctor.py` only when `brain/` files are staged and blocks invalid brain commits; installer chains onto existing hooks instead of overwriting them.
  - GitHub Actions CI for this repository plus a copyable downstream workflow template.
  - Day 0 setup and `update` offer hook installation (approval-gated).
- **Completion criteria:**
  - In a temporary repo, an invalid staged brain is blocked, a code-only commit is not blocked, and a valid brain commits.
  - Installing the hook over an existing pre-commit hook preserves and still runs the original.
  - `--fix` is covered by tests and never touches non-mechanical issues.
  - CI passes on this repository.
- **Dependencies:** M3
- **Systems:** Kernel
- **Plan:** `docs/superpowers/plans/2026-12-12-genos-m4.1-enforcement.md`

---

## M4.2 — Token Efficiency

- **Status:** done
- **Objective:** BOOT cost is bounded and no longer grows linearly with project history.
- **Deliverables:**
  - Lean always-loaded `AGENTS.md`. Update, Batch, Doctor details, kickoff routing detail, Model & Session, and Bootstrapping each move to one on-demand home, reusing existing files ([[30_DECISIONS|DEC-015]]): `guides/prompts/update.md`, `guides/prompts/workflow-batch.md`, new `guides/prompts/doctor.md`, `guides/prompts/workflow-kickoff.md`, and `guides/guide.md`. The Commands table names the file to read before each command.
  - Index-first decision loading: BOOT reads the Decisions Index plus any `proposed` entries; `accepted` entries are opened only when the task touches them.
  - `brain/systems/README.md` and its template trimmed to navigation; system authoring guidance moves to `guides/guide.md`.
  - BOOT budget checker (`doctor.py --budget`) enforced in CI.
  - Decision record for the kernel split and a `CHANGELOG.md` entry with upgrade notes (genOS 4.0).
- **Completion criteria:**
  - BOOT overhead for this repository (the BOOT read set excluding `systems_in_scope` files) is at or below 32 KiB (32768 bytes, LF-normalized), checked by `doctor.py --budget` in CI.
  - Every on-demand protocol file named in the Commands table exists, and every moved section has exactly one home (checked by `guides/scripts/test_kernel_layout.py`).
  - `doctor.py` passes on `brain/` and on `templates/brain --template`.
- **Dependencies:** M4.1
- **Systems:** Kernel, Updater, Skills
- **Plan:** `docs/superpowers/plans/2026-12-12-genos-m4.2-token-efficiency.md`

---

## M4.3 — CLI Distribution

- **Status:** done
- **Objective:** One command installs, upgrades, and validates genOS in any repository.
- **Deliverables:**
  - Stdlib-only Python package on PyPI (run via `uvx` or `pipx`) exposing `init [--sidecar]`, `update`, `doctor [--fix]`, and `install-agent`, reusing `doctor.py` and `install_agent.py`.
  - `init` scaffolds `brain/` from `templates/brain/`, the sidecar `.gitignore`, and root discovery pointers (`AGENTS.md`, `CLAUDE.md`, `.cursor/rules/genos.mdc`), and offers the M4.1 hook.
  - Tag-triggered GitHub Actions release to PyPI; package version tracks Framework Version.
- **Completion criteria:**
  - Running the CLI initializer in a fresh directory scaffolds `brain/` from `templates/brain/` and passes `doctor.py --template`.
  - IDE discovery files (`.cursor`, `CLAUDE.md`, `AGENTS.md`) are wired for both root and sidecar installs.
  - An end-to-end `uvx` install-and-init run passes in CI on Windows, macOS, and Linux.
- **Dependencies:** M4.2
- **Systems:** Kernel, Updater, Workforce
- **Plan:** `docs/superpowers/plans/2026-12-13-genos-m4.3-cli-distribution.md`
- **Decision:** [[30_DECISIONS|DEC-016]]

---

## M4.4 — Workflow Proof

- **Status:** done
- **Objective:** Automated evidence that genOS works for a new user, from install through cold-start recovery and update.
- **Deliverables:**
  - CI lifecycle test: root, sidecar, every profile, hook, `doctor --fix`, Agency install, CI template, update.
  - Cold-start agent smoke test with a checker script and a report.
- **Completion criteria:**
  - The lifecycle test passes in CI.
  - Cold-start agents pass the checker for root, sidecar, and a 3.2 upgrade; a fresh `status` matches the brain.
  - Defects found are fixed or in [[40_BACKLOG]].
- **Dependencies:** M4.3, `TASK-004`
- **Systems:** Kernel, Updater, Workforce
- **Plan:** `docs/superpowers/plans/2026-12-13-genos-legacy-upgrade-and-m4.4-workflow-proof.md`
- **Report:** `docs/superpowers/reports/2026-12-13-m4.4-agent-smoke.md`
- **Deferred:** visual workflow animation, until this proof passes (now M7).

---

## M5 — Workflow Consistency

- **Status:** done
- **Objective:** Make the workflow and the genOS side of its integrations (Superpowers, Ponytail, Agency, Graphify, profiles) consistent and proven by agent runs before M7 animates it. Upstream skill and persona text stays verbatim.
- **Deliverables:** an audit plan, fixes (test-first for code), findings in the M4.4 smoke report, a patch release.
- **Completion criteria:**
  - One home per protocol (DEC-015); kernel, prompts, skills, rules, profiles and systems agree; each audit finding is fixed or backlogged with a reason.
  - TASK-008 fixed; installer pinning settled by a decision.
  - Checker-graded CLI runs pass: `kickoff workforce`, milestone-completing SHUTDOWN, Scenario D sidecar, 3.2 second-pass update.
  - Profile agent paths resolve in the live Agency catalog.
  - Graphify `kickoff tooling` runs on a scratch codebase if the human approves installing it, else the human records why it waits.
  - Fixes ship in a patch release.
- **Dependencies:** M4
- **Systems:** Kernel, Updater, Skills, Workforce
- **Approved:** human, 2026-12-13. Cursor/Antigravity discovery out of scope.

---

## M6 — Brownfield Codebase Digest

- **Status:** done
- **Objective:** genOS digests a mature codebase into the brain at Day 0 or later, with checkable coverage and without storing what the code already states.
- **Deliverables:**
  - `digest.md` (`guides/prompts/digest.md`), the only home of the digest protocol, with its three entry points (`setup-init.md` Phase 1 step 4, a `kickoff digest` route, BOOT step 11) only pointing to it.
  - `doctor.py --coverage`, which lists every source area not named in any system file's Runtime References and not excluded in `brain/systems/README.md`.
  - The `digest` checker stage.
  - Live CLI runs on a pinned open-source codebase: a Day 0 brownfield run and a `kickoff digest` run.
  - Release 4.2.
- **Completion criteria:**
  - `digest.md` is the only home, and its three entry points only point to it.
  - `doctor.py --coverage` is tested.
  - Two checker-graded CLI runs on the pinned codebase pass `--stage digest`: a Day 0 brownfield run and a `kickoff digest` run.
  - The fixes ship in release 4.2.
- **Dependencies:** M5
- **Systems:** Kernel
- **Approved:** human, 2026-12-14 (with the plan)
- **Plan:** `docs/plans/2026-12-14-brownfield-digest.md`
- **Report:** `docs/superpowers/reports/2026-12-14-brownfield-digest.md`
- **Closed:** 2026-12-14: genOS 4.2 released (tag v4.2, release workflow green, on PyPI); runs I and J passed `--stage digest` 7/7.

---

## M7 — Visual Workflow Animation

- **Status:** done
- **Objective:** Show a new user how the genOS workflow runs, as a visual animation. The format and scope are set by a design spec the human approves.
- **Deliverables:**
  - A brainstormed design spec under `docs/superpowers/specs/`.
  - The animation that the approved spec defines: a ~110 s 16:9 motion-graphics full-capabilities showcase video rendered from code in `video/`, with a README thumbnail hero.
- **Completion criteria:**
  - The human approves the design spec for the animation. (Done 2026-12-14.)
  - `video/` renders `out/genos.mp4`: 1920×1080, 30 fps, 90–130 s, the spec's eleven scenes, dark-red HUD theme, a game-style typewriter dialogue box with blips, ElevenLabs beat effects, and music ([[30_DECISIONS|DEC-022]]).
  - Generated sound effects are committed, and a clean checkout renders with no API key or human-supplied effects.
  - `video/thumbnail.png` is committed, and the README hero links it to the uploaded YouTube video (depends on the human's upload and URL).
  - The genOS sdist and wheel contain no `video/` files.
  - `brain/systems/Showcase.md` exists and is indexed.
  - The human approves the final video.
- **Dependencies:** M6
- **Systems:** Showcase
- **Approved:** human, 2026-12-13 ("Brainstorm first"); spec approved 2026-12-14 ([[30_DECISIONS|DEC-021]]).
- **Spec:** `docs/superpowers/specs/2026-12-14-genos-showcase-video-design.md`
- **Plan:** `docs/plans/2026-12-14-m7-full-capabilities-video.md`
- **Closed:** 2026-12-15: 126 s showcase video rendered, approved, uploaded (`https://youtu.be/OP-GMA2pxPo`), README hero + genOS icon added, clean-clone and packaging checks verified.

---

## M8 — genOS 4.3 Reliability & Update Discovery

- **Status:** done
- **Objective:** Surface new genOS releases non-intrusively to chat and CLI users, and harden enforcement, recovery, and validation guarantees for release 4.3 without growing BOOT overhead.
- **Deliverables:** Child milestones `M8.1` Update Discovery and `M8.2` Reliability & Enforcement, shipped together as genOS 4.3.
- **Completion criteria:**
  - `M8.1` and `M8.2` are both `done`, BOOT overhead passes `doctor.py brain --budget`, and genOS 4.3 is released.
- **Dependencies:** M7
- **Systems:** Kernel, Updater, Workforce
- **Closed:** 2026-12-15: M8.1 and M8.2 done, BOOT budget passes, genos-cli 4.3 on PyPI (Release run 49423378392).

---

## M8.1 — Update Discovery

- **Status:** done
- **Objective:** Notify chat and CLI users when a newer genOS release is on PyPI without polluting `git status`, bloating `AGENTS.md`, or touching offline hooks/CI ([[30_DECISIONS|DEC-023]]).
- **Deliverables:**
  - 24 h OS-cached PyPI version check (`timeout=1.5s`, silent fail, `CI`/`GENOS_NO_UPDATE_CHECK` guards) and `--check-update` / `--no-check-update` in `guides/scripts/doctor.py`.
  - Interactive TTY auto-check in `genos doctor` and stale-package warning in `genos update`.
  - On-demand `--check-update` wiring in `workflow-kickoff.md` and `doctor.md`.
- **Completion criteria:**
  - `doctor.py --check-update` prints a `NOTICE:` when PyPI has a newer version, exits 0, caches in the OS cache dir for 24 h, skips on `--template`/`CI`/`GENOS_NO_UPDATE_CHECK`, and stays silent offline or when current.
  - Default `doctor.py` (used by `hook.py`, SHUTDOWN, batch, and CI) performs zero update checks.
  - Interactive TTY `genos doctor` checks automatically (`--no-check-update` suppresses) and `genos update` warns when PyPI is newer than the running `genos-cli` bundle.
  - `workflow-kickoff.md` and `doctor.md` pass `--check-update` with 0 bytes added to `AGENTS.md`, and `pytest` + `doctor.py brain --budget` pass.
- **Dependencies:** M7
- **Systems:** Kernel, Updater
- **Spec:** `docs/superpowers/specs/2026-12-15-m8.1-update-discovery-design.md`
- **Plan:** `docs/plans/2026-12-15-m8.1-update-discovery.md`
- **Closed:** 2026-12-15: PyPI update discovery implemented in doctor.py, genos_cli, kickoff/doctor prompts, and system docs; 256 pytest tests and BOOT budget passed.

---

## M8.2 — Reliability & Enforcement

- **Status:** done
- **Objective:** Resolve the 7 verified reliability findings from the 4.2.1 static audit with senior restraint, keeping existing Brain schemas, agent rosters, and the 32 KiB BOOT budget intact.
- **Deliverables:**
  - Pre-commit `hook.py` validates the exact staged Git index snapshot of `brain/` in a temporary directory.
  - `doctor.py` reports structural validation accurately, unifies shared Sanity Gate vs Doctor checklist homes (`TASK-011`), and adds opt-in `--scope` against mapped `Runtime References`.
  - `doctor.py --coverage` includes root-level tracked code files and eligible untracked non-ignored code files (`--others --exclude-standard`).
  - `workflow-batch.md` dispatches a fresh read-only reviewer subagent with `git diff` + criteria where supported and labels `QA Mode` (`independent-subagent` vs `self-review`).
  - `install_agent.py` verifies `source=<repo>/<rel>` provenance before skipping and rejects cross-category or core-skill collisions explicitly without breaking existing slugs.
  - Transactional backup-and-rollback wrapper around `genos init` and `genos update`, plus nonzero exit propagation for failed `genos init --hook` and modified shipped-profile conflict handling.
  - Framework Version `4.3` and `CHANGELOG.md` release notes.
- **Completion criteria:**
  - All 7 reliability items have regression tests (temp Git repos / injected filesystem failures) and `python -m pytest guides/scripts tests -q` passes with 0 failures.
  - `doctor.py brain --budget` and `doctor.py templates/brain --template` exit 0.
  - `AGENTS.md` shows Framework Version `4.3` and `CHANGELOG.md` documents 4.3 changes.
- **Dependencies:** M8.1
- **Systems:** Kernel, Updater, Workforce
- **Plan:** `docs/plans/2026-12-15-m8.2-reliability-enforcement.md`
- **Closed:** 2026-12-15: all 7 items shipped with regression tests (commits 491c1ce..047a5d3, each Flagship-reviewed); 320 pytest passed (3 skipped); `--budget` (31617 / 32768), `--coverage`, `--scope 9c6c983..HEAD` and `templates/brain --template` exit 0; Framework Version 4.3 + CHANGELOG. Extra: shipped-profile hash allowlist (`src/genos_cli/shipped_profiles.json`).

---

## M9 — genOS 4.4 Transaction Safety & Execution Integrity

- **Status:** done
- **Objective:** Installs never write outside the project, a batch never reports work its commit does not contain, and autonomous scope checks fail closed.
- **Deliverables:**
  - `FileTransaction` refuses paths that leave the project root; writes are atomic and `genos init` / `genos update` can be re-run after a killed process.
  - `hook.py install` keeps the original hook active if installation fails.
  - `doctor.py --scope STAGED` and the shared-ownership rule ([[30_DECISIONS|DEC-024]]).
  - `workflow-batch.md` commits code, tests and brain together, never skips scope, and defines how to resume.
  - `--coverage` names the file types it does not inspect.
- **Completion criteria:**
  - Every confirmed finding in the plan's revalidation table has a regression test that failed on 4.3, and `python -m pytest guides/scripts tests -q` passes with 0 failures on Windows and on Ubuntu CI.
  - The cold-reader trial in Task 6 passes.
  - `doctor.py brain --budget` and `doctor.py templates/brain --template` exit 0.
  - `AGENTS.md` shows Framework Version `4.4`, `CHANGELOG.md` documents it, and genOS 4.4 is released.
- **Dependencies:** M8
- **Systems:** Kernel, Updater
- **Plan:** `docs/plans/2026-12-17-m9-transaction-safety-execution-integrity.md`
- **Closed:** 2026-12-17: genOS 4.4 released (tag v4.4 on dae7825, Release run 50004035350, on PyPI). Local Windows: 347 passed, 6 skipped. CI run 50003368647 green on Ubuntu and Windows; symlink and file-mode tests also ran and passed in a local Linux container (CI logs need a sign-in, so its skip list was not read). Cold-reader batch trial passed, and passed again after the wording changed. Two review rounds: no Critical, 7 Important fixed; the last fixes were tested, not re-reviewed. The first CI run (50000317700) failed: an Ubuntu regression (read-only files were replaced) and a Windows test red since 4.3; both fixed in dae7825. Not covered: power loss, and paths changed by another process mid-write.

---

## M10 — genOS 4.5 Team Collaboration

- **Status:** active
- **Objective:** Several people, branches or agents can work on one project without losing state, reusing IDs or drifting apart, while a solo project on its default branch works as before ([[30_DECISIONS|DEC-025]]).
- **Deliverables:** Child milestones `M10.1` to `M10.4`, released as genOS 4.5.
- **Completion criteria:**
  - `M10.1` to `M10.4` are all `done`.
  - A 4.4 brain without duplicate IDs, on its default branch, passes the new Doctor unchanged.
  - BOOT overhead passes `doctor.py brain --budget`, and genOS 4.5 is released with its changelog.
- **Dependencies:** M9
- **Systems:** Kernel, Updater
- **Spec:** `docs/superpowers/specs/2026-12-17-m10-team-collaboration-design.md`

---

## M10.1 — Unique IDs

- **Status:** done
- **Objective:** Doctor rejects a brain in which two entries share an ID or two systems share a name.
- **Deliverables:**
  - Duplicate checks for `DEC-XXX`, `TASK-XXX`, milestone IDs and system names in `guides/scripts/doctor.py`, with repair guidance in `guides/prompts/doctor.md`.
- **Completion criteria:**
  - Each check has a regression test that fails on 4.4, and mentions of an ID elsewhere (other tables, nested notes, code blocks, comments) do not fail.
  - `python -m pytest guides/scripts tests -q` passes with 0 failures on Windows and on Ubuntu CI.
  - `doctor.py brain --budget` and `doctor.py templates/brain --template` exit 0.
- **Dependencies:** M9
- **Systems:** Kernel, Updater
- **Plan:** `docs/plans/2026-12-17-m10.1-unique-ids.md`
- **Closed:** 2026-12-17 on a15bc9c, in draft pull request https://github.com/verdenef/genOS/pull/1 (not merged). CI run 50046102338 passed all five jobs: Ubuntu 361 passed, 4 skipped. Local Windows: 359 passed, 6 skipped. Each check failed on 4.4 first, and a real merge of two branches with the same IDs was caught. Review: 2 Important findings fixed and rechecked; minor limits are TASK-023.

---

## M10.2 — Branch Progress

- **Status:** done
- **Objective:** A work branch keeps its own progress file, and every genOS check reads the right one.
- **Deliverables:**
  - The active-progress-file rule in `AGENTS.md`, applied by Doctor (validation, `--scope`, `--budget`, `--fix`, `--branch`) and the pre-commit hook.
  - `guides/scripts/team.py start` and `start --move`.
- **Completion criteria:**
  - Two branches that both ran SHUTDOWN merge without a progress conflict, and a fresh clone of a work branch resumes from its own file.
  - With no `brain/progress/` folder, behaviour is the same as 4.4.
- **Dependencies:** M10.1
- **Systems:** Kernel, Updater
- **Plan:** `docs/plans/2026-12-17-m10.2-branch-progress.md`
- **Closed:** 2026-12-17 on 31e86a6, in draft pull request https://github.com/verdenef/genOS/pull/1 (not merged). CI run 50067217832 passed all five jobs, including the full suite on Ubuntu and Windows. Local Windows: 381 passed, 6 skipped. The merge and fresh-clone criterion is `test_two_branches_shut_down_and_merge_without_a_progress_conflict`. With no `brain/progress/`, 4.4 and 31e86a6 Doctor output on this brain was identical (default, `--budget`, `--scope`, `--coverage`). Review: 3 Important findings fixed test-first; minor limits are TASK-024.

---

## M10.3 — Coordination

- **Status:** active
- **Objective:** Contributors can see each other's work, pick safe IDs, catch up and merge by a defined process.
- **Deliverables:**
  - `team.py` `next-id`, `renumber`, `board`, `catchup` and `land-check`.
  - The `land` command, and `guides/prompts/workflow-team.md` as the only home of the team process, including approval and review rules.
- **Completion criteria:**
  - Regression tests cover ID allocation across unmerged branches, the board (overlap, blocked, age, decisions not landed), catching up on a default branch with an old summary, and landing by merge, squash and rebase.
- **Dependencies:** M10.2
- **Systems:** Kernel, Updater

---

## M10.4 — Partner Setup & Proof

- **Status:** planned
- **Objective:** A solo project can add a partner, and the whole design is proven outside unit tests.
- **Deliverables:**
  - `kickoff partner`, the CI template changes, user documentation and the genOS 4.5 release.
- **Completion criteria:**
  - Two cold-start agents in separate clones complete the scenario in the spec's "A day with two people", including a handoff, with no lost state and no duplicate IDs; a third agent on `main` correctly describes the landed work.
  - At least two pull requests that both add decisions land on a real GitHub repository.
- **Dependencies:** M10.3
- **Systems:** Kernel, Updater
