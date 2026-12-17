# genOS Framework Auto-Updater

> **Primary trigger:** Type `update` in any AI chat where genOS is loaded (or paste this file into an existing/legacy `v1`–`v3` repo and point to its `genOS` directory).  
> **Alternative trigger:** `@update.md`  
> **Home:** This file is the only home of the Framework Update Protocol (DEC-015). `AGENTS.md` → Commands points here.

You are executing the genOS Framework Auto-Updater. First verify whether the existing genOS installation is outdated, propose an explicit Upgrade & Migration Plan, wait for human approval, and only then upgrade framework files while strictly shielding the Project Brain and project-installed agents.

*(Self-contained for legacy `v1`/`v2` upgrades: do NOT rely on an outdated local `AGENTS.md` for Doctor or update rules—always read the newly fetched `AGENTS.md` and `guides/prompts/doctor.md` inside `_genOS_Update/` or the upstream source before migrating. This file also finishes a 3.x upgrade that an older updater left incomplete; when finishing one, follow this file from upstream (`https://raw.githubusercontent.com/verdenef/genOS/main/guides/prompts/update.md`), not a local copy that may predate 4.0.)*

---

## Instructions

### 1. Fetch Upstream Source (Read-Only)
Do **not** modify any project files yet. Locate the latest official genOS source (`main`):
- **Git Upstream Method:** Check whether git remote `upstream` or `origin` tracks `verdenef/genOS`. If yes, run `git fetch <remote> main`. **Never `git merge` upstream `main`** (that would pull genOS's self-hosted `brain/` and `docs/`).
- **Direct Archive Fetch Method:** Otherwise, download and extract `https://github.com/verdenef/genOS/archive/refs/heads/main.zip` into a temporary `_genOS_Update/` folder via `curl` or PowerShell `Invoke-WebRequest`.
- **Local Drop-In / Path Method:** If `_genOS_Update/` or a local `genOS` source path was provided by the human, inspect it directly.

### 2. Verify Drift & Detect Installation Generation
Determine whether the genOS installation lives at repository root or inside a subdirectory (e.g. `genOS/`), then audit it against upstream:
- **Version Check:** Read upstream `AGENTS.md` `> **Framework Version:**` as `<target-version>`. Compare local core files (`AGENTS.md`, `CHANGELOG.md`, `CLAUDE.md` and root `AGENTS.md` pointer if nested, `guides/guide.md`, `guides/scripts/`, canonical prompts in `guides/prompts/`, `templates/`, `integrations/`, `profiles/README.md` + `profiles/templates/` + **only standard `profiles/<name>/` directories still present locally** so profiles pruned in Day 0 setup are never re-added (`profiles/local/` is project-owned and never compared), and core `.agents/skills/` + `.cursor/rules/`) against upstream, **excluding** `brain/` and `sidecar .gitignore` (`genOS/.gitignore`).
- **Legacy (`v1`/`v2`) Signals:** Note if `AGENTS.md` lacks `## Commands` or the `> **Framework Version:**` line, if obsolete replaced prompts exist (`setup-04-framework-upgrade.md`, `setup-tooling.md`, `setup-workforce.md`, `setup-obsidian-migration.md`, `workflow-01-kickoff.md`, `workflow-02-shutdown.md`, `workflow-03-resume-session.md`, `workflow-doctor.md`, `workflow-autonomous-batch.md`), if `CLAUDE.md`/`.agents/`/`.cursor/` (or root `AGENTS.md` pointer when nested) are missing from repo root, or if `brain/` has legacy schema issues (`Status` column in `brain/systems/README.md`, missing keys in `20_PROGRESS.yaml`, missing `60_AGENTS.md`).
- **Legacy (`3.x`) Signals:** Note a `<genos>/guides/plans/` folder: genOS's own development plans, which 3.x shipped and 4.x does not (the 4.1 sidecar allowlist would make git track them); offer to delete it. Run `python <genos>/guides/scripts/doctor.py <genos>/brain` (the upstream copy if it is missing locally) and note the files any `NOTICE: genOS upgrade incomplete` line lists. Also note a sidecar `genOS/.gitignore` that has a `/*` line but is missing at least one `!/` allowlist line of the **upstream** `templates/sidecar.gitignore` (DEC-014; compare against the fetched source, since the local template may be missing or old and doctor then stays silent): it keeps the kernel out of git, so fresh clones miss it.
- **Profile Conflict Check:** A standard `profiles/<name>/...` file (not `profiles/README.md`) that exists locally but differs from upstream is a **profile conflict** (the project edited a shipped profile), not a routine update, **only if** it matches no version genOS ever shipped: a local file whose sha256 of LF-normalised content (CRLF→LF) appears under its `profiles/<path>` key in upstream `src/genos_cli/shipped_profiles.json` is an untouched older copy and updates normally. If `src/genos_cli/shipped_profiles.json` is unavailable (e.g. a kernel-only local copy), treat every differing file as a conflict; compute the hash with `python -c "import hashlib,sys;print(hashlib.sha256(open(sys.argv[1],'rb').read().replace(b'\r\n',b'\n')).hexdigest())" <file>`. List each conflict; never fold it into the core update list.
- **Graphify Readiness Check:** Check if the host repository has an existing coding codebase (skip only blank greenfield or pure-prose repos; hybrid code + manuscript repos qualify) that lacks `graphify` CLI or `graphify-out/graph.json`.
- **Short-Circuit if Up to Date:** If all checked core framework files and repo-root discovery entries match upstream cleanly, no obsolete prompts remain, and `python <genos>/guides/scripts/doctor.py <genos>/brain` prints no `NOTICE: genOS upgrade incomplete` and no `predates DEC-014` line, delete `_genOS_Update/`. If an existing coding codebase lacks Graphify, output:
  ```
  ✅ genOS is already up to date (v<target-version>). No changes made.
  (Tip: existing codebase detected without Graphify — run kickoff tooling to configure local --code-only code topology.)
  ```
  Otherwise output:
  `✅ genOS is already up to date (v<target-version>). No changes made.`
  and **STOP**.

### 3. Propose Upgrade & Migration Plan (Wait for Approval)
If outdated, present a clear plan before modifying any files:
1. **Detected State → Target:** e.g., `Legacy v1 → v<target-version>` or `v3.2 → v<target-version>`, plus relevant `CHANGELOG.md` entries between local and target.
2. **Core Files to Add/Update:** `AGENTS.md`, `CHANGELOG.md`, `guides/guide.md`, `guides/scripts/`, canonical `guides/prompts/` (`setup-init.md`, `update.md`, `doctor.md`, `workflow-kickoff.md`, `workflow-shutdown.md`, `workflow-batch.md`, `workflow-team.md`, `digest.md`), `templates/`, `integrations/`, existing standard `profiles/` (except profile conflicts), repo-root `CLAUDE.md` (+ root `AGENTS.md` pointer if nested), and core `.agents/skills/` + `.cursor/rules/`. If local `AGENTS.md` has custom edits not in upstream, show the diff before overwriting. For each profile conflict (Phase 2), show the diff and ask the human to **keep** the local edit (skip that file, apply everything else) or **overwrite** it with upstream (same choice as `genos update --keep-profiles` / `--overwrite-profiles`); recommend moving lasting customizations to `profiles/local/<name>/profile.yaml`. A blanket "approve the plan" does not decide a conflict: get an explicit keep or overwrite.
3. **Obsolete v1/v2 Files to Remove (if any):** List exact legacy prompts to prune.
4. **Strict Shield List (Untouched During File Sync):**
   - `brain/` (`00_PROJECT.md`, `20_PROGRESS.yaml`, `30_DECISIONS.md`, `40_BACKLOG.md`, `50_ROADMAP.md`, `60_AGENTS.md`, `brain/systems/*.md`, plus any project-specific subfolders in `brain/`)
   - `sidecar .gitignore` (`genOS/.gitignore`)
   - `.obsidian/` configuration
   - Custom profiles in `profiles/` (`profiles/local/` and any non-standard `profiles/<custom-name>/`), plus every profile conflict the human chose to keep
   - Project source code
   - Project-installed Agency Agents in `.agents/skills/` or `.cursor/rules/` (identifiable by `<!-- genos:agency-agent` provenance)
5. **Recommended Graphify Setup (Approval-Gated):** If an existing coding codebase lacks Graphify, offer optional setup in the plan (`uv tool install "graphifyy[mcp]"`, `.graphifyignore` excluding any manuscript/prose paths like `paper/`, `manuscript/`, `*.tex`, `*.bib`, `*.docx`, `.gitignore` `graphify-out/`, `graphify extract . --code-only`, and MCP registration via `profiles/templates/mcp-graphify.json`). Skip recommendation entirely if the repo is blank or pure prose.
6. **Post-Sync Doctor Check:** Note any non-destructive `v1`/`v2` schema repairs Doctor will run after syncing (including `templates/brain/60_AGENTS.md` if missing). If the sidecar `genOS/.gitignore` lacks upstream allowlist lines (Phase 2), list that `doctor.py --fix` will append them (custom lines kept; the only change ever made to that file), followed by `git add <genos>/` so the kernel is committed, for the human to approve or decline.

**STOP and wait for explicit human approval before applying changes.**

### 4. Apply Approved Upgrade
Once approved:
1. Record before-hashes (or line counts/paths) of `brain/` and any project-installed Agency Agents.
2. **Strict Shielding:** **NEVER** overwrite, modify, or delete `brain/` during file sync. **NEVER** delete the `sidecar .gitignore` (`genOS/.gitignore`), `.obsidian/`, custom profiles in `profiles/` (`profiles/local/` included), project-installed Agency Agents in `.agents/skills/` or `.cursor/rules/` (identifiable by `<!-- genos:agency-agent` provenance), or user source code. Never overwrite a locally modified shipped profile unless the human chose **overwrite** for that file in Phase 3. File sync never overwrites or deletes the `sidecar .gitignore`; the approved Phase 5 `doctor.py --fix` append of missing DEC-014 allowlist lines is the only exception.
3. Apply approved updates via path-scoped `git checkout <remote>/main -- <core paths>` (if tracking git) or selective copy from `_genOS_Update/`: `AGENTS.md`, `CHANGELOG.md`, `guides/`, `templates/`, `integrations/`, existing standard `profiles/` (skipping profile conflicts the human chose to keep), repo-root `CLAUDE.md` (+ root `AGENTS.md` pointer if nested), and ONLY core skills/rules (`genos*`, `ponytail`, `graphify`, Superpowers in `.agents/skills/` and `.cursor/rules/`). Never copy upstream `brain/` over the project's `brain/`.
4. If approved by the human, configure Graphify: install tool, write `.graphifyignore`, ensure `.gitignore` contains `graphify-out/`, build graph with `graphify extract . --code-only` (offline, AST-only, zero LLM calls), and wire `graphify-mcp` if `.mcp.json` / `.cursor/mcp.json` is present. Never write graph output into `brain/`.
5. Remove approved obsolete `v1`/`v2` prompt files and the 3.x `<genos>/guides/plans/` folder, and delete `_genOS_Update/`.

### 5. Post-Upgrade Doctor & Proof
1. Read the **newly updated `AGENTS.md`** and `guides/prompts/doctor.md` (Doctor Protocol), run `python <genos>/guides/scripts/doctor.py <genos>/brain --fix` as the first repair pass (missing keys, `null` lists, bare decision links; if the human declined the `.gitignore` append, run it without `--fix` (`--fix` cannot skip the append) and make those repairs by hand; the `predates DEC-014` NOTICE then stays: do not act on it), and verify/auto-repair any legacy `v1`/`v2` `brain/` schema gaps (`20_PROGRESS.yaml` keys including `active_plan`, missing `60_AGENTS.md`, `[[wikilink]]` syntax, `[[30_DECISIONS|DEC-XXX]]`, `brain/systems/README.md` Status column removal, Index sync) **without** erasing project history; for a 3.2 brain, also move each milestone's `Success criteria` / `Done when` into `- **Completion criteria:**` (see `doctor.md`). Set `schema_version` to the value doctor expects once the other repairs are done. Re-run `doctor.py` until exit `0`. If `--fix` reported the `.gitignore` allowlist, run `git add <genos>/` and tell the human to commit it. If a `NOTICE: genOS upgrade incomplete` line remains, re-fetch the listed files from upstream (Phase 1 source; `_genOS_Update/` may already be deleted), copy them in, and re-run `doctor.py`; do not restart `update`.
2. If the genOS pre-commit hook is not installed (no `# genos-pre-commit` in the repository's pre-commit hook), offer — approval-gated — `python <genos>/guides/scripts/hook.py install` and copying `templates/ci/genos-brain.yml` to `.github/workflows/` (as in `setup-init.md` Phase 4 "Brain Enforcement").
3. Confirm `brain/` history and project-installed Agency Agents remain preserved, then print the Upgrade Health Report:

```markdown
🎉 genOS Upgraded Successfully!

| Component | Status | Details |
|:---|:---:|:---|
| Framework Version | ✅ | Upgraded from `<old>` to `<new>` |
| Kernel (`AGENTS.md`) & Root Setup | ✅ | Updated (`CLAUDE.md` + root skills/rules verified) |
| Guides, Scripts & Prompts | ✅ | Refreshed canonical files; obsolete prompts cleaned (`<count>`) |
| Project Brain (`brain/`) | 🛡️ | Preserved (plus Doctor v1/v2 schema repairs if needed) |
| Project Skills & Rules | 🛡️ | Core refreshed; project Agency Agents shielded |
| Code Topology (Graphify) | [✅ / ⏭️ / ℹ️] | [Configured / Skipped (prose or declined) / Tip: kickoff tooling] |
| Brain Doctor Audit | ✅ | All sanity checks passing |
```
