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
| M4 | — | active | Package Distribution & CLI Bootstrapping |

---

## Suggested sequence

`M1` -> `M2` -> `M3` -> `M4`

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

## M4 — Package Distribution & CLI Bootstrapping

- **Status:** active
- **Objective:** Provide a lightweight CLI tool (`npx genos init` or `pip install genos-cli`) to scaffold or upgrade genOS in any project repository with a single command.
- **Deliverables:**
  - Lightweight CLI runner/tool (`genos init`, `genos update`, `genos doctor`).
  - Zero-dependency project initialization bootstrapping fresh projects from `templates/brain/`.
  - Automatic IDE environment detection and rule/config installation (.cursor, .gemini, etc.).
- **Completion criteria:**
  - Running the CLI initializer in a fresh directory scaffolds `brain/` from `templates/brain/` and passes `doctor.py --template`.
  - IDE discovery files (`.cursor`, `CLAUDE.md`, `AGENTS.md`) are wired for both root and sidecar installs.
- **Done when:** A developer can execute a single CLI command in an arbitrary project root and immediately begin using genOS with full IDE integration.
