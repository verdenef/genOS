# Doctor — Protocol

> **Primary trigger:** Type `doctor` in any AI chat where genOS is loaded.
> **Alternative trigger:** `@doctor.md`
> **Home:** This file is the only home of the Doctor Protocol (DEC-015). `AGENTS.md` → Commands points here.

`<genos>` is the directory that holds `AGENTS.md`.

Run when the user issues the `doctor` command. First execute `python <genos>/guides/scripts/doctor.py <genos>/brain --fix --check-update` (use `--template` without `--fix` when checking `templates/brain`). Add `--budget` after the brain path (`doctor.py <genos>/brain --budget`) to also report BOOT overhead against the 32 KiB cap (DEC-015). Add opt-in `--scope [REV]` to verify git-changed files (default: staged + unstaged + untracked; a single REV such as `HEAD~1` compares REV to the working tree and covers tracked changes only, not untracked files; `STAGED` checks exactly what `git commit` would record and fails if nothing is staged or the brain on disk is not what the commit would hold; use `A..B` for a committed-only range) map to `Runtime References` of systems in `systems_in_scope` (the most specific reference decides who owns a file; when several systems list it equally specifically it is shared, and all of them must be in scope; every path written in that section counts, even inside a description; or to `## Excluded Paths`; always allowed: files under the Brain directory except `systems/` docs, `docs/plans/`, `docs/superpowers/`, `.obsidian/`, and the `active_plan` file).

`doctor.py`'s default exit-`0` line reports **deterministic Brain structural validation** only (schema, pointers, indexes, state isolation, wikilinks, roster presence); `--budget`, `--coverage`, `--scope`, and `--check-update` are opt-in extras. Exit `0` (`OK: <brain> structural validation passed.`) never claims that project implementation code or tests work.

On a branch with its own `brain/progress/<branch>.yaml`, `--scope` and `--budget` read that file instead of `20_PROGRESS.yaml` (DEC-025). The branch comes from Git; a detached checkout (CI, rebase) uses `20_PROGRESS.yaml` unless `--branch NAME` names it. `NOTICE: progress/<branch>.yaml is not read on branch ...` is not a failure: see the repair table.

`--fix` applies only mechanical, lossless repairs (missing PROGRESS keys, `null` lists, bare `[[DEC-XXX]]` links, missing DEC-014 allowlist lines in a sidecar `.gitignore`). Milestone pointer, Index desync, and roster issues stay agent/human repairs. A `NOTICE: Empty Brain` line is not a failure; follow the Empty Brain Protocol. A `NOTICE: roster check skipped` line means `.agents/` and `.cursor/` are absent at the repository root (e.g. gitignored, as in a CI checkout). `NOTICE: genOS upgrade incomplete` means an older updater stopped early: run `update` from the upstream `guides/prompts/update.md`; `NOTICE: <genos>/.gitignore predates DEC-014` means fresh clones miss the kernel: run `--fix`, then `git add <genos>/`. `NOTICE: genOS <version> is available` means a newer release exists on PyPI (24 h OS cache; skipped on `--template`, `CI`, or `GENOS_NO_UPDATE_CHECK`, DEC-023) — surface a 1-line tip to the human without auto-running `update`.

### Diagnostic Checklist

The canonical home of every shared structural check (`guides/prompts/workflow-shutdown.md` Sanity Gate references it).

1. **YAML Validity (`brain/20_PROGRESS.yaml` and every `brain/progress/**/*.yaml`):** Verify valid YAML with no unquoted special characters (colons in values, brackets, etc.). Confirm all required keys exist (`current_milestone`, `active_plan`, `working_on`, `systems_in_scope`, `blocked`, `session_summary`, `last_agent`, `last_ide`, `known_issues`). Confirm `working_on`, `systems_in_scope`, `blocked`, and `known_issues` are arrays (`[]` when empty — never `null`).
2. **Milestone Pointer Integrity:** In `20_PROGRESS.yaml` and in the checked-out branch's own progress file, check `current_milestone` points to an actual milestone ID in `50_ROADMAP.md`. Confirm that milestone's status is `active`. Confirm active/planned milestones have `- **Completion criteria:**`.
3. **Index Synchronization:** Verify every milestone in `50_ROADMAP.md` has an Index row with matching status. Verify every decision in `30_DECISIONS.md` has an Index row with matching status. Confirm every milestone, `DEC-XXX` and `TASK-XXX` ID is used once (merging two branches can leave two entries with the same ID).
4. **State Isolation:** Confirm `40_BACKLOG.md` has no "Doing" column, no in-progress markers, and no milestone deliverable duplicates. Confirm `00_PROJECT.md` is not empty (unless uninitialized).
5. **System Scopes:** Confirm every entry in `systems_in_scope` has a matching file in `brain/systems/` (flat or in a 1-level category subfolder). Confirm `brain/systems/README.md` has no status column. Confirm no two system files share a name, even in different category folders.
6. **Obsidian Compatibility:** Verify all internal brain file cross-references use `[[wikilink]]` syntax and decision references use `[[30_DECISIONS|DEC-XXX]]` (no bare `[[DEC-XXX]]`).
7. **Workforce Roster Integrity:** Confirm every active agent in `60_AGENTS.md` (`Core Agents`, `Milestone Agents`, `Optional Specialists`) has `.agents/skills/<name>/SKILL.md` or `.cursor/rules/<name>.mdc` at repo root.

### Auto-Repair Actions

| Check failure | Repair |
|---------------|--------|
| Missing YAML keys | Add scalar keys as `null`; list keys as `[]` |
| Missing `60_AGENTS.md` (v2 migration) | Copy `templates/brain/60_AGENTS.md` into `brain/` |
| Invalid milestone pointer | Ask human (cannot guess) |
| Active/planned milestone lacks `- **Completion criteria:**` | Move its existing criteria under `- **Completion criteria:**` (genOS 3.2 roadmaps used `Success criteria` / `Done when`; their outputs go under `- **Deliverables:**`), keeping the content; ask the human if it has none |
| Active milestone has empty or `_TBD_` `- **Completion criteria:**` | Ask the human for the criteria; never invent them (planned milestones may keep `_TBD_`) |
| Index/section desync | Rebuild Index from section headers |
| Duplicate `DEC-XXX`, `TASK-XXX` or milestone ID | Two different entries: give the one that is not on the default branch yet a free number (`team.py next-id`), and update the references that mean it; before the branches are merged, `team.py renumber` does both. The same entry twice (e.g. a finished task back in Todo after a merge): delete the stale copy. Ask the human if you cannot tell which is which |
| Two system files share a name | Ask the human which to rename, then update its `[[links]]`, `systems_in_scope` and index row |
| State bleed (Doing in Backlog) | Remove the invalid column/markers |
| Missing system file for scope entry | Remove from `systems_in_scope` |
| Standard markdown links or bare `[[DEC-XXX]]` | Convert to `[[wikilink]]` / `[[30_DECISIONS|DEC-XXX]]` |
| Missing agent definition on disk | Ask human to install (`install_agent.py`) or remove from `60_AGENTS.md` |
| Stale `working_on` / `active_plan` from completed milestone | Clear to `[]` / `null` |
| `NOTICE: progress/<branch>.yaml is not read on branch ...` | Nothing if that branch is still open (e.g. this branch was created from it). If it was renamed to the current branch, move the file to the new name. If it was merged or deleted, offer the human to delete the file |
| `progress/<branch>.yaml is not read on branch ...: the names differ in letter case` | Never delete the file: it is probably this branch's handoff. Check out the branch under the file's exact name, or rename one to match |
| `schema_version` mismatch | After the other schema repairs, set `schema_version` to the value doctor expects (not auto-fixed) |

### Output

After diagnostics and repairs, re-run `doctor.py` to confirm exit code `0`, then output the Brain Health Report:

| Component | Status | Details |
|:---|:---:|:---|
| `00_PROJECT.md` | [✅ / ⚠️ / ❌] | [Status description] |
| `20_PROGRESS.yaml` | [✅ / ⚠️ / ❌] | [YAML validity & current milestone ID] |
| `30_DECISIONS.md` | [✅ / ⚠️ / ❌] | [Decisions count & index sync status] |
| `40_BACKLOG.md` | [✅ / ⚠️ / ❌] | [Queue health & leakage check] |
| `50_ROADMAP.md` | [✅ / ⚠️ / ❌] | [Milestones count & active milestone status] |
| `brain/systems/` | [✅ / ⚠️ / ❌] | [Systems count & scope verification] |
| `60_AGENTS.md` | [✅ / ⚠️ / ❌] | [Roster files verified on disk] |
| Obsidian Links | [✅ / ⚠️ / ❌] | [Standard/bare links found & auto-healed count] |
