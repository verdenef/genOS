# AI Workforce Protocol (Agency Agents Integration)

This document defines the standard protocol for recommending and assembling an AI workforce using specialist agents.

## When to Execute
Do not evaluate or recommend an AI workforce until the project vision (`00_PROJECT.md`) and initial milestones (`50_ROADMAP.md`) are well-defined. 

## The Protocol

When tasked with assembling or reviewing the AI workforce, the AI must follow these exact steps:

1. **Audit the Project:** Read `00_PROJECT.md`, `20_PROGRESS.yaml` (`working_on`, `systems_in_scope`), `50_ROADMAP.md`, `30_DECISIONS.md`, and active `brain/systems/*.md` documents. Determine the specific technical disciplines, workflows, and skills required for the project.
2. **Locate the Catalog:** Browse or query the available Agency Agents catalog from the official repository (`https://github.com/msitarzewski/agency-agents`).
   - genOS relies directly on `msitarzewski/agency-agents` as its official source for specialized agent personas, workflows, and skills.
   - Stack profiles in `profiles/` specify recommended agent paths from this catalog.
   - Query or search available upstream agents with the built-in installer:
     ```bash
     python <genos>/guides/scripts/install_agent.py --list [keyword]
     ```
     *(e.g., `python guides/scripts/install_agent.py --list unity` or `python guides/scripts/install_agent.py --list backend`)*
   - Inspect already-installed agents in `.agents/skills/` and `.cursor/rules/`.
3. **Formulate Recommendations:** Based on the audit and the catalog, group recommended agents into the following categories:
   - **Core Agents:** Essential for the life of the project.
   - **Milestone Agents:** Needed only for the current active milestone.
   - **Optional Specialists:** Beneficial but not strictly required.
   - **Unnecessary Agents:** Explicitly state which agents in the catalog should be avoided (e.g., to reduce noise or because they don't fit the stack).
4. **Explain the Rationale:** Provide a clear reason for *every* recommendation.
5. **Wait for Approval (Mandatory Human Gate):** Present the recommendations to the human. **Never auto-install before approval.** The human operator must approve the agent roster before any installation command runs.
6. **Automated Installation (Zero-App Installer):** Once approved by the human, install the agents using the zero-dependency Python script:
   ```bash
   python <genos>/guides/scripts/install_agent.py <agent_ref_1> [<agent_ref_2> ...]
   ```
   *(e.g., `python guides/scripts/install_agent.py game-development/unity-developer engineering/backend-architect`)*
   - Accepts `<category>/<slug>.md`, `<category>/<slug>` (without `.md`), GitHub blob/tree URLs, or raw URLs.
   - Automatically writes verbatim markdown with valid YAML frontmatter to both:
     - `.agents/skills/<slug>/SKILL.md` (for Claude Code, Antigravity, and portable on-disk skills)
     - `.cursor/rules/<slug>.mdc` (for Cursor IDE)
   - Zero external dependencies: uses only Python 3 standard library modules (no desktop app, no pip install).
   - Use `--force` to overwrite existing files if an agent needs updating.
   - The installer resolves the catalog ref (default `main`) to a commit SHA, fetches from that SHA, and records it in the provenance marker; `--ref <sha>` reinstalls that exact commit.
   - **Offline / Manual Fallback:** If Python is unavailable, look up the catalog commit SHA (`https://api.github.com/repos/msitarzewski/agency-agents/commits/main`, field `sha`) and download the raw markdown from `https://raw.githubusercontent.com/msitarzewski/agency-agents/<sha>/<category>/<agent>.md` (not a `/blob/` page), so the install records the commit it fetched (DEC-019). Write it the way the installer does (`_render_skill_md`, `_render_cursor_mdc` in `install_agent.py`): the same frontmatter (`SKILL.md`: `name: <slug>` and a quoted `description`; `.mdc`: quoted `description`, `globs: ""`, `alwaysApply: false`), with the description taken from the upstream `description:`; then the `<!-- genos:agency-agent source=msitarzewski/agency-agents/<category>/<agent>.md@<sha> -->` provenance marker; then the upstream file's body verbatim, after its own frontmatter (so the file never has two frontmatter blocks), into `.agents/skills/<slug>/SKILL.md` and `.cursor/rules/<slug>.mdc`. Without the marker, `update` shielding and `install_agent.py --force` do not recognize the agent.
7. **Update the Brain:** Once installed, record the active workforce in `brain/60_AGENTS.md`.

## Lifecycle Maintenance
The AI must periodically re-evaluate this workforce recommendation whenever the project scope (`00_PROJECT.md`) or the roadmap (`50_ROADMAP.md`) changes significantly, or as active execution progresses:
- **Workforce Gap Check (Automatic Kickoff):** Runs in `guides/prompts/workflow-kickoff.md` step 3 (Hard Persona Gate); that file is its home. After a codebase digest (`guides/prompts/digest.md`), it may offer `engineering/engineering-codebase-onboarding-engineer` as an optional specialist for large codebases.
- **Explicit Re-Audit (`kickoff workforce`):** Run a comprehensive progress-based re-evaluation across `00_PROJECT.md`, `20_PROGRESS.yaml` (`working_on`, `systems_in_scope`), `50_ROADMAP.md`, `30_DECISIONS.md`, and active `brain/systems/*.md` documents. When changing active milestones, promote Deferred Agents whose milestone has become active, and prompt the human before installing newly needed Milestone Agents or retiring completed ones. Retiring moves the agent to `## Removed Agents` in `brain/60_AGENTS.md` with date and reason; after the human approves, delete its `.agents/skills/<slug>/` and `.cursor/rules/<slug>.mdc` (reinstalling takes one command).
