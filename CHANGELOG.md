# genOS Changelog

## Unreleased
- **Brain Enforcement (M4.1):** `doctor.py --fix` applies mechanical, lossless repairs (missing PROGRESS keys, `null` lists, bare `[[DEC-XXX]]` links). New checks: `schema_version` must match the template, and an Empty Brain is reported as a `NOTICE`, not a failure. The roster check is skipped with a `NOTICE` when `.agents/` and `.cursor/` are absent (e.g. gitignored in CI). Trailing YAML comments in `20_PROGRESS.yaml` are now quote-aware (`["Bug #12"]` stays one item).
- **Pre-commit hook:** `guides/scripts/hook.py install` adds a hook that validates the brain only when brain files are staged, chaining any existing pre-commit hook. Re-running `install` refreshes the recorded Python path; it refuses when `core.hooksPath` is set. Bypass once with `git commit --no-verify`.
- **CI:** `.github/workflows/genos-ci.yml` for this repository and a copyable downstream workflow at `templates/ci/genos-brain.yml`.
- **Upgrading:** after `update`, run `python <genos>/guides/scripts/hook.py install` from your repository root (optional) and copy the CI template if you use GitHub.

## 3.3 (2026-12-12)
- **Execution Checkpointing & Git Reality Check:** Added `active_plan` (`schema_version: 3`) and owned `working_on` checkpointing on execution start; BOOT now runs `git status --short` and `git log -n 5 --oneline` to catch work done outside SHUTDOWN.
- **Kickoff Execute Route & Scoped Persona Gate:** Added explicit `Execute` routing in `AGENTS.md` so `kickoff execute the approved plan: <path>` starts execution directly without re-planning; scoped Hard Persona Gate reads to relevant milestone agents.
- **Kernel-Owned Batch & Mid-Milestone Shutdown:** Moved the 5-phase Autonomous Batch Protocol directly into `AGENTS.md`, fixed `AUTO_RECOMMENDED` to pull from `Todo` (never `Icebox`), wired `install_agent.py` into Phase 0, and fixed `guides/prompts/workflow-shutdown.md` so mid-milestone pauses no longer close active milestones.
- **Deterministic Brain Validator (`guides/scripts/doctor.py`):** Added zero-dependency stdlib validator (`--template`, `--repo-root`) covering YAML validity, milestone/decision index sync, link checks (`[[30_DECISIONS|DEC-XXX]]`), and roster verification; wired into Doctor and SHUTDOWN Sanity Gate.
- **Sidecar Runtime Tracking (DEC-014):** Updated `templates/sidecar.gitignore` so fresh clones retain `genOS/AGENTS.md` and runtime files (`guides/`, `integrations/`, `profiles/`, `CHANGELOG.md`, `LICENSE`, `THIRD_PARTY_NOTICES.md`) while keeping `templates/` and `README.md` ignored; added root `AGENTS.md` pointer guidance for Antigravity/Codex.
- **Updater & Profile Fixes:** Scoped git updates to core paths (never `git merge` upstream `brain/`), preserved Day 0 pruned profiles, added `<!-- genos:agency-agent` provenance markers and core-skill overwrite protection in `install_agent.py`, and fixed invalid/missing profile agents.

### Upgrading from 3.2

`<genos>` below is your genOS folder: `.` for root installs, `genOS` for sidecar installs.

1. **Use the 3.3 updater, not your local 3.2 one.** The 3.2 `update` protocol does not copy `CHANGELOG.md`, `templates/`, or `integrations/`. Paste the upstream [`guides/prompts/update.md`](https://github.com/verdenef/genOS/blob/main/guides/prompts/update.md) into your AI chat (instead of typing `update`) so the 3.3 file list is used.
2. **Sidecar installs only — replace `<genos>/.gitignore` by hand.** The updater never touches it (it is shielded), so DEC-014 does not reach you automatically. Copy `templates/sidecar.gitignore` over `genOS/.gitignore` (merge any custom lines you added), then run `git add genOS/` so fresh clones get `AGENTS.md`, `guides/`, `integrations/`, and `profiles/`. Antigravity and Codex users should also add a thin root `AGENTS.md` that points to `genOS/AGENTS.md`.
3. **Migrate the brain to schema 3.** Run `python <genos>/guides/scripts/doctor.py <genos>/brain` and fix what it reports, then re-run until it prints `OK:`. Typical 3.2 findings:
   - Missing `active_plan` → add `active_plan: null` below `current_milestone` and set `schema_version: 3`.
   - `working_on`, `blocked`, or `known_issues` set to `null` → use `[]`.
   - Bare `[[DEC-XXX]]` links → `[[30_DECISIONS|DEC-XXX]]`.
   - Active or planned milestones without `- **Completion criteria:**` → add them.
   - Agents listed in `60_AGENTS.md` but missing on disk → reinstall with `install_agent.py` or remove them from the roster.
4. **Agency Agents installed before 3.3** have no provenance marker. They stay shielded during updates, but `install_agent.py --force` now refuses to overwrite them; delete the agent's `.agents/skills/<slug>/` and `.cursor/rules/<slug>.mdc` first if you want to reinstall it.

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
