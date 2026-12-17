<h1><img src="docs/assets/genos-icon.svg" alt="genOS" width="44" align="absmiddle" /> genOS</h1>

[![genOS version](https://img.shields.io/pypi/v/genos-cli?label=genOS&color=2563eb&style=flat-square)](https://pypi.org/project/genos-cli/)
[![Last Commit](https://img.shields.io/github/last-commit/verdenef/genOS/main?style=flat-square)](https://github.com/verdenef/genOS/commits/main)
[![Supported IDEs](https://img.shields.io/badge/Works%20with-Claude%20Code%20%7C%20Cursor%20%7C%20Antigravity%20%7C%20Codex-4f46e5?style=flat-square)](guides/guide.md#tool-setup-bootstrapping)
[![Stack Profiles](https://img.shields.io/badge/Stack%20Profiles-7-10b981?style=flat-square)](profiles/README.md)
[![Obsidian](https://img.shields.io/badge/Obsidian-Graph%20Ready-7c3aed?style=flat-square&logo=obsidian&logoColor=white)](guides/guide.md#obsidian-integration)
[![License: MIT](https://img.shields.io/badge/License-MIT-f59e0b?style=flat-square)](LICENSE)

[![Watch the genOS showcase video on YouTube](video/thumbnail.png)](https://youtu.be/OP-GMA2pxPo)

<p align="center"><a href="https://youtu.be/OP-GMA2pxPo"><img alt="Watch the showcase on YouTube" src="https://img.shields.io/badge/%E2%96%B6%20Watch%20the%20showcase-YouTube-ff0000?style=for-the-badge&logo=youtube&logoColor=white"></a></p>

**genOS** is a universal, stack-agnostic AI operating system for modern software development: a lightweight, deterministic **Project Brain** that maintains persistent memory across AI agents, chat sessions, and IDEs.

Humans provide intent and approvals. AI maintains the brain. Source code and live runtimes hold implementation truth. genOS stores the architectural and execution knowledge that cannot be inferred from code alone.

---

## The Unified AI Engineering Stack

genOS coordinates five complementary disciplines into one frictionless developer workflow:

| Layer | System | Responsibility |
|:---|:---|:---|
| **1. Memory & State** | **genOS** | Project Brain (`brain/`), zero-history recovery, milestone tracking, and mandatory Sanity Gates. |
| **2. Specialist Identity** | **Agency Agents** | Domain engineering rules (e.g. `unity-architect`, `backend-architect`) verified via the Hard Persona Gate before planning. Auto-installed via `guides/scripts/install_agent.py` upon human approval (no desktop app required). |
| **3. Code Topology *(Optional)*** | **Graphify** | Local, offline `--code-only` Tree-sitter AST call graphs (`graphifyy[mcp]`) for instant caller/callee queries and path analysis. |
| **4. Senior Restraint** | **Ponytail** | The Ladder of Restraint (YAGNI, reuse, stdlib, 1-liner) prunes over-engineering before writing code. |
| **5. Execution Rigor** | **Superpowers** | Test-driven development, subagent-driven task plans, copy-paste handoffs, and verification before completion. |

---

## Architecture Overview

```mermaid
flowchart TD

subgraph group_workflow["Developer Workflow"]
  node_kickoff["Kickoff<br/>[SKILL.md]"]
  node_batch["Batch<br/>[workflow-batch.md]"]
  node_shutdown["Shutdown<br/>[SKILL.md]"]
  node_status["Status<br/>[AGENTS.md]"]
  node_digest["Codebase Digest<br/>[digest.md]"]
end

subgraph group_brain["Project Brain"]
  node_projectbrain[("Project Brain")]
  node_templates["Brain Templates"]
end

subgraph group_extensions["Specialist Extensions"]
  node_specialists["Agency Agents<br/>[agency_agents.md]"]
  node_installer["Agent Installer<br/>[install_agent.py]"]
  node_idefiles["IDE Skills & Rules<br/>[.agents / .cursor]"]
  node_graphify["Graphify Topology<br/>[mcp-graphify.json]"]
  node_ponytail["Ponytail Restraint<br/>[SKILL.md]"]
  node_profiles["Stack Profiles"]
end

subgraph group_maintenance["Maintenance"]
  node_doctor["Doctor<br/>[SKILL.md]"]
  node_update["Update<br/>[SKILL.md]"]
  node_cli["genos-cli<br/>[init / update / doctor]"]
end

node_developer(("Developer"))

node_developer -->|"starts session"| node_kickoff
node_kickoff -->|"boots from"| node_projectbrain
node_kickoff -->|"verifies rules"| node_specialists
node_kickoff -.->|"checks optionally"| node_graphify
node_kickoff -->|"applies filter"| node_ponytail
node_kickoff -->|"proposes handoff"| node_developer
node_developer -->|"starts execution"| node_batch
node_batch -->|"coordinates work"| node_projectbrain
node_developer -->|"closes session"| node_shutdown
node_shutdown -->|"persists progress"| node_projectbrain
node_templates -->|"initializes"| node_projectbrain
node_developer -->|"approves & installs"| node_installer
node_installer -->|"fetches personas"| node_specialists
node_installer -->|"writes skill/rule files"| node_idefiles
node_developer -->|"requests summary"| node_status
node_status -->|"reads progress"| node_projectbrain
node_developer -->|"requests diagnosis"| node_doctor
node_doctor -->|"repairs integrity"| node_projectbrain
node_developer -->|"requests upgrade"| node_update
node_update -->|"verifies drift & runs"| node_doctor
node_kickoff -.->|"uses guidance"| node_profiles
node_developer -->|"maps existing code"| node_digest
node_digest -->|"writes systems"| node_projectbrain
node_digest -->|"checks coverage"| node_doctor
node_developer -->|"installs & upgrades"| node_cli
node_cli -->|"scaffolds"| node_templates
node_cli -->|"runs"| node_doctor

click node_kickoff "https://github.com/verdenef/genOS/blob/main/.agents/skills/genos-kickoff/SKILL.md"
click node_batch "https://github.com/verdenef/genOS/blob/main/guides/prompts/workflow-batch.md"
click node_shutdown "https://github.com/verdenef/genOS/blob/main/.agents/skills/genos-shutdown/SKILL.md"
click node_status "https://github.com/verdenef/genOS/blob/main/AGENTS.md"
click node_projectbrain "https://github.com/verdenef/genOS/tree/main/brain"
click node_templates "https://github.com/verdenef/genOS/tree/main/templates/brain"
click node_specialists "https://github.com/verdenef/genOS/blob/main/integrations/agency_agents.md"
click node_installer "https://github.com/verdenef/genOS/blob/main/guides/scripts/install_agent.py"
click node_idefiles "https://github.com/verdenef/genOS/tree/main/.agents/skills"
click node_graphify "https://github.com/verdenef/genOS/blob/main/profiles/templates/mcp-graphify.json"
click node_ponytail "https://github.com/verdenef/genOS/blob/main/.agents/skills/ponytail/SKILL.md"
click node_profiles "https://github.com/verdenef/genOS/tree/main/profiles"
click node_doctor "https://github.com/verdenef/genOS/blob/main/.agents/skills/genos-doctor/SKILL.md"
click node_digest "https://github.com/verdenef/genOS/blob/main/guides/prompts/digest.md"
click node_cli "https://github.com/verdenef/genOS/tree/main/src/genos_cli"
click node_update "https://github.com/verdenef/genOS/blob/main/.agents/skills/genos-update/SKILL.md"

classDef toneBlue fill:#dbeafe,stroke:#2563eb,stroke-width:1.5px,color:#172554
classDef toneAmber fill:#fef3c7,stroke:#d97706,stroke-width:1.5px,color:#78350f
classDef toneMint fill:#dcfce7,stroke:#16a34a,stroke-width:1.5px,color:#14532d
classDef toneRose fill:#ffe4e6,stroke:#e11d48,stroke-width:1.5px,color:#881337
classDef toneIndigo fill:#e0e7ff,stroke:#4f46e5,stroke-width:1.5px,color:#312e81
class node_kickoff,node_batch,node_shutdown,node_status,node_digest toneBlue
class node_projectbrain,node_templates toneAmber
class node_specialists,node_installer,node_idefiles,node_graphify,node_ponytail,node_profiles toneMint
class node_doctor,node_update,node_cli toneRose
class node_developer toneIndigo
```

---

## Daily Commands

genOS eliminates prompt boilerplate. In any AI chat (Antigravity, Cursor, Claude Code, Claude Desktop, Codex), just type:

| Command | Action |
|:---|:---|
| `kickoff` | BOOTs from the brain, verifies specialist rules, runs the optional Graphify topology check, applies the Ponytail filter, saves a plan to `docs/plans/`, and recommends a model tier plus one execution command (Sequential, SDD, or SDD with tier routing). |
| `kickoff <intent>` | Scoped session, e.g. `kickoff fix the login flow` or `kickoff execute the approved plan: <path>`. |
| `kickoff digest` | Maps an existing codebase (or its unmapped parts) into brain systems, with your approval of the system map. |
| `kickoff tooling` / `kickoff workforce` | Refresh MCP tooling (Graphify) / re-audit the specialist agent roster. |
| `shutdown` | Verifies milestone criteria, runs the mandatory Sanity Gate, and persists cold-start execution RAM. |
| `doctor` | Validates the brain and repairs what it safely can. |
| `status` | Quick read-only summary of the current milestone and execution RAM. |
| `land` | Get a work branch ready to merge: catch up with the default branch, verify the result, remove the branch's progress file. |
| `batch` | Autonomous multi-task execution: Builder work reviewed by an independent QA subagent where the host supports one (labelled `QA Mode` in the summary). |
| `update` | Upgrades the framework files with your approval, never touching `brain/` or your code, then runs Doctor. |

Each command's full protocol lives in one file under [`guides/prompts/`](guides/prompts/), named in the `AGENTS.md` Commands table.

**CLI** (`uvx genos-cli <command>`, stdlib only, Python 3.9+): `init [--sidecar] [--hook]`, `update [--yes] [--keep-profiles|--overwrite-profiles]`, `doctor [--fix] [--coverage] [--budget] [--scope [REV]] [--check-update]`, `install-agent`. `doctor --coverage` lists source areas no brain system maps; `--budget` checks BOOT stays under 32 KiB; `--scope` checks changed files against the systems in scope. `update` exits 1 on unresolved profile conflicts.

### Timeless Model Tiers
genOS recommends models by capability tier rather than hardcoded version strings:
- **Flagship** (`kickoff` planning, `batch`, complex architecture) — start in a **new session**.
- **Balanced** (daily implementation, tweaks, debugging) — continue only if context is clean.
- **Fast** (`shutdown`, `doctor`, `status`) — minimal token overhead.

---

## Repository Structure

```
genOS/
├── AGENTS.md                        # Universal kernel: authoritative operational rules (loaded every session)
├── CHANGELOG.md                     # Release history and upgrade notes
├── CLAUDE.md                        # Claude Code entry point (points to AGENTS.md)
├── LICENSE / THIRD_PARTY_NOTICES.md # MIT license and upstream attributions
├── pyproject.toml                   # genos-cli package (version read from AGENTS.md)
├── .agents/skills/                  # On-demand skills (Superpowers, Ponytail, Graphify, genOS commands)
├── .cursor/rules/                   # Cursor IDE rules (genos, ponytail, graphify, Agency Agents)
├── .github/workflows/               # CI (tests, BOOT budget) and tag-triggered PyPI release
├── brain/                           # Self-hosted Project Brain tracking genOS itself
│   ├── 00_PROJECT.md                # Intent, scope, constraints
│   ├── 20_PROGRESS.yaml             # Cold-start execution RAM
│   ├── 30_DECISIONS.md              # Decision records (DEC-XXX)
│   ├── 40_BACKLOG.md                # Queue for non-milestone work
│   ├── 50_ROADMAP.md                # Milestone definitions and criteria
│   ├── 60_AGENTS.md                 # Approved AI workforce roster
│   └── systems/                     # One document per system
├── guides/
│   ├── guide.md                     # User guide and tool setup
│   ├── prompts/                     # One protocol file per command (kickoff, shutdown, doctor, batch, team, update, digest, setup-init)
│   └── scripts/                     # doctor.py (brain validator), hook.py (pre-commit), team.py (branches), install_agent.py
├── integrations/                    # Optional integrations (agency_agents.md)
├── profiles/                        # Stack profiles + profiles/templates/mcp-graphify.json
├── src/genos_cli/                   # CLI: init, update, doctor, install-agent
├── templates/                       # Starter brain (_TBD_), sidecar/root .gitignore snippets, ci/genos-brain.yml
├── tests/                           # Unit, lifecycle, CLI end-to-end, and agent smoke tests
└── docs/                            # plans/, superpowers/ specs, plans and live-run reports
```

---

## Quickstart

### Day 0: Install Into a Project (new or existing)

#### One command *(Recommended — needs [uv](https://docs.astral.sh/uv/))*
From your repository root:
```bash
uvx genos-cli init --sidecar   <h1><img src="docs/assets/genos-icon.svg" alt="genOS" width="44" align="absmiddle" /> genOS</h1> in genOS/, discovery pointers at the root
uvx genos-cli init             # or: genOS at the repository root (new repositories)
```
Add `--hook` to also install the pre-commit hook. Then open your AI chat and paste `genOS/guides/prompts/setup-init.md` (root installs: `guides/prompts/setup-init.md`). `pipx run genos-cli init` works too.

**Existing codebase?** Day 0 setup maps it into brain systems with [`guides/prompts/digest.md`](guides/prompts/digest.md): you approve the system map, and inferred rules are marked for you to confirm. Already on genOS? Type `kickoff digest`; `genos doctor --coverage` lists code no system maps yet.

#### Option A: 1-Prompt Auto-Install *(no uv — Claude Code, Cursor, Antigravity, Codex)*
Open your project in an AI IDE/CLI with terminal access and paste:
```text
Install genOS into a `genOS/` subfolder in this repository from https://github.com/verdenef/genOS/archive/refs/heads/main.zip (using a temporary `_genOS_Temp/` folder, then deleting it after):
1. Copy `AGENTS.md`, `CHANGELOG.md`, `LICENSE`, `THIRD_PARTY_NOTICES.md`, `guides/`, `profiles/`, `integrations/`, `templates/`, and `README.md` into `genOS/`.
2. Initialize `genOS/brain/` from `templates/brain/` (do NOT copy the upstream repo's self-hosted `brain/`, `docs/superpowers/`, or `scratch/`).
3. Copy `genOS/templates/sidecar.gitignore` to `genOS/.gitignore` (so Git tracks `genOS/brain/`, `genOS/.gitignore`, and the runtime kernel needed on fresh clones while keeping `templates/` and `README.md` ignored), and append `genOS/templates/project-root.gitignore` to your project root `.gitignore` to prevent ephemeral AI execution scratch (`.superpowers/`, `.claude/`, `*.tmp`) from leaking into commits.
4. Merge `.agents/` and `.cursor/` into the repository root, and create/append root `CLAUDE.md` and a thin root `AGENTS.md` pointer referencing `genOS/AGENTS.md` (preserving any existing files/rules in this repo).
5. Once installed, read `genOS/AGENTS.md` and begin Day 0 setup following `genOS/guides/prompts/setup-init.md`.
```

#### Option B: Manual Download *(for sandboxed or offline setups)*
1. Download or clone `verdenef/genOS` into your repository (either at root or inside a `genOS/` subfolder). If you cloned into a subfolder, delete `genOS/.git` so your repository tracks it.
2. Because `brain/` in this upstream repo tracks **genOS itself**, initialize your project's `brain/` directory from [`templates/brain/`](templates/brain/) (or let `setup-init.md` reset it for you).
3. If installing inside a subfolder like `genOS/`:
   - Keep `.agents/`, `.cursor/`, a root `CLAUDE.md`, and a thin root `AGENTS.md` pointer referencing `genOS/AGENTS.md` at your repo root so Antigravity, Codex, Claude Code, and Cursor auto-detect them.
   - Copy [`templates/sidecar.gitignore`](templates/sidecar.gitignore) to `genOS/.gitignore` so Git tracks `genOS/brain/`, `genOS/.gitignore`, and the runtime kernel needed on fresh clones (`AGENTS.md`, `CHANGELOG.md`, `LICENSE`, `THIRD_PARTY_NOTICES.md`, `guides/`, `integrations/`, `profiles/`) while keeping setup scaffolding ignored. (If setup scaffolding was previously committed: `git rm -r --cached --ignore-unmatch genOS/templates genOS/README.md`).
   - Append [`templates/project-root.gitignore`](templates/project-root.gitignore) to your repository root's `.gitignore` to isolate ephemeral scratch (`.superpowers/`, `.claude/`, `*.tmp`). (If already committed: `git rm -r --cached --ignore-unmatch .superpowers .claude .worktrees`).
4. Open your AI chat and paste [`guides/prompts/setup-init.md`](guides/prompts/setup-init.md).

### Day 1+: Daily Workflow
1. Open a fresh chat and type **`kickoff`**.
2. Review the plan, then copy-paste the designated **Recommended Execution Command** into the session it recommends (new or continued), or approve in chat to execute in place.
3. When done, type **`shutdown`**.

### Upgrading genOS
- **4.x installs:** run `uvx genos-cli@latest update` from the repository root (or type `update` in chat). It lists changed files and release notes, applies only after you confirm, and never touches `brain/` or your files.
- **3.x and older (v1/v2):** run `uvx genos-cli@latest update` from the repository root, or paste this into your agent's chat:
  ```text
  Run the genOS update protocol from https://raw.githubusercontent.com/verdenef/genOS/main/guides/prompts/update.md
  ```
  Pointing at the latest file matters: a bare `update` follows your old local `update.md`, which can stop early, and genOS then asks for a second `update` to finish. Either way you get an Upgrade & Migration Plan to approve first.

See [`CHANGELOG.md`](CHANGELOG.md) for each release's changes and "Upgrading from" notes.

### Optional: Local Code Topology with Graphify
If you work on large codebases, install Graphify locally (powered by PyPI [`graphifyy`](https://pypi.org/project/graphifyy/)). Both Day 0 setup (`setup-init.md`) and framework upgrade (`update` / `kickoff tooling`) detect existing coding codebases and offer approval-gated configuration:
```bash
uv tool install "graphifyy[mcp]"
graphify extract . --code-only
```
Then ignore `graphify-out/` in `.gitignore`, scope code folders in `.graphifyignore`, and register `graphify-mcp --graph graphify-out/graph.json` from [`profiles/templates/mcp-graphify.json`](profiles/templates/mcp-graphify.json). When unconfigured, genOS agents silently fall back to standard text search.

For the full walkthrough, see the [genOS User Guide](guides/guide.md).  
**For AI agents:** Read and follow [`AGENTS.md`](AGENTS.md).

---

## Core Principles

1. **Zero-Chat-History Recovery:** Agents recover state from the Project Brain alone. No token degradation or context rot.
2. **Deterministic Ownership:** Every piece of project truth has exactly one authoritative file.
3. **Enforced Integrity:** `doctor.py` validates the brain at every SHUTDOWN Sanity Gate, in an optional pre-commit hook, and in CI.
4. **Local-Only Code Topology:** Graphify AST parsing uses `--code-only` offline without sending code to external LLMs, paired with Grep checks for runtime strings and scene/prefab refs.
5. **On-Disk Skills:** Skills in `.agents/skills/` are read dynamically from disk during `kickoff`—no manual UI settings uploads required.
6. **Zero-App Workforce Automation:** Specialist Agency Agents from `msitarzewski/agency-agents` install directly via `guides/scripts/install_agent.py` upon human approval—requiring only Python 3 stdlib, with zero external tools or desktop apps.
7. **Lean, Bounded BOOT:** Each protocol has exactly one home, loaded only when its command runs; BOOT stays under a 32 KiB budget checked in CI.
8. **Critical Evaluation of Proposals:** Agents must never agree by default. When the human proposes an architectural, workflow, or design change, the agent must evaluate and state at least one concrete risk, trade-off, or alternative before implementing.

---

## Acknowledgments & Third-Party Licenses

genOS integrates and builds upon these open-source projects:

- **[Superpowers (`obra/superpowers`)](https://github.com/obra/superpowers)** by Jesse Vincent *(MIT License)* — Structured ideation, test-driven execution plans, subagent-driven workflows, and verification gates.
- **[Ponytail (`DietrichGebert/ponytail`)](https://github.com/DietrichGebert/ponytail)** by DietrichGebert *(MIT License)* — The Ladder of Restraint preventing over-engineering and unnecessary code bloat.
- **[Agency Agents (`msitarzewski/agency-agents`)](https://github.com/msitarzewski/agency-agents)** by AgentLand Contributors *(MIT License)* — Specialist domain agent personas fetched on demand via `guides/scripts/install_agent.py`.
- **[Graphify (`Graphify-Labs/graphify`)](https://github.com/Graphify-Labs/graphify)** *(Apache-2.0)* — Local, offline `--code-only` Tree-sitter AST knowledge graphs and MCP tooling (`graphifyy`).

Full license texts and copyright notices are preserved in [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).

---

## License

genOS is released under the [MIT License](LICENSE).
