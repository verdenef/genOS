# genOS Changelog

## 3.3 (2026-12-12)
- **Execution Checkpointing & Git Reality Check:** Added `active_plan` (`schema_version: 3`) and owned `working_on` checkpointing on execution start; BOOT now runs `git status --short` and `git log -n 5 --oneline` to catch work done outside SHUTDOWN.
- **Kickoff Execute Route & Scoped Persona Gate:** Added explicit `Execute` routing in `AGENTS.md` so `kickoff execute the approved plan: <path>` starts execution directly without re-planning; scoped Hard Persona Gate reads to relevant milestone agents.
- **Kernel-Owned Batch & Mid-Milestone Shutdown:** Moved the 5-phase Autonomous Batch Protocol directly into `AGENTS.md`, fixed `AUTO_RECOMMENDED` to pull from `Todo` (never `Icebox`), wired `install_agent.py` into Phase 0, and fixed `guides/prompts/workflow-shutdown.md` so mid-milestone pauses no longer close active milestones.
- **Deterministic Brain Validator (`guides/scripts/doctor.py`):** Added zero-dependency stdlib validator (`--template`, `--repo-root`) covering YAML validity, milestone/decision index sync, link checks (`[[30_DECISIONS|DEC-XXX]]`), and roster verification; wired into Doctor and SHUTDOWN Sanity Gate.
- **Sidecar Runtime Tracking (DEC-014):** Updated `templates/sidecar.gitignore` so fresh clones retain `genOS/AGENTS.md` and runtime files (`guides/`, `integrations/`, `profiles/`, `CHANGELOG.md`, `LICENSE`, `THIRD_PARTY_NOTICES.md`) while keeping `templates/` and `README.md` ignored; added root `AGENTS.md` pointer guidance for Antigravity/Codex.
- **Updater & Profile Fixes:** Scoped git updates to core paths (never `git merge` upstream `brain/`), preserved Day 0 pruned profiles, added `<!-- genos:agency-agent` provenance markers and core-skill overwrite protection in `install_agent.py`, and fixed invalid/missing profile agents.

## 3.2 (2026-11-17)
- Added Critical Evaluation of Human Proposals (anti-sycophancy rule, DEC-013).
- Mandated single `(Recommended)` execution command designation and ephemeral scratch isolation (DEC-012).
- Added downstream sidecar git isolation template (`templates/sidecar.gitignore`, DEC-011).
- Added codebase-aware Graphify onboarding, `kickoff workforce`/`tooling`, and automatic Workforce Gap Check (DEC-009, DEC-010).
- Added verify-first & plan-gated `update` protocol (`guides/prompts/update.md`, DEC-008).

## 3.1 (2026-11-10)
- Added zero-dependency Agency Agents installer (`guides/scripts/install_agent.py`, DEC-007) and Graphify AST topology hook (DEC-006).
- Added copy-pasteable execution handoffs (DEC-005) and timeless 3-tier model guidance (DEC-002).

## 3.0 (2026-11-09)
- Overhauled genOS around plain-text keyword commands (`kickoff`, `shutdown`, `doctor`, `status`, `batch`, `update`, DEC-001), Hard Persona Gate + Ponytail restraint filter (DEC-003), and dual-method auto-updater with strict Brain shielding (DEC-004).
