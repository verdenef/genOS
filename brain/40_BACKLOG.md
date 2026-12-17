# Backlog

Durable ad-hoc queue for non-milestone work (bugs, ideas). AI-owned. See `AGENTS.md` → Ownership.
**Do not duplicate milestone criteria here.** Planned milestones live strictly in `50_ROADMAP.md`.

**Columns:** Todo | Done | Icebox | Rejected  
**In-progress work lives only in** `brain/20_PROGRESS.yaml` → `working_on` — not here.

**Item format:** `- [TASK-001] Description` optional `(ref: DEC-003)`

---

## Todo

<!-- Queued work not yet started -->

- [TASK-003] Evaluate ECC (https://github.com/affaan-m/ECC, MIT) security tooling (AgentShield scanner, security-review skill) as an optional genOS security specialist, since genOS has no security discipline today. Evaluation and source review only: do not install packages, run its hooks, or execute its code without explicit human approval (it runs hooks automatically and its README warns about malicious mirrors). Output a recommendation; any adoption that changes the workforce model needs a `DEC-XXX`. Its context-budget / strategic-compact guidance is optional reading when planning M4.2.
- [TASK-014] The 3.x BOOT step 1 second-pass trigger (DEC-017) is still unproven by a live agent: in TASK-005 Scenario C and M5 Run H the agent read the upstream `update.md` as soon as it had the upstream copy, so the 3.2 inline steps never ran first. Decide whether to force the inline path in a scripted run or accept that agents take the upstream path (the upgrade grades clean either way). Found by M5 Task 8 (F15).
- [TASK-015] `doctor.py --coverage` areas are coarse for single-package repositories: click has one area, `src/click/`, so naming any one file in it covers it for every system, and a dropped module would go unnoticed. Consider a deeper area level when one area holds most of the code. Found by the M6 final review; matches D3 as approved, so not a 4.2 blocker. (ref: [[30_DECISIONS|DEC-020]])
- [TASK-016] Small hardening left from M6: a guard test that genOS ships code only under `guides/scripts/` (the root-layout coverage skip assumes it); and `tests/agent_smoke/` harness edges (a `--codebase` collision leaves a half-built scratch dir; link targets in Runtime References are not existence-checked; the backtick regex can span newlines; a 4-space-indented fence counts as a fence; a loose negative subtest for container coverage; "1 source areas"). Found by the M6 task and final reviews.
- [TASK-017] Map the two files still owned by no system: `.agents/AGENTS.md` (Superpowers include) to Skills and `docs/assets/genos-icon.svg` to Showcase Runtime References, so `doctor.py --scope` passes when they change. Left out of M8.2 because Skills and Showcase were outside `systems_in_scope`.
- [TASK-019] Decide what to do with the untracked `docs/plans/GENOS_4.3_RELIABILITY_UPDATE_PLAN.md` (audit-era draft superseded by `docs/plans/2026-12-15-m8.2-reliability-enforcement.md`) and `docs/plans/GENOS_4.4_TRANSACTION_SAFETY_EXECUTION_INTEGRITY_PLAN.md` (audit source of the M9 plan): commit as reference or delete. Ask the human.
- [TASK-022] Two gaps that 4.3 already had, found by the M9 review: two system docs with the same name in different category folders overwrite each other's Runtime References in `doctor.py` (names must be unique, but nothing checks it), and `genos doctor --fix` writes through a brain folder linked outside the project.

## Done

<!-- Completed items -->
- [TASK-018] Verify `FileTransaction` symlink handling (unlink removes only the link; rollback recreates it) on a machine that can create symlinks; the test skips on Windows without the privilege. Found in M8.2 Task 5 review. Done 2026-12-17 (absorbed into M9 Task 2; the symlink tests run on Ubuntu CI).
- [TASK-011] The SHUTDOWN Sanity Gate checklist and the `doctor.md` Diagnostic Checklist state the same checks twice and already differ. Only the gate checks unquoted special characters, the pointer after a milestone was just completed, and edits outside `systems_in_scope`; only Doctor checks the completion-criteria label and roster files. Give the shared checks one home and keep the agent-only checks in the gate. Waits because M5 Task 2 moves the Sanity Gate verbatim (D1), and merging the lists changes what SHUTDOWN checks. Found by the M5 consistency audit (A11). Done 2026-12-15 (M8.2: shared structural checklist lives solely in guides/prompts/doctor.md; workflow-shutdown.md keeps only session-only semantic checks).
- [TASK-010] M5 audit seeds, found 2026-12-13 after TASK-009: SHUTDOWN has a second home in `guides/prompts/workflow-shutdown.md` (Sanity Gate) although `AGENTS.md` names itself (DEC-015; `Kernel.md`, `guides/guide.md` and `update.md` link it); `Kernel.md` lists an "Advance" kickoff route that `workflow-kickoff.md` lacks; `Workforce.md` says the roster is read at BOOT step 6 (it is step 7) and keeps an M4 Future Change that M4 closed without; `install_agent.py` fetches the catalog `main` branch unpinned (TASK-009 F12). Resolve inside the M5 audit. Done 2026-12-13 (M5 audit A1–A5: DEC-018, Task 3 text fixes, DEC-019).
- [TASK-008] `genos update` (CLI) never removes obsolete files: neither the v1/v2 prompts nor the 3.x `<genos>/guides/plans/` folder, which the 4.1 sidecar allowlist then makes git track. The chat `update.md` now offers to delete them. Add the same, with confirmation, to the CLI. Found by the TASK-005 CLI smoke run. Done 2026-12-13 (`update.OBSOLETE`: removes only the exact files earlier versions shipped; `guides/plans/` goes only if empty).
- [TASK-009] Prove the Agency agents integration end to end: a live `install_agent.py` run against the real catalog, plus a CLI smoke scenario where a cold-start agent finds a missing specialist at kickoff, asks the human, and installs it. Plan: `docs/plans/2026-12-13-integration-proof.md`. Approved by the human 2026-12-13, for a new session. Done 2026-12-13 (report section "Integration proof (TASK-009)"): live list and install pass; Scenario D passed on the first session with the new `check.py --stage workforce`; fixed doctor `roster_names` taking prose code spans for agent names (F11). Graphify, `kickoff workforce`, and Cursor/Antigravity discovery stay uncovered.
- [TASK-005] Rerun the M4.4 agent smoke scenarios (`tests/agent_smoke/`) through the `claude` CLI in each scratch repository, so the test also proves IDE discovery (auto-loading `CLAUDE.md`, `.cursor/rules/`, `.agents/skills/`); cold subagents are told the repository path and cannot prove it. Include a live 3.2 sidecar whose agent first runs its old inline updater, so the new `AGENTS.md` BOOT check must start the second pass (not exercised in M4.4). Needs the CLI installed and spends tokens; ask the human first. Done 2026-12-13 for Claude Code (report section "TASK-005 rerun"); the live second-pass trigger and other IDEs stay uncovered.
- [TASK-006] `doctor.py` accepts an active milestone whose `**Completion criteria:**` label is empty or `_TBD_` (it checks only that the label exists; the `templates/brain` M1 is `planned` with `_TBD_`, so a fix must treat active and planned differently). Found by the M4.4 smoke harness (`tests/agent_smoke/`). Done 2026-12-13 (`_criteria_items`, passes when unsure).
- [TASK-007] A sidecar's `active_plan` has no stated base: `workflow-kickoff.md` step 4b saves plans relative to the repository root, but the `20_PROGRESS.yaml` template comment does not say so and the Kernel invariant reads paths relative to the `AGENTS.md` directory. Sidecar resume was not exercised in the M4.4 smoke test; state the base in one home and rerun it. Also decide whether a chat approval after a new-session recommendation should execute in place. Found by the M4.4 final review. Done 2026-12-13 (AGENTS.md Location-Agnostic Pathing: Project paths; kickoff step 8).
- [TASK-004] Finish 3.x upgrades without manual steps: old updaters use their outdated file list and never fix the sidecar `.gitignore` (kernel missing from fresh clones). Plan: `docs/superpowers/plans/2026-12-13-genos-legacy-upgrade-and-m4.4-workflow-proof.md` (human-approved 2026-12-13; v1/v2 out of scope). (done 2026-12-13, [[30_DECISIONS|DEC-017]])

## Icebox

<!-- Deferred, not rejected -->

- [TASK-001] Team collaboration for multi-developer GitHub PR workflows. Deferred until real-world readiness and optimization land. Design constraints found so far: `20_PROGRESS.yaml` is single-writer session RAM, so every PR would conflict on it (needs per-developer working state); `DEC-XXX` / `TASK-XXX` numbering and the Index tables collide across parallel branches (needs collision-free IDs); `working_on` ownership does not coordinate across forks or branches. Likely a breaking brain schema change; promote to a roadmap milestone with human approval before starting.
- [TASK-002] Study GitHub spec-kit (https://github.com/github/spec-kit, MIT) per-feature-branch numbered spec folders as a model for collision-free brain artifacts when designing TASK-001. Borrow the layout idea only: adopting spec-kit itself was ruled out because its own memory (`memory/constitution.md`, `.specify/`) and auto-created branches would compete with `brain/` as the single source of truth.
- [TASK-012] Automatic workforce profile recommendations during project initialization, based on detected languages and frameworks. Moved from `Workforce.md` Future Changes. Reason: M4 closed without it; no milestone needs it yet.
- [TASK-013] Dynamic skill installation and capability dependency resolution via CLI tooling. Moved from `Skills.md` Future Changes. Reason: M4 closed without it; no milestone needs it yet.
- [TASK-020] Persistent transaction journal for `genos init` / `genos update`. Deferred in M9: re-running the command recovers a killed process. Reopen if a real interrupted install cannot be recovered that way. (ref: [[30_DECISIONS|DEC-024]])
- [TASK-021] Stack-specific inventory profiles for `doctor.py --coverage` (Unity scenes, prefabs, shaders). Deferred in M9: `--scope` already covers every file type and `--coverage` now names what it skips. Reopen with a real project where that is not enough. (ref: [[30_DECISIONS|DEC-024]])

## Rejected

<!-- Explicitly rejected ideas -->
