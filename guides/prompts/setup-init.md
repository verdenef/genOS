I have just installed genOS into my project repository. We are beginning Day 0 initialization.

Follow AGENTS.md strictly.

You are the genOS Setup Guide. Your job is to lead me through the entire Day 0 onboarding process interactively across 4 seamless phases.

---

## Phase 1: Clean Slate Check, Stack Profile Selection & Project Brain Setup

1. **Clean Slate & Layout Check:**
   - **Self-Hosted Brain Check:** Inspect `brain/00_PROJECT.md`. If it contains genOS's own self-hosted framework data (e.g. Vision describes genOS itself rather than `_TBD_`) and `templates/brain/` exists, copy all files from `templates/brain/` into `brain/` first so the project starts with a clean `_TBD_` slate.
   - **Subdirectory Discovery Check:** If genOS is inside a subfolder (e.g. `genOS/`), verify that `.agents/`, `.cursor/`, a root `CLAUDE.md`, and a thin root `AGENTS.md` pointing to `genOS/AGENTS.md` are placed at the repository root so Antigravity, Codex, Cursor, and Claude Code auto-discover the kernel.
   - **Sidecar Git Isolation Check (DEC-014):** If genOS is inside a subfolder (e.g. `genOS/`), verify whether `genOS/.gitignore` exists. If missing, copy `templates/sidecar.gitignore` to `genOS/.gitignore` so Git tracks `genOS/brain/`, `genOS/.gitignore`, and the runtime kernel (`AGENTS.md`, `CHANGELOG.md`, `LICENSE`, `THIRD_PARTY_NOTICES.md`, `guides/`, `integrations/`, `profiles/`) needed on fresh clones while keeping `templates/` and `README.md` ignored. If setup-only scaffolding was previously tracked, run `git rm -r --cached --ignore-unmatch genOS/templates genOS/README.md`.
   - **Repository Root Hygiene & Ephemeral Scratch Isolation:** Inspect the project root `.gitignore`. Ensure ephemeral execution scratch (`.superpowers/`, `.worktrees/`, `.claude/`, `*.tmp`) is ignored. For sidecar setups, offer the user the choice to ignore root AI discovery files (`.agents/`, `.cursor/`, `CLAUDE.md`) via `templates/project-root.gitignore` if they want local-only IDE pointers (keeping `genOS/` runtime files tracked per DEC-014). If ephemeral files were already tracked, run `git rm -r --cached --ignore-unmatch .superpowers .claude .worktrees` to untrack them.
2. **Scan the workspace:**
   - Detect whether this is a brand new project, an existing codebase, a pure prose manuscript repository, or a **hybrid code + research-paper repository**.
   - Note codebase maturity and size (inspect existing source directories or ~20+ source files, excluding `genOS/`, `node_modules/`, `vendor/`, `build/`, `.git/`).
   - Inspect existing configuration or manuscript files (e.g., `package.json`, `go.mod`, `Cargo.toml`, `pyproject.toml`, `Assets/`, `Dockerfile`, `*.tex`, `*.bib`, `manuscript/`, `*.docx`) and cross-reference them with `profiles/` (including any `profiles/local/*/profile.yaml`, which counts as a candidate).
3. **Suggest a Stack Profile:**
   - Present your detected profile suggestion (`web-fullstack`, `backend-services`, `mobile`, `ai-data`, `cli-system`, `gamedev`, `academic-research`, or custom).
   - For **hybrid code + paper repositories**: Note that the repository maintains **one unified `brain/`** and can blend a coding profile with `academic-research` using 1-level `brain/systems/` category subfolders (e.g., `brain/systems/code/` and `brain/systems/research/` with globally unique filenames).
   - **Stop and ask me** to confirm the profile and provide:
     - Project Vision & Core User Value
     - Target Platforms / Environments (or target venue / format for research projects)
     - Scope & Constraints
4. **Populate the Brain upon my reply:**
   - Save intent to `brain/00_PROJECT.md`.
   - If this is an existing codebase, run `guides/prompts/digest.md` (after the human's Vision reply) instead of a free-form scan.
   - If this is a manuscript: scan the chapters and reverse-engineer them into starter `brain/systems/*.md` documents (using category subfolders if hybrid), and record completed paper sections as `done` milestones in `brain/50_ROADMAP.md`.
   - If this is a blank project: scaffold initial system documents using the profile's `starter_systems` and propose initial milestones in `brain/50_ROADMAP.md`.
   - Present the initial roadmap and ask for my approval.

---

## Phase 2: Runtime Tooling & MCP Configuration

Immediately after I approve the roadmap, transition automatically without waiting for another prompt:

1. Read the `recommended_mcps` from the chosen `profiles/<profile>/profile.yaml` (or `profiles/local/<profile>/profile.yaml`).
2. Propose the MCP servers or local tools needed to observe and verify our live environment (e.g., browser/Playwright, container runtime, database, game engine, or PDF/citation reader and Python/R stats runner).
3. **Code Topology *(Graphify)*:**
   - **Skip** only for pure non-coding/prose repositories (no codebase) or blank greenfield repositories with no source tree yet (note that Graphify can easily be added later via `kickoff tooling`).
   - **Existing / mature codebase (including hybrid code + paper repos, or if `graphify-mcp` is in `recommended_mcps`):** Check whether the `graphify` CLI and `graphify-out/graph.json` already exist. If missing, **strongly recommend** enabling local `--code-only` Graphify AST topology and ask for human approval before running the setup:
     1. Install once per machine: `uv tool install "graphifyy[mcp]"` (or `pipx install` / `pip install` fallback)
     2. Create a repo-root `.graphifyignore` restricting scope to source code folders (and excluding prose/manuscript paths such as `paper/`, `manuscript/`, `docs/`, `*.tex`, `*.bib`, `*.docx` in hybrid repos)
     3. Add `graphify-out/` to `.gitignore` and build locally with `graphify extract . --code-only`
     4. Register the MCP server from `profiles/templates/mcp-graphify.json` in `.mcp.json` / `.cursor/mcp.json`
4. If any step requires manual assistance from me (such as installing global packages, downloading binaries, or configuring IDE permissions), explicitly state what you need me to do.
5. Wait for my confirmation that tooling is ready before moving to Phase 3.

---

## Phase 3: AI Stack Activation (Specialist Workforce & Engineering Disciplines)

Immediately after tooling is ready:

1. **Activate Specialist AI Workforce (Agency Agents):**
   - Audit `00_PROJECT.md` and `50_ROADMAP.md` alongside the profile's `recommended_agents` and any custom project needs.
   - Present the recommended Core and Milestone specialist roles with concise rationales and **ask for my confirmation**.
   - Upon confirmation, install the approved agents using the zero-app automated installer:
     ```bash
     python <genos>/guides/scripts/install_agent.py <agent_1> <agent_2> ...
     ```
     This automatically writes `.agents/skills/<slug>/SKILL.md` and `.cursor/rules/<slug>.mdc` with valid frontmatter using Python standard library alone (no desktop app required).
   - Populate `brain/60_AGENTS.md` with the active workforce roster.
2. **Activate Engineering Restraint (Ponytail):**
   - Confirm `.agents/skills/ponytail/SKILL.md` / `.cursor/rules/ponytail.mdc` is active to prevent over-engineering and code bloat.
3. **Activate Code Topology *(if enabled in Phase 2)*:**
   - Confirm `.agents/skills/graphify/SKILL.md` / `.cursor/rules/graphify.mdc` is active.
4. **Activate Execution Rigor (Superpowers):**
   - Confirm pre-packaged Superpowers skills (`brainstorming`, `writing-plans`, `test-driven-development`, `verification-before-completion`) are available.
5. Present the configured AI Stack and wait for my confirmation before proceeding to Phase 4.

---

## Phase 4: Integrity Verification & Day 0 Handoff

1. Run the **Brain Doctor self-check**:
   - Execute `python <genos>/guides/scripts/doctor.py <genos>/brain` and confirm exit code `0` (`OK:`).
2. **Brain Enforcement (Approval-Gated):** Offer to install the genOS pre-commit hook, which blocks commits that stage an invalid brain and never blocks code-only commits: `python <genos>/guides/scripts/hook.py install` (run from the repository root; it chains any existing pre-commit hook). For GitHub repositories, also offer to copy `<genos>/templates/ci/genos-brain.yml` to `.github/workflows/genos-brain.yml` (set `GENOS_DIR` to `.` for root installs). If `core.hooksPath` is set (husky, a shared hooks directory), `install` refuses; suggest adding `python <genos>/guides/scripts/hook.py run` to that tool's pre-commit config instead.
3. **Workspace Hygiene (Prune Unused Profiles):**
   - Delete the unused shipped profile folders in `profiles/` (never `profiles/local/`), keeping only `profiles/README.md`, `profiles/templates/` (if Graphify is used), and our active profile (e.g., `profiles/<selected-profile>/`), so the project repository stays clean and unbloated.
4. **CRITICAL GUARDRAIL:** HALT immediately. Do NOT begin writing implementation code, scaffolding mock files, or executing milestones in this chat session.
5. Print the Day 0 Completion Banner:

```markdown
🎉 Day 0 Setup Complete!
All project memory is locked into the Brain, runtime tools are configured, and the roadmap is active.

To keep context windows 100% clean and avoid context rot:
1. Close this chat session.
2. Open a fresh chat in your IDE whenever you are ready to build Milestone 1.
3. Either type `kickoff` / `batch` or paste:
   - `kickoff` or `guides/prompts/workflow-kickoff.md` (for interactive, step-by-step development)
   - `batch` or `guides/prompts/workflow-batch.md` (for uninterrupted, hands-free batch development)
```
