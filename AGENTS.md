# genOS Kernel

> **Framework Version:** 3.3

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

When the user's message begins with a command keyword below (case-insensitive, optionally followed by context), execute the corresponding protocol. The user does not need to paste a prompt file. Users may also `@`-mention the corresponding prompt file in `guides/prompts/` as an alternative trigger — both paths produce the same result.

**Syntax:** `<command>` or `<command> <user intent>`

When user intent follows the command keyword, it takes priority over default behavior. The agent still executes the full protocol (BOOT, validation, brain reads) but scopes its plan to the user's stated goal. The agent must validate that the intent aligns with the active milestone and roadmap criteria.

| Command | Protocol |
|---------|----------|
| `kickoff` | Run BOOT sequence → check **Kickoff Smart Routing** first (if executing an already-approved plan via `kickoff execute the approved plan: <path>`, follow the **Execute** route directly without re-planning). Otherwise: summarize project state → identify active milestone → **Hard Persona Gate (Pre-Planning):** read `60_AGENTS.md`, physically open and read the full definition files (at repo root `.cursor/rules/<agent>.mdc` or `.agents/skills/<agent>/SKILL.md`) of active agents **relevant** to the active milestone, `systems_in_scope`, or user intent (always include `ponytail` and `verification-before-completion` for implementation work) **before** thinking or formulating the plan, cite 2-3 governing rules — do not guess agent rules from memory, check for domain gaps against active milestone, `systems_in_scope`, or user intent (if uncovered—e.g. security, stats, accessibility—query `install_agent.py --list` and ask approval before planning) → **Code Topology Hook (Optional):** if Graphify is available, verify graph freshness and query blast radius/callers → **Ponytail Restraint Filter:** evaluate the Ladder of Restraint (YAGNI, reuse, stdlib, 1-liner) to prune unnecessary code/features before proposing the plan → propose test-driven implementation plan → output Model & Session recommendation with copy-pasteable execution command blocks → wait for human approval |
| `shutdown` | Run full SHUTDOWN sequence with mandatory Sanity Gate (`python <genos>/guides/scripts/doctor.py <genos>/brain`) |
| `doctor` | Run `python <genos>/guides/scripts/doctor.py <genos>/brain --fix` (mechanical repairs only) → apply the remaining Diagnostic Checklist repairs → re-run `doctor.py` until exit 0 → output Brain Health Report table |
| `status` | Read `20_PROGRESS.yaml` + active milestone from `50_ROADMAP.md` → present concise summary. No code changes. |
| `batch` | Run `## Autonomous Batch Protocol` below with `TARGET_SCOPE: AUTO_RECOMMENDED` unless user specifies scope (e.g. `batch M1.2, M1.3`) |
| `update` | Run Framework Update protocol: smart fetch upstream genOS (read-only) → verify if local installation is outdated (stop cleanly if up to date) → present Upgrade & Migration Plan (core files, changelog summary, obsolete v1/v2 prompts, root discovery, strict Brain/agent shields) and wait for human approval → apply updates and run Doctor |

If the message does not match a command, proceed with normal conversation while respecting AGENTS.md rules.

### Kickoff Smart Routing

The `kickoff` command routes directly based on the command arguments and brain state:

| Condition | Route & Agent behavior |
|-----------|------------------------|
| `kickoff execute the approved plan: <path> [options]` | **Execute (No Re-Plan):** Run BOOT (including Git Reality Check), read `<path>`, checkpoint `active_plan: "<path>"` and the first open task into `PROGRESS.working_on`, then execute `<path>` immediately via `executing-plans` (or `subagent-driven-development` + specified tier routing) without re-planning or asking for plan approval again. |
| `active_plan` is set in PROGRESS (with unchecked `- [ ]` tasks) | **Resume Plan:** Inspect `active_plan`, reconcile unchecked tasks against `git log` / `git status`, report where execution left off, and ask to resume from the first unfinished task. |
| `session_summary` exists + `working_on` has items (no `active_plan`) | **Resume:** "You were mid-work on X. Here's where you left off." |
| `working_on` is empty + `current_milestone` is active | **Fresh start:** "Active milestone is Mx.y. Here's a plan." |
| User provided non-execute intent after `kickoff` | **Scoped:** Use user's directive as session goal, still validate against roadmap |
| `kickoff tooling` | Configure/refresh MCP servers from `profiles/<profile>/profile.yaml` (`recommended_mcps`) and offer approval-gated `--code-only` Graphify installation/graph build if an existing codebase lacks `graphify-out/graph.json` |
| `kickoff workforce` | Re-audit `00_PROJECT.md`, `20_PROGRESS.yaml`, `50_ROADMAP.md`, `30_DECISIONS.md`, and `brain/systems/*.md` (`integrations/agency_agents.md`) to add needed specialists or retire completed Milestone Agents |

If Graphify is unavailable or unconfigured, the agent silently skips the Code Topology Hook and falls back to standard file exploration tools.

---

## BOOT sequence

1. Read this file (`AGENTS.md`)
2. Read `brain/00_PROJECT.md`
   - VALIDATE: If Vision is `_TBD_`, activate Empty Brain Protocol and stop.
3. Read `brain/20_PROGRESS.yaml`
   - VALIDATE: File is parseable YAML. All required keys exist:
     `current_milestone`, `active_plan`, `working_on`, `systems_in_scope`, `blocked`,
     `session_summary`, `last_agent`, `last_ide`, `known_issues` (`current_scene` is optional for spatial/engine projects).
   - VALIDATE: `working_on`, `systems_in_scope`, `blocked`, and `known_issues` are arrays (`[]` when empty). If any scalar key is missing, add `null`; if an array key is missing, add `[]` and log a warning.
4. **Git Reality Check (when in a Git repo):** Run `git status --short` and `git log -n 5 --oneline`. If uncommitted edits or commits newer than `last_updated` exist, report them and reconcile with `working_on` / `active_plan` before proposing next steps.
5. Read `brain/30_DECISIONS.md` — while the log is small, read **all** non-rejected entries (use Index; skip only clearly irrelevant rejected/superseded noise)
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
14. Plan (or execute via Smart Routing) against **ROADMAP completion criteria** for `current_milestone` (not chat)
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
   - If milestone (or active plan) was completed: clear `working_on: []` and `active_plan: null`; if milestone is done, update `current_milestone` pointer to next milestone.
   - If pausing mid-milestone: retain `active_plan` and only open, in-flight tasks in `working_on` so the next session can resume.
7. Set `last_agent` and `last_ide` (use `cursor`, `antigravity`, `claude-code`, `claude-desktop`, or other host name as appropriate).
8. Write self-contained `session_summary`.
9. Brief human summary in chat; durable record is ROADMAP + PROGRESS + Backlog + Decisions.

When advancing milestones: set the finished milestone to `done` in ROADMAP, set the next to `active`, and point `PROGRESS.current_milestone` at the new ID.

If PROJECT intent must change, ask the human first. If a new **program-level** roadmap phase needs invented scope, ask the human first (do not fill `_TBD_` stubs).

---

## Doctor Protocol

Run when the user issues the `doctor` command. First execute `python <genos>/guides/scripts/doctor.py <genos>/brain --fix` (use `--template` without `--fix` when checking `templates/brain`).

`--fix` applies only mechanical, lossless repairs (missing PROGRESS keys, `null` lists, bare `[[DEC-XXX]]` links). Milestone pointer, Index desync, and roster issues stay agent/human repairs. A `NOTICE: Empty Brain` line is not a failure; follow the Empty Brain Protocol. A `NOTICE: roster check skipped` line means `.agents/` and `.cursor/` are absent at the repository root (e.g. gitignored, as in a CI checkout).

### Diagnostic Checklist

1. **YAML Validity (`brain/20_PROGRESS.yaml`):** Verify valid YAML. Confirm all required keys exist (`current_milestone`, `active_plan`, `working_on`, `systems_in_scope`, `blocked`, `session_summary`, `last_agent`, `last_ide`, `known_issues`). Confirm `working_on`, `systems_in_scope`, `blocked`, and `known_issues` are arrays (`[]` when empty — never `null`).
2. **Milestone Pointer Integrity:** Check `current_milestone` points to an actual milestone ID in `50_ROADMAP.md`. Confirm that milestone's status is `active`. Confirm active/planned milestones have `- **Completion criteria:**`.
3. **Index Synchronization:** Verify every milestone in `50_ROADMAP.md` has an Index row with matching status. Verify every decision in `30_DECISIONS.md` has an Index row with matching status.
4. **State Isolation:** Confirm `40_BACKLOG.md` has no "Doing" column, no in-progress markers, and no milestone deliverable duplicates. Confirm `00_PROJECT.md` is not empty (unless uninitialized).
5. **System Scopes:** Confirm every entry in `systems_in_scope` has a matching file in `brain/systems/` (flat or in a 1-level category subfolder). Confirm `brain/systems/README.md` has no status column.
6. **Obsidian Compatibility:** Verify all internal brain file cross-references use `[[wikilink]]` syntax and decision references use `[[30_DECISIONS|DEC-XXX]]` (no bare `[[DEC-XXX]]`).
7. **Workforce Roster Integrity:** Confirm every active agent in `60_AGENTS.md` (`Core Agents`, `Milestone Agents`, `Optional Specialists`) has `.agents/skills/<name>/SKILL.md` or `.cursor/rules/<name>.mdc` at repo root.

### Auto-Repair Actions

| Check failure | Repair |
|---------------|--------|
| Missing YAML keys | Add scalar keys as `null`; list keys as `[]` |
| Missing `60_AGENTS.md` (v2 migration) | Copy `templates/brain/60_AGENTS.md` into `brain/` |
| Invalid milestone pointer | Ask human (cannot guess) |
| Index/section desync | Rebuild Index from section headers |
| State bleed (Doing in Backlog) | Remove the invalid column/markers |
| Missing system file for scope entry | Remove from `systems_in_scope` |
| Standard markdown links or bare `[[DEC-XXX]]` | Convert to `[[wikilink]]` / `[[30_DECISIONS|DEC-XXX]]` |
| Missing agent definition on disk | Ask human to install (`install_agent.py`) or remove from `60_AGENTS.md` |
| Stale `working_on` / `active_plan` from completed milestone | Clear to `[]` / `null` |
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

---

## Autonomous Batch Protocol

Run when the user issues `batch` (`TARGET_SCOPE: AUTO_RECOMMENDED` unless explicit IDs or `ACTIVE_MILESTONE` are given, e.g., `batch M1.2, M1.3`).

### Phase 0: Pre-flight Workforce Gate
1. Read `brain/60_AGENTS.md`.
2. Confirm both a **Builder** role/discipline (e.g., `unity-architect`, `backend-architect`, `test-driven-development`) and a **QA/Auditor** role (e.g., `testing-reality-checker`, `engineering-code-reviewer`, `requesting-code-review`) are registered and present on disk.
3. **HALT if missing:** Do NOT modify code. Inspect the active profile in `profiles/` and output the missing role plus the exact `python <genos>/guides/scripts/install_agent.py <category>/<agent>.md` command for human approval.

### Phase 1: Scope & Clean-Tree Check
1. Resolve `TARGET_SCOPE`:
   - **Explicit IDs (`[ID_1, ID_2, ...]`):** Verify each ID exists in `50_ROADMAP.md` or `40_BACKLOG.md` (`TASK-XXX`).
   - **`ACTIVE_MILESTONE`:** Execute deliverables of `PROGRESS.current_milestone` from `50_ROADMAP.md`.
   - **`AUTO_RECOMMENDED`:** Cluster **2 to 4 cohesive tasks** from the active milestone deliverables and `40_BACKLOG.md` **## Todo only** (never pull from `Icebox`).
2. Verify `git status --short` is clean before starting; present the batch order and checkpoint the first task into `PROGRESS.working_on`.

### Phase 2: Dual-Persona Loop (Per Task)
1. **Builder:** Physically read the Builder skill/rule file and in-scope `brain/systems/<Name>.md`, implement with TDD, and run build/tests.
2. **QA Auditor:** Physically read the QA/Auditor skill/rule file, verify acceptance criteria, boundary checks, invariants, and test output.
3. **Self-Healing Budget (Max 2 Retries):** Fix up to 2 failures; if still failing, write `blocked` in `20_PROGRESS.yaml`, commit/stash safely or report dirty state, and **halt immediately**.
4. **Atomic Commit:** Commit each verified task (`git commit`) before starting the next task.

### Phase 3: Atomic Brain Persistence & Auto-Advance
1. After each verified task: update `brain/systems/*.md` (only if design/status changed), update `40_BACKLOG.md` (`Todo` → `Done` for backlog items) or `50_ROADMAP.md`, update `20_PROGRESS.yaml`, and run `python <genos>/guides/scripts/doctor.py <genos>/brain`.
2. Advance immediately to the next task without pausing for confirmation unless a **Halting Valve** triggers: (a) failure after 2 retries, (b) scope/architecture change needing a new `DEC-XXX`, or (c) missing external dependency/credentials.
3. When all tasks in the batch finish, output the **Batch Completion Summary** table and yield to the human.

---

## Framework Update Protocol

Run when the user issues the `update` command, pastes `guides/prompts/update.md`, or uses `@update.md`. Safely verifies drift, plans the upgrade, waits for human approval, and upgrades legacy `v1`/`v2` or outdated `v3` installs with zero data loss in the Project Brain.

### Upgrade Phases
1. **Fetch Upstream (Read-Only):**
   - Check if git remote `upstream` or `origin` tracks `verdenef/genOS`. If yes, `git fetch <remote> main` — **never `git merge` upstream `main`** (merging would pull genOS's own self-hosted `brain/` and `docs/`).
   - Otherwise, download `https://github.com/verdenef/genOS/archive/refs/heads/main.zip` into a temporary `_genOS_Update/` directory and unpack it (or inspect a human-specified local `genOS` source). Do **not** modify target files yet.
2. **Verify Drift & Detect Generation:**
   - Read `<upstream>/AGENTS.md` `> **Framework Version:**` as `<target-version>`.
   - Compare local core files (`AGENTS.md`, `CHANGELOG.md`, `CLAUDE.md` and sidecar root `AGENTS.md` pointer if nested, `guides/guide.md`, `guides/scripts/`, canonical prompts in `guides/prompts/`, `templates/`, `integrations/`, `profiles/README.md` + `profiles/templates/` + **only standard `profiles/<name>/` directories that still exist locally** so profiles pruned in Day 0 setup are never re-added, and core `.agents/skills/` + `.cursor/rules/`) against upstream, excluding `brain/`.
   - Detect legacy markers (`v1`/`v2`): missing `> **Framework Version:**` or `## Commands` in `AGENTS.md`, obsolete prompt files (`setup-04-framework-upgrade.md`, `setup-tooling.md`, `setup-workforce.md`, `setup-obsidian-migration.md`, `workflow-01-kickoff.md`, `workflow-02-shutdown.md`, `workflow-03-resume-session.md`, `workflow-doctor.md`, `workflow-autonomous-batch.md`), missing repo-root `CLAUDE.md`/`.agents/`/`.cursor/` (or root `AGENTS.md` pointer when nested), or legacy `brain/` formatting (`Status` column in `systems/README.md`, missing keys in `20_PROGRESS.yaml`, missing `60_AGENTS.md`).
   - Check whether the repository contains an existing coding codebase (skip only blank greenfield or pure non-coding/prose repos; hybrid code + manuscript repos qualify) that lacks `graphify` CLI or `graphify-out/graph.json`.
   - **Short-circuit if current:** If all checked core files and repo-root discovery files match upstream and no obsolete prompts remain, delete `_genOS_Update/`. If an existing coding codebase lacks `graphify-out/graph.json`, report `✅ genOS is already up to date (v<target-version>). No changes made. (Tip: existing codebase detected without Graphify — run kickoff tooling to configure local --code-only code topology.)`; otherwise report `✅ genOS is already up to date (v<target-version>). No changes made.`, and **stop**.
3. **Propose Upgrade Plan & Wait for Approval:**
   - Output a concise Upgrade & Migration Plan showing: detected state → target (`e.g., Legacy v1 → v<target-version>`), relevant `CHANGELOG.md` entries between local and `<target-version>`, files to add/update (including repo-root `CLAUDE.md`, sidecar root `AGENTS.md` pointer, core `.agents/skills/`, and core `.cursor/rules/` when `genOS/` is nested), obsolete v1/v2 prompts to remove, the **Strict Shield List** below, and any non-destructive Doctor schema repairs needed after sync. If `AGENTS.md` has local edits not in upstream, show the diff before overwriting.
   - When an upgrade is required and an existing coding codebase lacks Graphify, include an approval-gated **Recommended Graphify Setup** section in the plan (`uv tool install "graphifyy[mcp]"`, `.graphifyignore` excluding any manuscript/prose paths like `paper/`, `manuscript/`, `*.tex`, `*.bib`, `*.docx`, `.gitignore` `graphify-out/`, `graphify extract . --code-only`, and MCP registration via `profiles/templates/mcp-graphify.json`).
   - **STOP and wait for explicit human approval** before writing any files.
4. **Strict Shielding & Apply Approved Upgrade:**
   - **NEVER** overwrite, modify, or delete `brain/` during file sync (`00_PROJECT.md`, `20_PROGRESS.yaml`, `30_DECISIONS.md`, `40_BACKLOG.md`, `50_ROADMAP.md`, `60_AGENTS.md`, `brain/systems/*.md`).
   - **NEVER** delete `sidecar .gitignore` (`genOS/.gitignore`), `.obsidian/`, custom profiles in `profiles/`, project-installed Agency Agents in `.agents/skills/` or `.cursor/rules/` (identifiable by `<!-- genos:agency-agent` provenance), or user source code.
   - Apply core updates via path-scoped `git checkout <remote>/main -- <core paths>` (if tracking git) or selective copy from `_genOS_Update/`: update `AGENTS.md`, `CHANGELOG.md`, `guides/`, `templates/`, `integrations/`, existing standard `profiles/`, repo-root `CLAUDE.md` (+ root `AGENTS.md` pointer if nested), and ONLY core genOS skills/rules (`genos*`, `ponytail`, `graphify`, Superpowers). Remove approved obsolete v1/v2 prompts and delete `_genOS_Update/`. If the human explicitly approved the recommended Graphify setup, run it alongside core updates (preserving local `--code-only` constraints and never writing graph artifacts to `brain/`).
5. **Post-Upgrade Doctor & Proof:**
   - Read the **newly updated `AGENTS.md`**, run `python <genos>/guides/scripts/doctor.py <genos>/brain --fix`, apply non-destructive Doctor repairs for any legacy v1/v2 `brain/` schema gaps (including copying `templates/brain/60_AGENTS.md` if missing), confirm project-installed Agency Agents and Brain history are intact, and output the Upgrade Summary table (including Graphify readiness status: `Configured`, `Skipped`, or `Tip`). If the genOS pre-commit hook is not installed (no `# genos-pre-commit` in the repository's pre-commit hook), offer — approval-gated — `python <genos>/guides/scripts/hook.py install` and copying `templates/ci/genos-brain.yml` to `.github/workflows/`.

---

## Model & Session Guidance

genOS recovers from the Project Brain alone. New sessions are always preferred over compacting — a fresh BOOT with a clean context window produces better results than a compacted history.

### Model Tier Hierarchy
- **Flagship / Deep Reasoning Tier:** For planning, architecture, kickoff, and autonomous batch. Maximum reasoning capability.
- **Balanced / Standard Tier:** For daily feature implementation, iterative coding, and debugging.
- **Fast / Lightweight Tier:** For SHUTDOWN, Doctor sanity checks, and status reporting. Minimal token overhead.

### Platform Mapping

| Workflow | Tier | Claude Desktop / Code | Antigravity / Gemini | Cursor / OpenAI | Session Strategy |
|:---|:---:|---|---|---|---|
| `kickoff` (planning) | **Flagship** | Flagship Opus / Sonnet (Thinking: High) | Flagship Pro (Thinking: High) | Flagship reasoning tier (High) | **New session** always |
| `batch` / Complex build | **Flagship** | Flagship Opus (Thinking: High) | Flagship Pro (Thinking: High) | Flagship reasoning tier (High) | **New session** always |
| Implementation / tweaks | **Balanced** | Balanced Sonnet (Thinking: Low/Mid) | Balanced Flash (Thinking: Low) | Balanced coding tier | Continue if context clean |
| `shutdown` | **Fast** | Fast Haiku tier | Fast Flash tier | Fast lightweight tier | Continue current session |
| `doctor` | **Fast** | Fast Haiku tier | Fast Flash tier | Fast lightweight tier | **New session** if prior was long |
| `status` | **Fast** | Lowest available model | Lowest available model | Lowest available model | Either — minimal tokens |

### Rules
- Detect host platform on BOOT.
- Format model recommendation as: "💡 Recommended Model & Session: [Platform Model] (Thinking/Effort: [Level]) in a [new/continued] session."
- **Mandatory Execution Method Recommendation:** The planner MUST evaluate the plan's tasks and explicitly designate **exactly ONE** execution command as `(Recommended)` with a 1-sentence rationale:
  - **Sequential / Standard Execution:** Recommend when tasks are tightly coupled, sequential, or trivial (1–2 steps).
  - **Subagent-Driven Development (SDD):** Recommend when tasks are mostly independent, modular, and the codebase has standard visible rules.
  - **SDD with Tier Routing:** Recommend when tasks are independent AND the codebase has domain constraints, invisible rules, multi-system judgment, or interactive runtime checks (e.g., Unity/game engine, play checks).
- At the end of planning/kickoff, present the **`💡 Recommended Execution Command`** block first and prominent:
  ```
  kickoff execute the approved plan: <path-to-plan> [using subagent-driven-development [; <Tier Routing>]]
  ```
- Below the recommended block, provide any alternative execution options under a clearly labeled `Alternative execution options:` section so the user never has to ask which command to run:
  - Standard execution:
    ```
    kickoff execute the approved plan: <path-to-plan>
    ```
  - Subagent-driven execution:
    ```
    kickoff execute the approved plan: <path-to-plan> using subagent-driven-development
    ```
  - Subagent-driven execution with explicit tier routing (use when the codebase has domain constraints or cross-system risks that a weaker model would miss; uses timeless tier names per DEC-002, resolved to local platform models by the executing agent):
    ```
    kickoff execute the approved plan: <path-to-plan> using subagent-driven-development; Flagship for design/judgment tasks and all reviewers, Balanced for known-cause fixes, Fast only for mechanical steps (file copies, record updates)
    ```
    Tier routing guidelines for SDD dispatches:
    - **Design/judgment tasks** (multi-system, requires reading captures, inferred from behavior): Flagship tier (e.g. Opus, Gemini Pro, o3)
    - **Known-cause fixes** (plan names the file, function, and pure test): Balanced tier (e.g. Sonnet, Gemini Flash, GPT-4o)
    - **All reviewers**: same tier as the builder they review (never weaker)
    - **Mechanical steps** (file copies, string sweeps, brain record updates): Fast tier (e.g. Haiku, Gemini Flash, GPT-4o-mini) only if it touches no game/domain logic
    - **Never** use Fast tier for tasks that edit files with invisible codebase rules (e.g., naming conventions, setup order constraints, single-hint invariants)
    - **Only the coordinator drives Unity/Editor/runtime.** Subagents write code and tests; the coordinator compiles, runs tests, and captures.
- After SHUTDOWN, always start a **new session** for the next milestone.
- If context feels degraded (repetition, forgetting instructions), start a new session.
- Never compact as a substitute for SHUTDOWN → new session.

---

## Bootstrapping

genOS commands require the agent to know this kernel exists. How this happens depends on the tool.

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

If no Project/pin support: type `Read AGENTS.md and kickoff` (or `Read genOS/AGENTS.md and kickoff` for sidecar installs).

### Tier 3: No File Access

Plain web chats without filesystem access cannot read or write brain files. genOS requires filesystem access.

---

## Location-Agnostic Pathing

- genOS may be installed at the repository root or inside a subdirectory (e.g., `genOS/`).
- **Kernel & Brain paths** (`brain/`, `guides/`, `profiles/`, `templates/`, `integrations/`): always relative to the directory containing the full `AGENTS.md` kernel (`<genos>/`).
- **IDE Discovery paths** (`.agents/skills/`, `.cursor/rules/`, root `CLAUDE.md`, and root `AGENTS.md` pointer): always live at the **repository root** (parent of `genOS/` in sidecar layout) so IDEs discover them automatically.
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
