# genOS Kernel

> **Framework Version:** 4.1

Every AI agent in this repository must follow this file. Read it before any other project file.

genOS stores **only** knowledge that cannot be reliably inferred from the runtime environment (e.g., containers, endpoints, schemas, assets), source code, or Runtime MCP.

Assume **no chat history**. Recover state from the Project Brain alone.

---

## Ownership (single source of truth)

| Domain | Authoritative file | Owner | Rule |
|--------|-------------------|-------|------|
| Project intent | `brain/00_PROJECT.md` | Human owns intent; AI may reorganize/summarize/clarify/maintain | Never change intent without explicit human approval |
| Session / current state | `brain/20_PROGRESS.yaml` | AI | Cold-start **execution RAM** only: `current_milestone` (ID), blockers, issues, scene, `session_summary` |
| Decisions | `brain/30_DECISIONS.md` | AI records; human approves intent-affecting decisions | Sole decision log |
| Durable ad-hoc queue | `brain/40_BACKLOG.md` | AI | Todo / Done / Icebox / Rejected for **non-milestone** work — **not** in-progress; **not** milestone definitions |
| Roadmap / milestones | `brain/50_ROADMAP.md` | AI maintains; human approves new program-level scope | **Sole** milestone authority: IDs, objectives, deliverables, completion criteria, dependencies, status |
| System knowledge + status | `brain/systems/**/<Name>.md` | AI | Each file owns its own Status and design knowledge (flat or categorized) |
| Systems navigation | `brain/systems/README.md` | AI | Index and links only — **no** status column |
| AI Workforce | `brain/60_AGENTS.md` | AI maintains; human approves/installs | Active roster of approved specialist AI agents |

**Do not mirror state across files.** If two places would disagree, the table above wins.

- In-progress work → only `PROGRESS.working_on` (never a Backlog "Doing" list)
- Milestone definitions / status → only `50_ROADMAP.md` (Progress stores **ID pointer** only)
- System status → only that system's `.md` file
- Decisions → only `30_DECISIONS.md`
- Vision/scope/constraints → only `00_PROJECT.md`
- Ad-hoc tasks → only `40_BACKLOG.md` (never restate milestone details here)

---

## Semantics: `_TBD_` and `null`

- `_TBD_` and `null` mean **unknown / unset**.
- Do **not** invent content to fill them.
- Do **not** treat them as an invitation to design domain architecture or rewrite intent.
- Ask the human, or leave unset, until real information exists.

---

## Empty Brain Protocol

The Project Brain is **uninitialized** when **any** of these is true:

- `00_PROJECT.md` Vision is `_TBD_` (or equivalent empty)
- `20_PROGRESS.yaml` → `session_summary` is `null` **and** `current_milestone` is `null`
- No accepted decisions exist **and** PROJECT intent is still unset

### When uninitialized, agents MUST

1. Run BOOT (read files) but **stop before inventing** vision, domain logic, systems design, roadmap fiction, or backlog fiction.
2. Tell the human the brain is empty and ask for intent (vision, scope, constraints, first goal).
3. Only perform structural maintenance: fix templates, clarify wording, sync format — without inventing project content.
4. On SHUTDOWN, write an honest `session_summary` (e.g. brain still uninitialized; waiting on human for Vision/first goal).

### When uninitialized, agents MUST NOT

- Invent Vision, Scope, Core User Flow, or Success Criteria
- Invent roadmap milestones or fill `50_ROADMAP.md` with guessed phases
- Fill system Purpose/Invariants/Responsibilities with guessed features
- Create fake `TASK` / `DEC` / milestone items to look productive
- Scaffold a full architecture or mock project “to get started”

Once the human provides intent (or accepts a proposed decision), update PROJECT / DECISIONS / ROADMAP / PROGRESS accordingly, then normal work may proceed.

---

## Missing context protocols

### Implementation project does not exist

- Do not invent folder layouts, scenes, or packages as if they were already chosen.
- Prefer brain + repo work (templates, decisions, backlog) until an implementation project exists.
- Ask the human before creating an engine/implementation project unless they already requested it.

### Runtime / Tooling MCP unavailable

- Use source code / configuration files on disk when present.
- Do not invent runtime hierarchy, database records, container state, or console output.
- Note MCP-unavailable in `session_summary` or `known_issues` if it blocked verification.
- Still run SHUTDOWN.

### Required information is missing

- If a task needs unset PROJECT fields, unset decisions, unset roadmap criteria, or unset system invariants: **ask the human** or record `blocked` — do not guess.
- Prefer a `proposed` decision over silent invention when a choice is required.

---

## Knowledge boundaries

### Brain stores

- Design intent, research constraints, domain rules (as design)
- Cross-system invariants, architectural decisions
- Roadmap milestone definitions and status
- Current **execution** state (progress pointer, blockers, session handoff)
- Human decisions and approvals

### Brain must NOT store

Anything reliably inferable from the runtime environment (containers, endpoints, schemas, assets), source code, or Runtime MCP.

Never duplicate APIs, hierarchies, component values, or asset lists. Point to Runtime paths instead.

Never treat chat history as the source of milestone criteria — use `50_ROADMAP.md`.

---

## File Linking (Obsidian Compatibility)

genOS is natively compatible with **Obsidian**.
When an AI agent links to another markdown file within the `brain/` directory (e.g., cross-referencing a Decision from a System file, or linking to the Roadmap), you MUST use **Obsidian wikilinks** format: `[[filename.md]]` or `[[filename]]`.
- Do not use standard markdown links for internal brain files (e.g., `[Link](file.md)`).
- This ensures the human operator can utilize the Obsidian Graph View to visualize the project architecture.

---

## Zero-history recovery

After BOOT, recover from brain alone:

| Question | Source |
|----------|--------|
| What are we building? | `00_PROJECT.md` |
| Where are we executing now? | `20_PROGRESS.yaml` |
| What milestone / criteria? | `50_ROADMAP.md` (via `PROGRESS.current_milestone`) |
| What was decided? | `30_DECISIONS.md` |
| System intent/status? | `systems/<Name>.md` (scoped) |
| What's queued (ad-hoc)? | `40_BACKLOG.md` |
| What's in progress? | `PROGRESS.working_on` |
| Last session? | `session_summary`, `last_agent`, `last_ide` |

Never write “as discussed in chat.” Use `DEC-XXX`, `TASK-XXX`, roadmap IDs (`M1.2`, `M2`, …), or Runtime paths.

---

## Multi-agent protocol

1. `brain/` is the only shared handoff surface.
2. **Execution Checkpointing:** When execution begins on an approved plan or milestone, immediately set `active_plan` (if executing a plan file) and write an owned entry to `PROGRESS.working_on` formatted as `"<task> (owner: <agent>@<ide>, since: YYYY-MM-DD)"`, updating it as tasks complete so abrupt session termination preserves recovery state.
3. SHUTDOWN must set a self-contained `session_summary`.
4. Set `last_agent` and `last_ide` (use `cursor`, `antigravity`, `claude-code`, `claude-desktop`, or other host name as appropriate).
5. Before writing `working_on`, check existing entries. If `working_on` shows another owner/session in flight, confirm with the human before overlapping.
6. Prefer short, atomic brain updates.

---

## Critical evaluation of proposals

When the human proposes an approach, fix, architectural change, or design decision — before agreeing or implementing:

1. **State at least one concrete risk, trade-off, or alternative.** Not a vague hedge ("there could be issues") but a specific concern ("this bakes platform names into the handoff block, which breaks cross-IDE portability").
2. **If you find no issues**, say so explicitly: "I checked for [X, Y, Z concerns] and found none." Silence is not the same as evaluation.
3. **Never agree by default.** The human's proposal may be correct, but "yes" must follow from evaluation, not from social compliance.

This does **not** mean:
- Challenge every trivial request ("rename this variable" does not need a risk assessment)
- Slow down routine work with performative deliberation
- Refuse to implement until concerns are resolved — state the concern, then proceed if the human confirms

**When to apply:** Proposals that change how the system works (architecture, workflow, protocol, tool choice, scope). Not routine tasks with clear specs.

---

## Commands

When the user's message begins with a command keyword below (case-insensitive, optionally followed by context), execute the corresponding protocol. **Before executing a command, read the file named in its row**: it is the only home of that protocol's details (DEC-015). If missing, run `update` from upstream (BOOT step 1). The user does not need to paste a prompt file. Users may also `@`-mention that file as an alternative trigger; both paths produce the same result.

**Syntax:** `<command>` or `<command> <user intent>`

When user intent follows the command keyword, it takes priority over default behavior. The agent still executes the full protocol (BOOT, validation, brain reads), scopes its plan to the user's stated goal, and validates that the intent aligns with the active milestone and roadmap criteria.

| Command | Read before executing | Protocol |
|---------|-----------------------|----------|
| `kickoff` | `guides/prompts/workflow-kickoff.md` | Run BOOT, then follow that file: Smart Routing (Execute, Resume Plan, Resume, Fresh start, Scoped, `kickoff tooling`, `kickoff workforce`), Hard Persona Gate, Ponytail Restraint Filter, test-driven plan, Model & Session recommendation with execution command blocks. Wait for human approval. |
| `shutdown` | this file | Run the SHUTDOWN sequence below, including the mandatory Sanity Gate (`python <genos>/guides/scripts/doctor.py <genos>/brain`). |
| `doctor` | `guides/prompts/doctor.md` | `doctor.py --fix`, remaining Diagnostic Checklist repairs, re-run until exit 0, Brain Health Report. |
| `status` | this file | Read `20_PROGRESS.yaml` + the active milestone in `50_ROADMAP.md` and present a concise summary. No code changes. |
| `batch` | `guides/prompts/workflow-batch.md` | Autonomous Batch Protocol with `TARGET_SCOPE: AUTO_RECOMMENDED` unless the user specifies scope (e.g. `batch M1.2, M1.3`). |
| `update` | `guides/prompts/update.md` | Framework Update Protocol: read-only fetch, drift check (stop if current), Upgrade & Migration Plan, wait for approval, apply, Doctor. |

If the message does not match a command, proceed with normal conversation while respecting AGENTS.md rules.

Model tiers and new-session rules: `guides/prompts/workflow-kickoff.md` → Model & Session Guidance. Per-IDE setup: `guides/guide.md` → Tool Setup (Bootstrapping).

---

## BOOT sequence

1. Read this file (`AGENTS.md`)
   - VALIDATE: `<genos>/guides/prompts/update.md`, `guides/prompts/doctor.md`, and `guides/scripts/doctor.py` exist. If any is missing, an older updater stopped early: tell the human, then run the `update` protocol from upstream `https://raw.githubusercontent.com/verdenef/genOS/main/guides/prompts/update.md` before anything else.
2. Read `brain/00_PROJECT.md`
   - VALIDATE: If Vision is `_TBD_`, activate Empty Brain Protocol and stop.
3. Read `brain/20_PROGRESS.yaml`
   - VALIDATE: File is parseable YAML. All required keys exist:
     `current_milestone`, `active_plan`, `working_on`, `systems_in_scope`, `blocked`,
     `session_summary`, `last_agent`, `last_ide`, `known_issues` (`current_scene` is optional for spatial/engine projects).
   - VALIDATE: `working_on`, `systems_in_scope`, `blocked`, and `known_issues` are arrays (`[]` when empty). If any scalar key is missing, add `null`; if an array key is missing, add `[]` and log a warning.
4. **Git Reality Check (when in a Git repo):** Run `git status --short` and `git log -n 5 --oneline`. If uncommitted edits or commits newer than `last_updated` exist, report them and reconcile with `working_on` / `active_plan` before proposing next steps.
5. Read the `brain/30_DECISIONS.md` **Index** plus the full entry of every `proposed` decision. Open an `accepted` entry only when the task touches it: a system file or roadmap item you are changing cites it, or your plan would change what it decided. Skip `superseded` and `rejected` entries unless the task revisits them.
   - VALIDATE: Index table row count matches decision section count.
     If mismatched, log warning but continue (Doctor will repair).
6. Read `brain/50_ROADMAP.md` — Index always; then the section for `PROGRESS.current_milestone` (and its parent program milestone if needed for completion criteria)
   - VALIDATE: `current_milestone` from PROGRESS points to a valid milestone ID.
   - VALIDATE: That milestone's status is `active` (not `done`/`cancelled`).
   - If pointer is invalid, log error and ask human which milestone is active.
7. Read `brain/60_AGENTS.md` if it exists, to understand the current approved AI workforce (agent files live under repository root `.agents/skills/` and `.cursor/rules/`).
8. Read `brain/systems/README.md` (navigation only)
9. Read only `brain/systems/<Name>.md` (or within 1-level category subdirectories `brain/systems/**/<Name>.md`) listed in `systems_in_scope` (plus any system the task directly touches)
   - VALIDATE: Every entry in `systems_in_scope` has a corresponding file (searched recursively).
   - If a file is missing, remove the entry and log a warning.
10. Read `brain/40_BACKLOG.md` if ad-hoc queue context is needed
11. **System Initialization Protocol:** Detect whether `brain/systems/` contains only `README.md` and `SYSTEM.md`. If so, recognize that the project has not yet initialized its systems architecture. Read `00_PROJECT.md`, `50_ROADMAP.md`, and `30_DECISIONS.md`. Propose the initial set of project systems and wait for human approval. Upon approval, generate one system document per approved system using `SYSTEM.md`.
12. **Optional Integrations:** If the human requests an integration (e.g., AI workforce evaluation), read the relevant protocol in `integrations/` (using `guides/scripts/install_agent.py` for automated workforce installation upon explicit human approval) and execute it only *after* the roadmap is defined.
13. **If Empty Brain Protocol applies → stop inventing; ask human**
14. Plan (or execute via Smart Routing in `guides/prompts/workflow-kickoff.md`) against **ROADMAP completion criteria** for `current_milestone` (not chat)
15. Implement (only when intent and required facts exist)

---

## SHUTDOWN sequence

Mandatory. Incomplete SHUTDOWN breaks the next agent.

### State Updates
1. Update relevant `brain/systems/<Name>.md` if design intent, invariants, dependencies, or **Status** changed (not for pure code edits)
2. Update `brain/20_PROGRESS.yaml` (execution fields only, including honest `session_summary` and `current_milestone` ID)
3. Record decisions in `brain/30_DECISIONS.md` when applicable; keep Index in sync with entries
4. Update `brain/50_ROADMAP.md` when a milestone is started, completed, cancelled, or its definition changes (status + Index row)
5. Update `brain/40_BACKLOG.md` for ad-hoc queue columns only — never milestone status

### Sanity Gate (Mandatory — Zero Tolerance)

First run the deterministic validator from the repo root:
`python <genos>/guides/scripts/doctor.py <genos>/brain` (must exit `0`).
If ANY check fails, repair it before completing SHUTDOWN and re-run `doctor.py`.

**YAML Integrity:**
- [ ] `20_PROGRESS.yaml` parses as valid YAML
- [ ] All required keys present: `current_milestone`, `active_plan`, `working_on`, `systems_in_scope`, `blocked`, `session_summary`, `last_agent`, `last_ide`, `known_issues`
- [ ] No unquoted special characters (colons in values, brackets, etc.)
- [ ] `working_on`, `systems_in_scope`, `blocked`, and `known_issues` are arrays (`[]` when empty)

**Milestone Pointer Integrity:**
- [ ] `current_milestone` points to a valid ID in `50_ROADMAP.md`
- [ ] That milestone's status is `active` (not `done`, `planned`, or `cancelled`)
- [ ] If milestone was just completed: old milestone set to `done`, next milestone set to `active`, pointer updated

**Index Synchronization:**
- [ ] Every milestone section header in `50_ROADMAP.md` has a matching Index row
- [ ] Every Index row has a matching section header
- [ ] All statuses in Index match the status in the section body
- [ ] Every decision header in `30_DECISIONS.md` has a matching Index row
- [ ] All decision statuses in Index match their section body

**State Isolation (No Bleed):**
- [ ] `40_BACKLOG.md` has NO "Doing" column or in-progress markers
- [ ] `40_BACKLOG.md` has NO milestone deliverable duplicates
- [ ] `working_on` in PROGRESS contains ONLY open in-flight items for active milestone (cleared to `[]` when milestone is completed)
- [ ] No system outside `systems_in_scope` was modified

**System Scopes:**
- [ ] Every entry in `systems_in_scope` has a file in `brain/systems/` (flat or in a 1-level category subfolder)
- [ ] `brain/systems/README.md` has NO status column

**Cross-References:**
- [ ] All internal brain file links use `[[wikilink]]` syntax (not `[text](file)`) and decision links use `[[30_DECISIONS|DEC-XXX]]` (no bare `[[DEC-XXX]]` phantom nodes)

### Post-Gate
6. Milestone completion vs pause:
   - If milestone (or active plan) was completed: clear `working_on: []` and `active_plan: null`; if milestone is done, update `current_milestone` pointer to next milestone (see When advancing milestones below).
   - If pausing mid-milestone: retain `active_plan` and only open, in-flight tasks in `working_on` so the next session can resume.
7. Set `last_agent` and `last_ide` (use `cursor`, `antigravity`, `claude-code`, `claude-desktop`, or other host name as appropriate).
8. Write self-contained `session_summary`.
9. Brief human summary in chat; durable record is ROADMAP + PROGRESS + Backlog + Decisions. Recommend a new session for the next milestone; never compact as a substitute for SHUTDOWN.

When advancing milestones: set the finished milestone to `done` in ROADMAP, set the next to `active` (if its completion criteria are empty or `_TBD_`, ask the human for them first; until they answer, keep the finished one `active`, leave `current_milestone` on it, and record the question in `blocked`), and point `PROGRESS.current_milestone` at the new ID.

If PROJECT intent must change, ask the human first. If a new **program-level** roadmap phase needs invented scope, ask the human first (do not fill `_TBD_` stubs).

---

## Location-Agnostic Pathing

- genOS may be installed at the repository root or inside a subdirectory (e.g., `genOS/`).
- **Kernel & Brain paths** (`brain/`, `guides/`, `profiles/`, `templates/`, `integrations/`): always relative to the directory containing the full `AGENTS.md` kernel (`<genos>/`).
- **IDE Discovery paths** (`.agents/skills/`, `.cursor/rules/`, root `CLAUDE.md`, and root `AGENTS.md` pointer): always live at the **repository root** (parent of `genOS/` in sidecar layout) so IDEs discover them automatically.
- **Project paths** (`active_plan`, `docs/plans/`, source code): relative to the **repository root** (in a sidecar, never under `<genos>/`).
- Do not store project truth in IDE-local memory or chat.

---

## Optional Integrations

genOS supports optional integrations (such as AI workforce management) stored in the `integrations/` directory.
- The genOS kernel remains fully independent of these integrations.
- Do not auto-install or assume any specific integration is active unless requested or defined in the Brain.

---

## Runtime / Tooling MCP

- MCP + source = implementation truth.
- Brain = semantic truth.
- Update brain only when non-inferable knowledge changed.
- Do not dump MCP output into the brain.

---

## Systems template

Do not use an inline template. When creating a new system, duplicate `brain/systems/SYSTEM.md` and fill in its sections.

---

## Decision template

```markdown
### DEC-XXX: Title
- **Status:** proposed
- **Date:** YYYY-MM-DD
- **Reason:**
- **Impact:**
- **Supersedes:** none
```

Statuses: `proposed` | `accepted` | `superseded` | `rejected`

---

## Roadmap milestone template

```markdown
## Mx.y — Title

- **Status:** planned
- **Objective:**
- **Deliverables:**
- **Completion criteria:**
- **Dependencies:**
- **Systems:**
```

Statuses: `planned` | `active` | `done` | `cancelled` — keep the Index in sync.

---

## Prohibitions

- Do not invent PROJECT intent or domain logic under Empty Brain Protocol
- Do not invent roadmap program milestones without human approval
- Do not duplicate state across brain files
- Do not store milestone criteria or milestone status in PROGRESS or BACKLOG
- Do not skip SHUTDOWN
- Do not load all system files by default
- Do not create extra documentation files unless the human requests them
- Do not treat chat history as durable memory
- Do not fill `_TBD_` / `null` with guesses
