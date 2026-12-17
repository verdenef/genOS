# Updater

## Purpose
Manages framework upgrade verification, migration planning, and execution while strictly shielding user project brains, custom configurations, project-installed Agency Agents, and source code.

## Status
`active`

## Responsibilities
- Execute the 5-phase Framework Update Protocol triggered by `update`, `@update.md`, or pasting `guides/prompts/update.md` onto legacy `v1`/`v2` installations.
- Perform read-only upstream fetching (`verdenef/genOS` git remote, GitHub `main.zip`, or local copy) and verify whether core files have drifted before proposing changes (short-circuiting cleanly if already current).
- Detect existing codebases lacking Graphify topology during drift checks, offering approval-gated local extraction in the Upgrade Plan or clean short-circuit tips ([[30_DECISIONS|DEC-010]]).
- Propose an explicit Upgrade & Migration Plan (core files, repo-root `CLAUDE.md`/`.agents/`/`.cursor/`, obsolete `v1`/`v2` prompt pruning, shield list, post-sync Doctor repairs) and wait for human approval before modifying files.
- Enforce strict shielding for `brain/`, `.obsidian/`, custom profiles, user code, and project-installed Agency Agents.
- Preserve sidecar git isolation: Framework updates in nested sidecar deployments must strictly respect and never overwrite or remove the downstream project's sidecar `.gitignore` configuration, which tracks the runtime kernel ([[30_DECISIONS|DEC-011]], [[30_DECISIONS|DEC-014]]); project-installed Agency Agents are identified and shielded by their `<!-- genos:agency-agent` provenance marker.
- Trigger post-upgrade Doctor audits using the **newly installed `AGENTS.md`** and `guides/prompts/doctor.md` so legacy `v1`/`v2` brain schema gaps are migrated safely without losing history.
- Provide `genos update` (`uvx genos-cli@latest update`): sync shipped files from the bundled kernel after confirmation, honoring the Strict Shield List and refusing downgrades ([[30_DECISIONS|DEC-016]]). `genos update` also removes obsolete files earlier versions shipped (TASK-008).
- Finish 3.x upgrades that an older updater left incomplete: BOOT kernel check, `doctor.py` upgrade notices, and the sidecar `.gitignore` allowlist repair ([[30_DECISIONS|DEC-017]]).
- Surface non-blocking PyPI update discovery via `doctor.py --check-update`, interactive TTY `genos doctor` / `genos update`, and on-demand `workflow-kickoff.md` / `doctor.md` prompts ([[30_DECISIONS|DEC-023]]).

## Dependencies
- [[Kernel]]: Integrated into kernel commands and version header (`> **Framework Version:**`) in `AGENTS.md`, and verified by the Doctor Protocol.
- [[30_DECISIONS.md]]: Governed by [[30_DECISIONS|DEC-004]], [[30_DECISIONS|DEC-007]], [[30_DECISIONS|DEC-008]], [[30_DECISIONS|DEC-010]], [[30_DECISIONS|DEC-011]], [[30_DECISIONS|DEC-015]], [[30_DECISIONS|DEC-016]], [[30_DECISIONS|DEC-017]], and [[30_DECISIONS|DEC-023]].

## Runtime References
- `AGENTS.md`: Version header (`> **Framework Version:**`) and the Commands row that points to the update protocol.
- `guides/prompts/update.md`: Only home of the 5-phase Framework Update Protocol, self-contained for legacy `v1`/`v2` upgrades ([[30_DECISIONS|DEC-015]]).
- `.agents/skills/genos-update/SKILL.md`: Packaged skill enabling AI agents to run drift checks and plan-gated updates safely.
- `.cursor/rules/genos-update.mdc`: Cursor IDE rule trigger for updates.
- `guides/scripts/doctor.py`: Deterministic post-upgrade validator.
- `src/genos_cli/update.py`: CLI update planner and applier (all-or-nothing via `FileTransaction` rollback).
- `profiles/`: Shipped stack profiles; `profiles/README.md` documents the `profiles/local/<name>/` project-owned convention and the conflict policy.
- `src/genos_cli/profile_hashes.py` / `src/genos_cli/shipped_profiles.json`: allowlist of every shipped version of each `profiles/<dir>/` file; regenerate with `python src/genos_cli/profile_hashes.py` after changing `profiles/`.
- `tests/test_update.py`, `tests/test_profile_hashes.py`: Update planner, rollback, conflict-policy, and allowlist tests.
- `CHANGELOG.md`: Release notes surfaced during Upgrade Plan review.

## Invariants
- Verify before modifying: Read-only upstream comparison runs first; zero target files change until drift is confirmed and the human approves the Upgrade Plan.
- Self-contained legacy support: `guides/prompts/update.md` never depends on the target repo's outdated `AGENTS.md` having Doctor or update instructions; Doctor always runs against the newly updated `AGENTS.md` and `guides/prompts/doctor.md`.
- Strict shielding: Never overwrite, modify, or delete `brain/` during file sync (`00_PROJECT.md`, `20_PROGRESS.yaml`, `30_DECISIONS.md`, `40_BACKLOG.md`, `50_ROADMAP.md`, `60_AGENTS.md`, `brain/systems/*.md`). Never delete `.obsidian/`, custom profiles in `profiles/`, project-installed Agency Agents in `.agents/skills/` or `.cursor/rules/` (identified by `<!-- genos:agency-agent` provenance), sidecar `.gitignore` configurations ([[30_DECISIONS|DEC-011]], [[30_DECISIONS|DEC-014]]), or user source code.
- Profile conflicts are explicit: an edited shipped profile file is never overwritten until `--keep-profiles` / `--overwrite-profiles` or the prompt decides; `--yes` alone never decides; a bad allowlist fails safe. `profiles/local/` is never touched.
- All-or-nothing apply: `genos init` restores every touched file if a write or the template-brain check fails; `genos update` does so if a write or the post-apply `AGENTS.md` version check fails (the brain doctor runs afterwards, outside the transaction).
- Containment: `genos init` and `genos update` (the CLI, not chat `update`) refuse any path that resolves outside the repository root (symlink, junction, `..`). Links that stay inside are followed.
- Re-runnable: writes are atomic and `AGENTS.md` goes last, so running the command again finishes a killed `genos init` or `genos update`. Power loss and concurrent path changes are not covered.
- Staging cleanliness: Temporary update extraction directories (`_genOS_Update/`) must always be deleted before finishing (both when short-circuiting and after upgrading).
- Offline hooks & clean working tree: PyPI update checks cache only in the OS user cache dir, skip on `--template`/`CI`/`GENOS_NO_UPDATE_CHECK`, fail silently offline, and never run in `hook.py`, SHUTDOWN, or batch ([[30_DECISIONS|DEC-023]]).

## Notes
- Ensures legacy `v1`/`v2` projects can be upgraded safely simply by pasting `guides/prompts/update.md` and pointing to the old `genOS` directory.

## Future Changes
- None planned.
