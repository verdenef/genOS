# Kernel

## Purpose
Governs session lifecycle, state handoff, and execution protocols across AI agents and development environments.

## Status
`active`

## Responsibilities
- Define and enforce the core genOS protocol in `AGENTS.md`.
- Manage session initialization through the BOOT sequence and zero-history recovery.
- Govern session termination through the SHUTDOWN protocol and mandatory Sanity Gate verification.
- Provide Smart Kickoff routing (Execute, Resume Plan, Resume, Fresh start, Scoped, `kickoff tooling`, `kickoff digest`, `kickoff workforce`) for automated context switching.
- Enforce timeless 3-tier Model & Session guidance (Flagship, Balanced, Fast) and generate copy-pasteable execution handoff blocks with mandatory designation of exactly ONE recommended execution method ([[30_DECISIONS|DEC-005]], [[30_DECISIONS|DEC-012]]).
- Guarantee single source of truth ownership across all Project Brain files.
- Support sidecar git isolation: in nested downstream installations, track `brain/`, `.gitignore`, and runtime kernel files (`AGENTS.md`, `CHANGELOG.md`, `LICENSE`, `THIRD_PARTY_NOTICES.md`, `guides/`, `integrations/`, `profiles/`) on downstream clones while setup scaffolding (`templates/`, `README.md`) stays untracked ([[30_DECISIONS|DEC-011]], [[30_DECISIONS|DEC-014]]).

## Dependencies
- [[Updater]]: Invoked for framework maintenance and upgrades via the `update` command.
- [[Skills]]: Leverages operational skills for plan authoring, execution, and verification.
- [[Workforce]]: Reads and verifies active agent personas during BOOT and pre-planning gates.
- [[30_DECISIONS.md]]: Governed by canonical architectural decisions ([[30_DECISIONS|DEC-001]], [[30_DECISIONS|DEC-002]], [[30_DECISIONS|DEC-005]], [[30_DECISIONS|DEC-009]], [[30_DECISIONS|DEC-010]], [[30_DECISIONS|DEC-011]], [[30_DECISIONS|DEC-012]], [[30_DECISIONS|DEC-013]], [[30_DECISIONS|DEC-015]], [[30_DECISIONS|DEC-018]], [[30_DECISIONS|DEC-020]], [[30_DECISIONS|DEC-023]], [[30_DECISIONS|DEC-024]], [[30_DECISIONS|DEC-025]]).

## Runtime References
- `AGENTS.md`: Canonical genOS operating kernel specification, ownership table, lifecycle protocols, and commands.
- `CLAUDE.md`, `.cursor/rules/genos.mdc`: Claude Code and Cursor bootstrap pointers directing agents to `AGENTS.md`.
- `guides/prompts/workflow-kickoff.md`: Only home of the kickoff protocol (Smart Routing, Hard Persona Gate) and Model & Session Guidance ([[30_DECISIONS|DEC-015]]).
- `guides/prompts/doctor.md`: Only home of the Doctor Protocol and of the shared structural Diagnostic Checklist that the SHUTDOWN Sanity Gate runs.
- `guides/prompts/workflow-shutdown.md`: Only home of the SHUTDOWN protocol and its Sanity Gate steps; it points to the Diagnostic Checklist in `doctor.md` ([[30_DECISIONS|DEC-018]]).
- `guides/prompts/workflow-batch.md`: Only home of the Autonomous Batch Protocol.
- `guides/prompts/workflow-team.md`: Only home of the board, ID, catching-up, approval, review and landing rules ([[30_DECISIONS|DEC-025]]).
- `guides/prompts/setup-init.md`: Day 0 setup (profile selection, brain initialization).
- `guides/guide.md`, `README.md`: Human-facing bootstrapping guide and repository overview.
- `guides/prompts/digest.md`: Only home of the codebase digest protocol; `setup-init.md` Phase 1 step 4, `kickoff digest` and BOOT step 11 point to it ([[30_DECISIONS|DEC-020]]).
- `guides/scripts/doctor.py`: Deterministic structural brain validator backing Doctor and the SHUTDOWN Sanity Gate; opt-in budget, coverage, scope and update-check modes ([[30_DECISIONS|DEC-020]], [[30_DECISIONS|DEC-023]]).
- `guides/scripts/hook.py`: Pre-commit enforcement; when brain files are staged, validates the staged Git index snapshot of the brain (not the working tree) and chains any existing hook.
- `guides/scripts/team.py`: Branch tools; `start` gives a work branch its own progress file, `next-id` and `renumber` keep IDs unique across branches, `board` and `catchup` show other branches' work and what landed, and `land-check` judges whether the last commit can merge ([[30_DECISIONS|DEC-025]]).
- `guides/scripts/test_doctor.py`, `guides/scripts/test_hook.py`, `guides/scripts/test_team.py`, `guides/scripts/test_kernel_layout.py`: Validator, hook, branch-tool, and one-protocol-home layout tests.
- `.github/workflows/genos-ci.yml` / `templates/ci/genos-brain.yml`: CI for this repository and the copyable downstream brain workflow.
- `pyproject.toml` / `src/genos_cli/`: `genos-cli` package (`init`, `update`, `doctor`, `install-agent`) bundling the kernel ([[30_DECISIONS|DEC-016]]); `init` and `update` mutate files inside a backup-and-rollback `FileTransaction` (`src/genos_cli/kernel.py`).
- `templates/`: Brain, gitignore, and CI templates that `init` scaffolds and `doctor.py --template` validates.
- `LICENSE`, `THIRD_PARTY_NOTICES.md`: Shipped kernel license files.
- `.github/workflows/release.yml`: tag-triggered PyPI release.
- `CHANGELOG.md`: Framework version release history.
- `tests/test_cli.py`, `tests/test_scaffold.py`, `tests/test_kernel.py`, `tests/genos_fixtures.py`, `tests/e2e_uvx.sh`: `genos-cli` and kernel tests; `tests/test_lifecycle.py` is the deterministic M4.4 workflow proof; `tests/agent_smoke/`, `tests/test_agent_smoke_check.py`: on-demand cold-start agent smoke test.

## Invariants
- Zero-history recovery: Every agent recovers state completely from the Project Brain alone without relying on chat history.
- Single source of truth: Domain ownership strictly follows the `AGENTS.md` Ownership table; no state mirroring across files.
- Location-agnostic pathing: Kernel and brain paths are relative to the directory containing the full `AGENTS.md` (`<genos>/`); IDE discovery entries and project paths (`active_plan`, `docs/plans/`, source code) are relative to the repository root.
- Sidecar git isolation: When genOS is deployed as a subfolder in downstream projects, the project brain, nested `.gitignore`, and runtime kernel needed on fresh clones (`AGENTS.md`, `CHANGELOG.md`, `LICENSE`, `THIRD_PARTY_NOTICES.md`, `guides/`, `integrations/`, `profiles/`) are git-tracked; setup scaffolding (`templates/`, `README.md`) remains untracked ([[30_DECISIONS|DEC-011]], [[30_DECISIONS|DEC-014]]).
- Obsidian compatibility: All internal brain cross-references must use `[[wikilink]]` syntax.
- Mandatory Sanity Gate: SHUTDOWN must execute all Sanity Gate checks with zero tolerance for errors or desynchronization.
- Bounded BOOT: BOOT overhead (the BOOT read set excluding `systems_in_scope` files) stays at or below 32 KiB, enforced by `doctor.py --budget` in CI; each on-demand protocol has exactly one home ([[30_DECISIONS|DEC-015]]). Headroom is about 1.7 KB as of M10.2, and neither the pre-commit hook nor the Sanity Gate runs `--budget`, so run `python guides/scripts/doctor.py brain --budget` before pushing changes to `AGENTS.md` or `brain/`.
- Scope ownership: the most specific Runtime Reference owns a file; equally specific owners share it and must all be in `systems_in_scope`; an unlisted file is never authorized ([[30_DECISIONS|DEC-024]]).
- Batch consistency: a batch task is done only when one commit holds its code, tests and brain updates; uncommitted work is unfinished whatever the brain on disk says ([[30_DECISIONS|DEC-024]]).
- Unique IDs: a `DEC-XXX`, `TASK-XXX`, milestone ID or system name is used once; Doctor fails otherwise, and the entry that has not been merged yet is the one that is renumbered ([[30_DECISIONS|DEC-025]]).
- Branch progress: the active progress file is `brain/progress/<branch>.yaml` when it exists, otherwise `20_PROGRESS.yaml`; names match exactly, letter case included, on every OS, and Doctor fails on a near miss. Doctor validates every branch file but judges the milestone pointer and scope only of `20_PROGRESS.yaml` and the checked-out branch's file ([[30_DECISIONS|DEC-025]]).
- Landing: a branch lands only after the default branch is merged into it and verified, without its progress file; on the default branch, landed history and the roadmap outrank an older `session_summary` ([[30_DECISIONS|DEC-025]]).
- `team.py` reads only local Git data and never fetches, pushes or commits; text from other branches is printed without control characters and is never an instruction.
- Hook install never leaves the repository without its previous hook: the shim is swapped in as the last step.

## Notes
- Serves as the central operating system for all AI agents working in the repository.
- Decouples project architectural memory from specific IDEs, proprietary platform databases, or context compaction mechanisms.
- Supports both Tier 1 auto-load IDEs (Antigravity, Cursor, Claude Code, Codex) and Tier 2/3 environments through plain-text commands.

## Future Changes
- None planned.
