# genOS User Guide

Welcome to genOS! This guide explains how to use the framework day-to-day. genOS is a universal, stack-agnostic AI operating system: it relies on you (the human) to provide intent, while AI agents handle implementation, state tracking, and memory management.

---

## Commands

genOS uses simple keyword commands. Type them in any AI chat where genOS is loaded:

| Command | What it does |
|---------|-------------|
| `kickoff` | Start or resume a session — BOOTs from brain, checks specialist rules, runs optional Graphify topology check, applies Ponytail restraint, and proposes a plan |
| `kickoff <intent>` | Scoped session — e.g., `kickoff let's build the save system today` or `kickoff execute the approved plan: <path>` |
| `shutdown` | End a session — persists state, verifies Sanity Gate checks, records `session_summary` |
| `status` | Quick read-only summary of current project state |
| `doctor` | Diagnose and auto-repair brain integrity issues |
| `land` | Get a work branch ready to merge (several people, branches or agents) |
| `batch` | Hands-free autonomous execution with QA verification |
| `update` | Verify if local genOS is outdated, propose an Upgrade & Migration Plan for approval, then refresh core files while strictly shielding the Brain |

You can also `@`-mention the corresponding prompt file (e.g., `@workflow-kickoff.md`) for explicit confirmation that the workflow is loaded.

---

## The Unified AI Engineering Stack

genOS coordinates five complementary disciplines into one frictionless workflow:

| Layer | System | Responsibility |
|:---|:---|:---|
| **1. Memory & State** | **genOS** | Project Brain, zero-history recovery, milestone criteria, and atomic SHUTDOWN gates. |
| **2. Specialist Identity** | **Agency Agents** | Domain-specific engineering rules (e.g. `unity-architect`, `backend-architect`) verified before planning. Auto-installed via `guides/scripts/install_agent.py` upon human approval (zero-app Python stdlib installer). |
| **3. Code Topology *(Optional)*** | **Graphify** | Local `--code-only` Tree-sitter AST call graphs (`graphifyy[mcp]`) for instant caller/callee queries. |
| **4. Senior Restraint** | **Ponytail** | The Ladder of Restraint (YAGNI, reuse, stdlib, 1-liner) cuts over-engineering before writing code. |
| **5. Execution Rigor** | **Superpowers** | Test-driven development, subagent-driven task plans, copy-paste handoffs, and verification before completion. |

You do not need to invoke five separate tools. Typing `kickoff` automatically engages the entire stack (and skips Graphify silently if unconfigured).

---

## Day 0: Setup & Initialization

Before you can use genOS for daily development, install and initialize it for your specific project:

### One command *(Recommended — needs uv)*
```bash
uvx genos-cli init --sidecar   # or `uvx genos-cli init` for a root install
```
`init` never overwrites existing files. Other commands, run from the repository root: `uvx genos-cli@latest update`, `uvx genos-cli doctor [--fix]`, `uvx genos-cli install-agent <id>`.

### Option A: 1-Prompt Auto-Install *(no uv — terminal-enabled IDEs)*
Open a brand-new or existing project in Claude Code, Cursor, Antigravity, or Codex and paste:
```text
Install genOS into a `genOS/` subfolder in this repository from https://github.com/verdenef/genOS/archive/refs/heads/main.zip (using a temporary `_genOS_Temp/` folder, then deleting it after):
1. Copy `AGENTS.md`, `CHANGELOG.md`, `LICENSE`, `THIRD_PARTY_NOTICES.md`, `guides/`, `profiles/`, `integrations/`, `templates/`, and `README.md` into `genOS/`.
2. Initialize `genOS/brain/` from `templates/brain/` (do NOT copy the upstream repo's self-hosted `brain/`, `docs/superpowers/`, or `scratch/`).
3. Copy `genOS/templates/sidecar.gitignore` to `genOS/.gitignore` (so Git tracks `genOS/brain/`, `genOS/.gitignore`, and the runtime kernel needed on fresh clones while keeping `templates/` and `README.md` ignored), and append `genOS/templates/project-root.gitignore` to your project root `.gitignore` to prevent ephemeral AI execution scratch (`.superpowers/`, `.claude/`, `*.tmp`) from leaking into commits.
4. Merge `.agents/` and `.cursor/` into the repository root, and create/append root `CLAUDE.md` and a thin root `AGENTS.md` pointer referencing `genOS/AGENTS.md` (preserving any existing files/rules in this repo).
5. Once installed, read `genOS/AGENTS.md` and begin Day 0 setup following `genOS/guides/prompts/setup-init.md`.
```

### Option B: Manual Download *(for sandboxed or offline setups)*
1. **Clean Starter Brain:** Because `brain/` inside the upstream genOS repo tracks genOS itself, copy the clean `_TBD_` files from `templates/brain/` into your project's `brain/` directory (the setup wizard also verifies this).
2. **Root Discovery (if placed in a subfolder like `genOS/`):** Keep `.agents/`, `.cursor/`, a root `CLAUDE.md`, and a thin root `AGENTS.md` pointer referencing `genOS/AGENTS.md` at the repository root.
3. **Sidecar Git Isolation:** When placing genOS in a subfolder (e.g. `genOS/`), copy `templates/sidecar.gitignore` to `genOS/.gitignore` so Git tracks `genOS/brain/`, `genOS/.gitignore`, and the runtime kernel (`AGENTS.md`, `CHANGELOG.md`, `LICENSE`, `THIRD_PARTY_NOTICES.md`, `guides/`, `integrations/`, `profiles/`) while keeping setup scaffolding ignored (`templates/`, `README.md`). If setup scaffolding was previously committed, untrack it cleanly:
   ```bash
   git rm -r --cached --ignore-unmatch genOS/templates genOS/README.md
   ```
4. **Root Gitignore Hygiene:** Append [`templates/project-root.gitignore`](../templates/project-root.gitignore) to your repository root's `.gitignore` to isolate ephemeral scratch (`.superpowers/`, `.claude/`, `*.tmp`). If already committed, untrack them cleanly:
   ```bash
   git rm -r --cached --ignore-unmatch .superpowers .claude .worktrees
   ```

### Repository Structure

```
genOS/
├── AGENTS.md                        # Universal kernel — authoritative operational rules
├── CHANGELOG.md                     # Framework release history
├── CLAUDE.md                        # Claude Code entry point (points to AGENTS.md)
├── README.md                        # Repository overview
├── .agents/skills/                  # On-demand skills (Superpowers, Ponytail, Graphify, genOS commands)
├── .cursor/rules/                   # Cursor IDE rules (genos, ponytail, graphify, Agency Agents)
├── brain/                           # Self-hosted Project Brain tracking genOS itself
├── templates/brain/                 # Pristine (_TBD_) starter Brain templates for new projects
├── templates/sidecar.gitignore      # Git isolation template for downstream sidecars
├── templates/project-root.gitignore # Root gitignore snippet isolating ephemeral AI scratch (.superpowers, .claude)
├── profiles/                        # Stack profiles + profiles/templates/mcp-graphify.json
├── guides/                          # User guide (guide.md) and workflow prompts
│   └── scripts/                     # Framework scripts (doctor.py brain validator, team.py branch tools, install_agent.py installer)
├── docs/superpowers/                # Design specifications and implementation plans
└── integrations/                    # Optional integrations (agency_agents.md)
```

### The All-in-One Setup Wizard

Once genOS is inside your project repository, open a chat with your AI agent and paste:

**`guides/prompts/setup-init.md`**

This interactive wizard guides you through:
1. **Stack Profile Selection:** Detects your stack and suggests a profile from `profiles/`.
2. **Project Brain Setup:** Asks for your vision, initializes `brain/00_PROJECT.md`, proposes milestones.
3. **Runtime Tooling / MCP:** Configures live runtime MCP servers for your stack (including codebase-aware, approval-gated `graphify-mcp` recommendation when an existing coding codebase is detected).
4. **AI Workforce & Skills:** Recommends specialist AI agent roles from `msitarzewski/agency-agents`. Upon human approval, automatically installs them via `guides/scripts/install_agent.py` into `.agents/skills/` and `.cursor/rules/` without any external desktop app, then confirms Ponytail, Graphify, and Superpowers skills.
5. **Doctor Check & Handoff:** Runs integrity check and directs you to start coding in a fresh session.

---

## The Daily Workflow

AI agents have no chat history. Every time you start a new conversation, the agent recovers state exclusively from the Project Brain.

### 1. Starting Work (`kickoff`)

Open a new session and type `kickoff`. The agent will:
- BOOT from the brain and recover full project context
- Read active specialist agent files (`Hard Persona Gate`) and cite 2–3 governing rules
- Optionally verify Graphify code graph freshness and inspect callers/dependencies
- Prune unnecessary complexity via Ponytail's Ladder of Restraint
- Propose a test-driven plan, recommend a **Model Tier** (**Flagship** / **Balanced** / **Fast**), and designate exactly one **`💡 Recommended Execution Command`** (Sequential, SDD, or SDD with timeless Tier Routing per DEC-002) so you never have to guess which method to run
- Wait for your approval before writing code

### 2. Execution

Once you approve the plan, paste the designated **Recommended Execution Command** in the session the recommendation names (new or continued), or just approve in chat to execute in place (or select an alternative if your preferences differ).

### 3. Ending Work (`shutdown`)

Type `shutdown`. The agent will:
- Update the roadmap, progress, and system documents
- Run the mandatory Sanity Gate
- Persist a self-contained `session_summary` and clear or retain `working_on` appropriately
- Instruct you to close the chat

### 4. Next Session

Open a new session. Type `kickoff`. The agent picks up exactly where you left off.

> **Always prefer a new session over compacting.** genOS is designed for zero-history recovery — a fresh BOOT with a clean context window produces better results than a compacted history.

### 5. Autonomous Batch Development

Type `batch` for hands-free execution. The Builder works each task; QA prefers a fresh, independent reviewer subagent that gets the `git diff` and acceptance criteria, falls back to same-session self-review only where subagents are unavailable, and the Batch Completion Summary labels each task's `QA Mode`. Failures get a 2-retry self-healing budget (scope-check failures halt for the human). Requires both a Builder and a QA/Auditor agent registered in `brain/60_AGENTS.md` and installed on disk.

### 6. Diagnostics

Type `doctor` to scan all brain files, auto-repair issues, and output a health report.

### 7. Critical Evaluation of Proposals

When you propose an architectural change, new workflow, or design decision, genOS agents must never agree by default (anti-sycophancy principle, `AGENTS.md`). Before implementing, the agent evaluates the proposal and states at least one concrete risk, trade-off, or alternative.

---

## Optional: Code Topology with Graphify

For medium-to-large codebases, Graphify (PyPI `graphifyy`) maps classes, methods, and call edges locally so agents don't waste tokens hunting across files. During initial setup (`setup-init.md`), tool refresh (`kickoff tooling`), or framework upgrades (`update`), genOS automatically detects existing coding codebases lacking Graphify and proposes approval-gated local configuration:

1. **Install once per machine:**
   ```bash
   uv tool install "graphifyy[mcp]"
   ```
2. **Scope & build locally (offline, no API key):**
   - Create a `.graphifyignore` at repo root to restrict parsing to your source folders (excluding third-party packs, docs, and builds).
   - Add `graphify-out/` to `.gitignore`.
   - Build the initial graph: `graphify extract . --code-only`
   - Refresh incrementally after code edits: `graphify update .`
3. **Wire MCP (optional alongside CLI `graphify explain`):**
   - Use [`profiles/templates/mcp-graphify.json`](../profiles/templates/mcp-graphify.json) in `.mcp.json` / `.cursor/mcp.json` (for Claude Code / Cursor).
   - For standalone desktop apps launched outside a project folder (like Claude Desktop's Chat tab), point `command` and `--graph` to their absolute paths.
4. **Important Limit:** Code graphs are syntactic—agents still run `grep` for string-based lookups (`GameObject.Find`, `FindProperty`, menu paths, scene/prefab files) and Grep-confirm `INFERRED` edges.

---

## Tool Setup (Bootstrapping)

genOS commands work when the agent knows the kernel (`AGENTS.md`) exists. Skills in `.agents/skills/` are read directly off disk during `kickoff`—you do **not** need to upload them manually into Claude settings.

### Tier 1: Auto-Load (Zero Setup)

IDEs that automatically inject repo-root rules into every session. When genOS lives in a subdirectory (e.g., `genOS/`), Day 0 setup places thin root pointers (`AGENTS.md`, `CLAUDE.md`, `.cursor/rules/genos.mdc`) at the repository root pointing to `genOS/AGENTS.md`.

| Tool | Mechanism | User action per session |
|------|-----------|----------------------|
| Antigravity | Root `AGENTS.md` auto-loaded as `<RULE>` | Type `kickoff` |
| Cursor | Root `.cursor/rules/genos.mdc` (`alwaysApply: true`) | Type `kickoff` |
| Claude Code | Root `CLAUDE.md` references `AGENTS.md` (or `genOS/AGENTS.md`) | Type `kickoff` |
| Codex | Root `AGENTS.md` auto-detected at repo root | Type `kickoff` |

### Tier 2: File Access, No Auto-Load

Tools that can read files but don't auto-inject rules.

| Tool | One-time setup | User action per session |
|------|---------------|----------------------|
| Claude Desktop (with filesystem MCP) | Add `AGENTS.md` (or `genOS/AGENTS.md`) as Project Knowledge | Type `kickoff` |
| Grok Bot (with file tools) | Pin `AGENTS.md` path in system prompt | Type `kickoff` |

Claude Desktop Code tab: use `.mcp.json` at the repository root. Chat tab: add `AGENTS.md` as Project Knowledge with absolute MCP paths.

If no Project/pin support: type `Read AGENTS.md and kickoff` (or `Read genOS/AGENTS.md and kickoff` for sidecar installs).

### Tier 3: No File Access

Plain web chats without filesystem access cannot read or write brain files. genOS requires filesystem access.

## Systems

Guidance for creating and maintaining `brain/systems/<Name>.md` files. `brain/systems/README.md` holds only the navigation index (DEC-015).

### What is a System?
In genOS, a "System" is a core architectural pillar of the project (e.g., `SaveSystem`, `Combat`, `Authentication`). It represents a discrete area of functionality with a specific purpose, defined boundaries, and clear responsibilities. 

### Single Source of Truth
**Status and system knowledge live only in each `brain/systems/<Name>.md`.**
- Do not put Status in `brain/systems/README.md`.
- The `Systems Index` table in `brain/systems/README.md` is for navigation only.
- Store only design intent, invariants, dependencies, and notes that cannot be reliably inferred from the implementation source (code, assets, engine).
- **Do not duplicate implementation details** (like specific variable names, API endpoints, or exact code paths) unless strictly necessary for cross-system understanding.

### Relationship to Other Brain Files
- **PROJECT**: Defines the vision. Systems implement the vision.
- **ROADMAP**: Defines milestones. A milestone might require updating or creating a system.
- **DECISIONS**: Architectural choices that shape the system. If a system's core invariants change, a Decision should be recorded.
- **PROGRESS**: Tracks execution state. `systems_in_scope` tells the agent which systems to load into context for the current session.
- **Implementation**: The actual codebase. Systems documents are the semantic truth; the codebase is the implementation truth.

### Naming Conventions
- Use PascalCase for system names (e.g., `SaveSystem.md`, `PlayerMovement.md`).
- Keep names concise and descriptive.

### One Responsibility
- Every system must have exactly **one** primary responsibility.
- If a system becomes too large or handles multiple disparate domains, it must be split.

### Splitting and Merging
- **Split** a system when its responsibilities grow too broad, or when a distinct subsystem emerges that other systems need to depend on independently.
- **Merge** systems if their boundaries blur to the point where they are functionally a single component.
- Always update `DECISIONS.md` when splitting or merging systems, and update the `Systems Index` in `brain/systems/README.md`.

### Directory Structure & Categorization
genOS supports two organizational layouts:
1. **Flat Layout (Default):** For small-to-medium projects, place system documents directly in `brain/systems/<Name>.md`.
2. **1-Level Category Subfolders (Recommended for 10+ Systems):** When systems scale, group them into single-level domain subfolders (e.g. `brain/systems/core/`, `brain/systems/gameplay/`, `brain/systems/ui/`, `brain/systems/network/`, `brain/systems/data/`).

**Critical Invariant — Globally Unique Names:** Every system filename must remain unique across all folders (e.g., only one `Combat.md`). This ensures Obsidian `[[Combat]]` wikilinks and `systems_in_scope: [Combat]` resolve cleanly and deterministically without path ambiguity.

### AI Maintenance
- Create new systems by duplicating `SYSTEM.md`.
- Keep the `Systems Index` table updated.
- Update a system document when its design intent, invariants, dependencies, or Status changes.
- **Do not** update system documents for pure code edits or minor bug fixes that don't alter the architecture.

---

## Prompt Reference

The prompt files for `kickoff`, `shutdown`, `doctor`, `batch`, and `update` are the only homes of those protocols (DEC-015, DEC-018); `AGENTS.md` → Commands names the file to read before executing.

| File | Command Equivalent | Purpose |
|:---|:---|:---|
| `setup-init.md` | *(Day 0 only — paste)* | One-time interactive setup wizard |
| `update.md` | `update` | Safely update genOS framework |
| `doctor.md` | `doctor` | Diagnose and repair the Project Brain |
| `workflow-kickoff.md` | `kickoff` | Start/resume development session |
| `digest.md` | `kickoff digest` | Map an existing codebase into brain systems (DEC-020) |
| `workflow-shutdown.md` | `shutdown` | End session, persist state |
| `workflow-batch.md` | `batch` | Autonomous multi-task execution |
| `workflow-team.md` | `land` | Board, IDs, catching up, approvals, review and landing for several branches |

---

## Obsidian Integration

genOS is natively compatible with **Obsidian**. Open your `brain/` folder as an Obsidian Vault for:
- **Visual Graph Mapping:** See how systems, milestones, and decisions connect via `[[wikilinks]]` (`brain/systems/` supports flat files or 1-level category subfolders).
- **Properties UI:** Edit YAML frontmatter and status fields cleanly.
- **Human-AI Separation:** Plan and direct in Obsidian; let AI execute in your IDE.

---

## Maintenance & Upgrades

### Upgrading genOS

CLI installs can run `uvx genos-cli@latest update`; it shows the changed files and release notes and asks before applying. Upgrading from 3.x: if your old updater stops early, the new `AGENTS.md` asks for a second `update`, which finishes the upgrade and offers to fix the sidecar `.gitignore` (DEC-014); CLI users run `uvx genos-cli@latest doctor --fix` after `update`. When a new version of genOS is released, type `update` (or `@update.md`)—or paste [`guides/prompts/update.md`](prompts/update.md) and point to a legacy `v1`/`v2` `genOS` folder. genOS fetches `main` read-only, checks whether your installation is outdated (stopping cleanly if already current), shows an Upgrade & Migration Plan for approval, refreshes core files (`AGENTS.md`, `guides/`, `profiles/`, root `CLAUDE.md`, core skills/rules), strictly shields your Project Brain and project-installed Agency Agents, and runs Doctor using the updated `AGENTS.md`.

### Standalone Reconfiguration

- **Tooling / MCP:** `kickoff tooling`
- **Codebase digest:** `kickoff digest` (protocol: [`guides/prompts/digest.md`](prompts/digest.md))
- **Workforce:** `kickoff workforce` (or query and install agents directly with `python guides/scripts/install_agent.py --list [keyword]` and `python guides/scripts/install_agent.py <category>/<agent>`)
