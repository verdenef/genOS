# genOS Changelog

## 4.5 (unreleased)
- **Doctor rejects duplicate IDs (DEC-025):** a `DEC-XXX`, `TASK-XXX` or milestone ID used twice now fails. Merging two branches that each picked the next number used to leave two entries with the same ID, and doctor passed. Two system files with the same name in different category folders also fail; before, one silently replaced the other's Runtime References in `--scope` and `--coverage`. **If your brain already has duplicates, the pre-commit hook blocks brain commits until you fix them:** see the repair table in `guides/prompts/doctor.md`, or type `doctor` in chat.
- **Doctor reads branch progress files (DEC-025):** when `brain/progress/<branch>.yaml` exists for the checked-out branch, `--scope`, `--budget` and the pre-commit hook use it instead of `20_PROGRESS.yaml`. Every file in `brain/progress/` is validated and repaired by `--fix`. `--branch NAME` names the branch for a detached checkout, such as CI. A file whose name differs from the branch only in letter case fails, because Windows would hide it. Without that folder nothing changes.
- **`team.py start`:** gives a work branch its own progress file, so two branches no longer overwrite each other's handoff when they merge. `start --move` also moves work already recorded in `20_PROGRESS.yaml`. It never overwrites an existing file and refuses on the default branch.
- **`land`:** a new command that gets a work branch ready to merge: it catches up, merges the default branch in, verifies the result and removes the branch's progress file. Its rules, and those for approvals and reviews, are in `guides/prompts/workflow-team.md`.
- **`team.py next-id` and `renumber`:** `next-id DEC` (or `TASK`) gives a number that no known branch uses. `renumber DEC-025 DEC-027` changes the branch's own entry and the lines it added, and leaves older lines alone.
- **`team.py board` and `catchup`:** `board` shows the work, blockers, overlaps and unlanded decisions on every branch. `catchup` shows what landed since this branch started, or since `20_PROGRESS.yaml` was last updated on the default branch. `kickoff` runs both after a `git fetch`, and `status` shows the board.
- **`team.py land-check`:** fails while the branch is behind the default branch, still has its progress file, or changed `20_PROGRESS.yaml` without finishing a milestone.

## 4.4 (2026-12-17)
- **`genos init` and `genos update` stay inside your project:** a path that leaves the repository through a symlink, a Windows junction or `..` is refused, and nothing is changed. Before, a linked `.agents/` let them write into, or delete from, the folder it pointed to. Links that stay inside the repository still work. `init --hook` and `hook.py install` likewise refuse a `.git/hooks` folder that is linked outside the repository.
- **Interrupted installs can be re-run:** files are swapped in whole, never half-written, and `init` marks the install complete last. If the process is killed, run the same command again. This covers a killed process, not power loss or disk failure.
- **Hook install keeps your hook:** if installing the pre-commit hook fails, your original hook stays active.
- **`--scope` is stricter (DEC-024):** the most specific Runtime Reference owns a file, and a file that several systems list equally specifically needs all of them in `systems_in_scope`. In 4.3, one was enough.
- **`--scope STAGED`:** checks exactly what `git commit` would record. It fails if nothing is staged, or if the brain on disk is not what the commit would hold (unstaged, untracked, ignored or skipped files, or a `genOS/` that is its own Git repository inside your project's).
- **`batch` makes one commit per task:** code, tests and brain updates go together, so an interrupted batch can no longer leave finished code with a stale brain. The scope check is mandatory: `batch` stops and asks before coding when its systems have no Runtime References for the work.
- **`--coverage` says what it skipped:** a `NOTE:` line counts the file types it does not inspect.

### Upgrading from 4.3

Run `uvx genos-cli@latest update` from your repository root, or type `update` in chat. No brain changes (`schema_version: 3`). If `genos update` refuses a linked folder, replace the link with a real folder and run it again. If `--scope` now reports a shared file, add its other owner to `systems_in_scope` or give the file a more specific Runtime Reference.

## 4.3 (2026-12-15)
- **Custom profiles belong in `profiles/local/<name>/`:** `genos update` and chat `update` never read, overwrite, or delete `profiles/local/`. Move any profile you edited there; editing a shipped `profiles/<name>/` file now leads to the conflict prompt below on every update.
- **Update notices (DEC-023):** `doctor.py --check-update` checks PyPI for a newer `genos-cli`, cached for 24 hours in your OS user cache (1.5 s timeout, silent when offline, skipped with `--template`, in `CI`, or with `GENOS_NO_UPDATE_CHECK`). `kickoff` and `doctor` run it; interactive `genos doctor` checks by default (`--no-check-update` turns it off), and `genos update` on a terminal warns when PyPI has a newer release than the CLI you ran. `AGENTS.md` did not grow.
- **Shipped-profile conflicts:** `genos update` updates an untouched shipped profile silently, including a copy from any older release (it checks a hash allowlist of every shipped version). A shipped profile you edited is a **conflict**: update lists it and changes nothing until you pass `--keep-profiles` (keep your edit, apply everything else) or `--overwrite-profiles` (reset it), or answer the `[k]eep / [o]verwrite / [a]bort` prompt. `--yes` alone never decides a conflict; it exits 1 with no changes.
- **`init` and `update` roll back:** `init` restores every file it touched if a write or the template-brain check fails; `update` does so if a write or the post-apply `AGENTS.md` version check fails (the brain doctor then runs after the update, outside the rollback). `genos init --hook` now exits 1 when the hook cannot be installed (genOS itself stays installed; the message gives the command to retry); a hook that is skipped on purpose still exits 0.
- **The pre-commit hook checks what you commit:** it validates the staged brain (the Git index), not the working tree, so an unstaged fix no longer hides a broken staged file and an unstaged mistake no longer blocks a good commit. Errors name the real `brain/` path. During a commit it no longer prints the upgrade-incomplete or sidecar `.gitignore` notices; run `genos doctor` to see them.
- **Doctor wording and `--scope`:** the success line now reads `OK: <brain> structural validation passed.` (it used to say `is healthy`; scripts that grep for `is healthy` must match `structural validation passed`), since doctor checks structure, not your project. New opt-in `--scope [REV]` fails when changed files (working tree by default, or `REV` / `A..B`) fall outside the `systems_in_scope` systems' Runtime References, including deletions, renames and unmapped files. `## Excluded Paths` also exempt files from `--scope`, a backticked `.` in Runtime References or Excluded Paths means repo-wide for both `--coverage` and `--scope`, plans and brain paths (`docs/plans/`, `docs/superpowers/`, `.obsidian/`, `active_plan`, `brain/` except system docs) are exempt, and a file passes if any owning system is in scope. SHUTDOWN runs `--scope` when Runtime References are populated and batch when they map the files it may touch (otherwise it records `scope: not run (unmapped)`). The structural checklist SHUTDOWN's Sanity Gate shares now lives only in `guides/prompts/doctor.md`.
- **`--coverage` sees more code:** root-level code files and untracked files that git does not ignore now count as source areas; ignored paths, dot-directories, `node_modules/` and `__pycache__/` do not.
- **`install-agent` collision guards:** an existing skill or rule is skipped only when its provenance marker names the same catalog agent; a different agent under the same slug, a core genOS skill or rule, or an unmarked skill is refused, even with `--force`; an unmarked rule next to a matching marked skill is skipped without `--force` and refused with it. Behaviour change: reinstalling over a pre-3.3 install that has no provenance marker now errors instead of skipping; delete those files and install again. Agent slugs are unchanged.
- **`batch` QA is independent where possible:** QA prefers a fresh reviewer subagent that gets the `git diff` and acceptance criteria, falls back to same-session self-review only where subagents are unavailable, and the Batch Completion Summary records `QA Mode` per task. Scope-check failures halt for the human instead of retrying.

### Upgrading from 4.2.1

Run `uvx genos-cli@latest update` from your repository root, or type `update` in chat. No brain changes (`schema_version: 3`). If update reports a profile conflict, either keep your edit with `--keep-profiles` or move the customization to `profiles/local/<name>/`. A keep decision is not saved: an edited shipped profile is a conflict on every update, so unattended `genos update --yes` needs `--keep-profiles` (or `--overwrite-profiles`) permanently, or the move. If you move the whole `profiles/<name>/` folder, the shipped folder counts as pruned and no flag is needed; if you copy it, re-run with `--overwrite-profiles` to reset the shipped one. `genos update --yes` exits 1 on an unresolved conflict. Scripts that grep doctor output for `is healthy` must now match `structural validation passed`. An installed pre-commit hook needs no reinstall.

## 4.2.1 (2026-12-14)
- **Chat `update` copies `digest.md`:** the chat update protocol listed its prompts by name and missed the 4.2 `guides/prompts/digest.md`, so a project upgraded by typing `update` got a kernel pointing at a missing file. `update.md` now copies it, a layout test requires `update.md` to name every shipped prompt, and `doctor` reports `genOS upgrade incomplete` when `digest.md` is missing. `uvx genos-cli update` was not affected.
- **README:** brought up to date for 4.x (commands, CLI, upgrade paths, repository structure, architecture diagram); the version badge now reads from PyPI.

### Upgrading from 4.2

Run `uvx genos-cli@latest update` from your repository root, or type `update` in chat. If you upgraded to 4.2 in chat and `doctor` reports `digest.md` missing, run `update` again. No brain changes.

## 4.2 (2026-12-14)
- **Codebase digest (DEC-020):** `kickoff digest` reads an existing codebase and writes its brain: a system map you approve, system files with Runtime References (paths only) and invariants marked `(inferred from code; confirm)`, an `M0 - Existing baseline` done milestone, and open "why" questions for you. Day 0 (`setup-init.md` Phase 1) and BOOT step 11 route to it when project source code exists; above about 150 source files it saves a digest plan so a later session can resume. The protocol lives only in `guides/prompts/digest.md`.
- **`genos doctor --coverage`:** lists source areas that no system's Runtime References names and that are not under `## Excluded Paths`. An area is a top-level directory with tracked code, or `<container>/<child>/` for `src`, `lib`, `packages`, `apps`, `services`, `cmd` and `internal`. Off by default; the pre-commit hook and Sanity Gate do not run it. The OK line reads `N source areas: M mapped, K excluded`. A system covers an area by naming the area or any path inside it in Runtime References; a container with code directly in it (e.g. `src/main.rs`) is itself an area, covered by naming the container or one of those direct files; an exclusion must name the area exactly.
- **`## Excluded Paths`:** new section in the `brain/systems/README.md` template for paths that need no system (vendored code, generated files); each entry needs a reason.
- **Live proof:** two CLI runs on `pallets/click` 8.1.8 (a Day 0 brownfield run in a sidecar and a `kickoff digest` run at the root) both passed the checker 7/7 on the first attempt (report: `docs/superpowers/reports/2026-12-14-brownfield-digest.md`). They exposed one bug, fixed: the coverage OK line did not separate mapped from excluded areas. The smoke harness gains `--stage digest` and `setup_repo.py --codebase`.

### Upgrading from 4.1.1

Run `uvx genos-cli@latest update` from your repository root, or type `update` in chat. For an existing codebase, then run `kickoff digest` (or `genos doctor --coverage` to see what is unmapped). The systems README template gains `## Excluded Paths`; your `brain/systems/README.md` is not overwritten, so add that section by hand if you want it.

## 4.1.1 (2026-12-13)
- **SHUTDOWN has one home (DEC-018):** the protocol now lives only in `guides/prompts/workflow-shutdown.md`; `AGENTS.md` keeps a pointer, so BOOT reads about 3.8 KB less. SHUTDOWN also sets `last_updated` and checks that every completion criterion has evidence before it marks a milestone done. Nothing for you to do.
- **`genos update` removes obsolete files:** it now deletes files earlier genOS versions shipped and this one does not: 9 obsolete v1/v2 prompts and 5 genOS development plans in `guides/plans/` (the folder goes only if it is then empty; your own files there stay).
- **Installs record their source (DEC-019):** `install_agent.py` resolves the catalog ref to a commit, fetches from it, and records `source=...@<sha>` in the provenance marker. `--ref <sha>` reinstalls the same version (add `--force` to overwrite files that already exist). Old markers still count. Behaviour change: every install command now makes one GitHub API call to resolve the ref, even when all agents are already installed; offline or rate-limited runs fail with a clear error naming the ref.
- **Doctor `roster_names` fix:** only the code spans that lead a roster bullet count as agent names.
- **Retirement rule:** `kickoff workforce` moves a retired agent to `## Removed Agents` with date and reason; after approval its skill and rule files are deleted.
- **Audit fixes:** protocol pointers and docs aligned (kickoff routes, BOOT step numbers, the update skill and rule now point to `update.md`, the Agency offline fallback writes the installer's frontmatter and marker, `kickoff tooling` cites the Graphify steps' home, guide and README fixes). Live proof added: profile agents are checked against the live catalog (`tests/test_profiles_live.py`, `GENOS_LIVE=1`), and checker-graded CLI runs (milestone-completing SHUTDOWN, `kickoff workforce` retirement, Scenario D sidecar, 3.2 update) all passed; Graphify `kickoff tooling` was also run live.

### Upgrading from 4.1

Run `uvx genos-cli@latest update` from your repository root, or type `update` in chat. No brain changes.

## 4.1 (2026-12-13)
- **CLI distribution (M4.3):** genOS ships on PyPI as `genos-cli` (stdlib only, Python 3.9+). `uvx genos-cli init` installs at the repository root; `uvx genos-cli init --sidecar` installs into `genOS/` with root `AGENTS.md`, `CLAUDE.md`, `.agents/`, and `.cursor/rules/` discovery files. `init` scaffolds `brain/` from `templates/brain/`, never overwrites an existing file: it refuses when genOS is already installed, and appends a pointer to an existing `CLAUDE.md` or root `AGENTS.md`. `--hook` installs the pre-commit hook with a Python outside the uvx cache.
- **`genos update`:** compares your install with the files in the package you run, lists new and changed files plus the release notes since your version, and applies only after confirmation (`--yes` for scripts). It never touches `brain/`, the sidecar `.gitignore`, `CLAUDE.md`, the root `AGENTS.md` pointer, a root install's `LICENSE`, profiles you removed, project-installed Agency Agents, or files genOS does not ship; it ignores line-ending-only differences and refuses to downgrade. Run it as `uvx genos-cli@latest update`. The chat `update` protocol remains for migrations from genOS 3.1 and older.
- **`genos doctor` / `genos install-agent`:** run the bundled `doctor.py` and `install_agent.py` against the install in the current directory; their options pass through.
- **Finishing 3.x upgrades:** a 3.x project's own updater uses its old file list and never fixes the sidecar `.gitignore`. The 4.1 `AGENTS.md` now checks at BOOT for kernel files every 4.x install has and, if any is missing, runs the upstream `update.md` for a second, complete pass. `doctor.py` reports `NOTICE: genOS upgrade incomplete` and a sidecar `.gitignore` that predates DEC-014 (it kept the kernel out of git, so fresh clones had no `AGENTS.md`); `--fix` appends the missing allowlist lines and keeps yours. `genos update` now also upgrades genOS 3.0/3.1 installs, which have no Framework Version line.
- **Workflow proof (M4.4):** `tests/test_lifecycle.py` runs a new user's journey in CI for root and sidecar installs and every profile: Day 0, kickoff checkpoint, shutdown, cold-start recovery facts, the pre-commit hook, `doctor --fix`, an Agency install, the CI template, and update. In scratch repositories, cold-start agents passed kickoff, shutdown and `status` for root and sidecar installs, and resume for a root install, and upgraded a real genOS 3.2 sidecar to 4.1 (report: `docs/superpowers/reports/2026-12-13-m4.4-agent-smoke.md`). The test found two protocol gaps, both fixed: `kickoff` now saves the approved plan to `docs/plans/` so the execute command and `active_plan` can name it, and the update and doctor protocols now explain how to migrate 3.2 roadmap fields (`Success criteria` / `Done when`) into `Completion criteria`.
- **Doctor and pathing fixes:** `doctor` now reports an active milestone whose `Completion criteria` are empty or `_TBD_` (planned milestones may keep `_TBD_`), and SHUTDOWN asks the human for criteria before activating such a milestone. `AGENTS.md` now states that project paths such as `active_plan` and `docs/plans/` are relative to the repository root, also in a sidecar. When you approve a kickoff plan in chat, the agent executes it in the same session.
- **Release pipeline:** pushing a `v<Framework Version>` tag runs `.github/workflows/release.yml`, which checks the tag, runs the tests and the uvx end-to-end check, and publishes to PyPI with trusted publishing. CI runs the end-to-end check on Windows, macOS, and Linux.

### Upgrading from 4.0

No brain changes for most projects. Run `uvx genos-cli@latest update` from your repository root, or type `update` in chat.
If `doctor` then reports `active milestone Mx has empty or _TBD_ '- **Completion criteria:**'`, ask your human for that milestone's criteria and add them; do not invent them.

**From any 3.x version:** type `update` (or run the CLI). If your old updater stops early, the new `AGENTS.md` asks your agent for a second `update`, which adds the missing files, repairs the brain with `doctor.py --fix`, and offers to fix a sidecar `.gitignore`; then commit with `git add genOS/`. With the CLI, run `uvx genos-cli@latest doctor --fix` after `update` (it repairs what it can, including the sidecar `.gitignore`, and lists the rest, such as `schema_version`), then `git add genOS/`. The older "Upgrading from" notes below are kept for reference; you no longer need to follow their steps by hand, apart from the optional ones.

## 4.0 (2026-12-12)
- **Brain Enforcement (M4.1):** `doctor.py --fix` applies mechanical, lossless repairs (missing PROGRESS keys, `null` lists, bare `[[DEC-XXX]]` links). New checks: `schema_version` must match the template, and an Empty Brain is reported as a `NOTICE`, not a failure. The roster check is skipped with a `NOTICE` when `.agents/` and `.cursor/` are absent (e.g. gitignored in CI). Trailing YAML comments in `20_PROGRESS.yaml` are now quote-aware (`["Bug #12"]` stays one item).
- **Pre-commit hook:** `guides/scripts/hook.py install` adds a hook that validates the brain only when brain files are staged, chaining any existing pre-commit hook. Re-running `install` refreshes the recorded Python path; it refuses when `core.hooksPath` is set. Bypass once with `git commit --no-verify`.
- **CI:** `.github/workflows/genos-ci.yml` for this repository and a copyable downstream workflow at `templates/ci/genos-brain.yml`.
- **Lean kernel (DEC-015):** `AGENTS.md` keeps only what every session needs. Each command's protocol now has exactly one home, named in the Commands table: `guides/prompts/workflow-kickoff.md` (Smart Routing, Hard Persona Gate, Model & Session Guidance), new `guides/prompts/doctor.md`, `guides/prompts/workflow-batch.md`, and `guides/prompts/update.md`. Bootstrapping moved to `guides/guide.md`. The lifecycle skills and Cursor rules point to the same files.
- **Index-first decisions:** BOOT reads the `30_DECISIONS.md` Index plus `proposed` entries; `accepted` entries are opened when a task touches them.
- **BOOT budget:** `doctor.py --budget [BYTES]` reports what BOOT reads and fails when overhead (everything except `systems_in_scope` files) exceeds 32 KiB. Sizes are counted with CRLF normalized to LF, so Linux and Windows checkouts agree. This repository's CI enforces it. Here, BOOT used to read ~100 KB (every decision in full); its overhead is now 32,433 bytes, plus the in-scope system files.
- **Systems README:** `brain/systems/README.md` is navigation only; system authoring guidance lives in `guides/guide.md` → Systems.
- **Updater fix:** the legacy-install signal now checks for `## Commands` or the `Framework Version` line, since 4.0 kernels no longer contain a `## Framework Update Protocol` heading.

### Upgrading from 3.3

`<genos>` below is your genOS folder: `.` for root installs, `genOS` for sidecar installs.

1. **Use the 4.0 updater.** Paste the upstream [`guides/prompts/update.md`](https://github.com/verdenef/genOS/blob/main/guides/prompts/update.md) into your AI chat instead of typing `update`. Your 3.3 `AGENTS.md` still holds the old inline update protocol, and the 4.0 file set adds `guides/prompts/doctor.md` and rewrites the `workflow-*.md` prompts and lifecycle skills.
2. **Brain:** no schema change (`schema_version: 3`). Your `brain/systems/README.md` is shielded, so it keeps its old guidance text. To cut ~3 KB from every BOOT, replace everything above its `## Systems Index` with the head of `templates/brain/systems/README.md`.
3. **Optional budget gate:** add `python <genos>/guides/scripts/doctor.py <genos>/brain --budget` to your CI to fail when BOOT overhead passes 32 KiB.
4. **M4.1 enforcement ships in this release too:** optionally run `python <genos>/guides/scripts/hook.py install` from your repository root, and copy `templates/ci/genos-brain.yml` to `.github/workflows/` if you use GitHub.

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
