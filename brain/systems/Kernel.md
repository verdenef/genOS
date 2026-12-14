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
- [[30_DECISIONS.md]]: Governed by canonical architectural decisions ([[30_DECISIONS|DEC-001]], [[30_DECISIONS|DEC-002]], [[30_DECISIONS|DEC-005]], [[30_DECISIONS|DEC-009]], [[30_DECISIONS|DEC-010]], [[30_DECISIONS|DEC-011]], [[30_DECISIONS|DEC-012]], [[30_DECISIONS|DEC-013]], [[30_DECISIONS|DEC-015]], [[30_DECISIONS|DEC-018]], [[30_DECISIONS|DEC-020]], [[30_DECISIONS|DEC-023]]).

## Runtime References
- `AGENTS.md`: Canonical genOS operating kernel specification, ownership table, lifecycle protocols, and commands.
- `CLAUDE.md`: Anthropic Claude Code bootstrap pointer directing agents to `AGENTS.md`.
- `guides/prompts/workflow-kickoff.md`: Only home of the kickoff protocol (Smart Routing, Hard Persona Gate) and Model & Session Guidance ([[30_DECISIONS|DEC-015]]).
- `guides/prompts/doctor.md`: Only home of the Doctor Protocol.
- `guides/prompts/workflow-shutdown.md`: Only home of the SHUTDOWN protocol and Sanity Gate checklist ([[30_DECISIONS|DEC-018]]).
- `guides/prompts/workflow-batch.md`: Only home of the Autonomous Batch Protocol.
- `guides/prompts/digest.md`: Only home of the codebase digest protocol; `setup-init.md` Phase 1 step 4, `kickoff digest` and BOOT step 11 point to it ([[30_DECISIONS|DEC-020]]).
- `guides/scripts/doctor.py`: Deterministic Project Brain validator backing Doctor and SHUTDOWN Sanity Gate (`--fix` for mechanical repairs; `--check-update` for cached 24 h PyPI update discovery, [[30_DECISIONS|DEC-023]]).
- `guides/scripts/hook.py`: Pre-commit enforcement; validates the brain only when brain files are staged and chains any existing hook.
- `.github/workflows/genos-ci.yml` / `templates/ci/genos-brain.yml`: CI for this repository and the copyable downstream brain workflow.
- `pyproject.toml` / `src/genos_cli/`: `genos-cli` package (`init`, `update`, `doctor`, `install-agent`) bundling the kernel ([[30_DECISIONS|DEC-016]]).
- `.github/workflows/release.yml`: tag-triggered PyPI release.
- `CHANGELOG.md`: Framework version release history.
- `tests/test_lifecycle.py`, `tests/agent_smoke/`: M4.4 workflow proof (deterministic lifecycle test; on-demand cold-start agent smoke test).

## Invariants
- Zero-history recovery: Every agent recovers state completely from the Project Brain alone without relying on chat history.
- Single source of truth: Domain ownership strictly follows the `AGENTS.md` Ownership table; no state mirroring across files.
- Location-agnostic pathing: Kernel and brain paths are relative to the directory containing the full `AGENTS.md` (`<genos>/`); IDE discovery entries and project paths (`active_plan`, `docs/plans/`, source code) are relative to the repository root.
- Sidecar git isolation: When genOS is deployed as a subfolder in downstream projects, the project brain, nested `.gitignore`, and runtime kernel needed on fresh clones (`AGENTS.md`, `CHANGELOG.md`, `LICENSE`, `THIRD_PARTY_NOTICES.md`, `guides/`, `integrations/`, `profiles/`) are git-tracked; setup scaffolding (`templates/`, `README.md`) remains untracked ([[30_DECISIONS|DEC-011]], [[30_DECISIONS|DEC-014]]).
- Obsidian compatibility: All internal brain cross-references must use `[[wikilink]]` syntax.
- Mandatory Sanity Gate: SHUTDOWN must execute all Sanity Gate checks with zero tolerance for errors or desynchronization.
- Bounded BOOT: BOOT overhead (the BOOT read set excluding `systems_in_scope` files) stays at or below 32 KiB, enforced by `doctor.py --budget` in CI; each on-demand protocol has exactly one home ([[30_DECISIONS|DEC-015]]). Headroom is about 4 KB since SHUTDOWN moved out of `AGENTS.md` ([[30_DECISIONS|DEC-018]]), and neither the pre-commit hook nor the Sanity Gate runs `--budget`, so run `python guides/scripts/doctor.py brain --budget` before pushing changes to `AGENTS.md` or `brain/`.

## Notes
- Serves as the central operating system for all AI agents working in the repository.
- Decouples project architectural memory from specific IDEs, proprietary platform databases, or context compaction mechanisms.
- Supports both Tier 1 auto-load IDEs (Antigravity, Cursor, Claude Code, Codex) and Tier 2/3 environments through plain-text commands.

## Future Changes
- None planned.
