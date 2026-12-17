# Kickoff — Protocol

> **Primary trigger:** Type `kickoff` in any AI chat where genOS is loaded.
> **Alternative trigger:** `@workflow-kickoff.md` for explicit confirmation.
> **Home:** This file is the only home of the kickoff protocol and Model & Session Guidance (DEC-015). `AGENTS.md` → Commands points here.

---

Begin the next development cycle using genOS.

Follow `AGENTS.md` (BOOT, ownership), `guides/prompts/workflow-shutdown.md` (SHUTDOWN), and this file strictly.

## Routing

### Kickoff Smart Routing

The `kickoff` command routes directly based on the command arguments and brain state:

| Condition | Route & Agent behavior |
|-----------|------------------------|
| `kickoff execute the approved plan: <path> [options]` | **Execute (No Re-Plan):** Run BOOT (including Git Reality Check), apply Branch Progress (Steps below), read `<path>`, checkpoint `active_plan: "<path>"` and the first open task into `PROGRESS.working_on`, then execute `<path>` immediately via `executing-plans` (or `subagent-driven-development` + specified tier routing) without re-planning or asking for plan approval again. |
| `active_plan` is set in PROGRESS (with unchecked `- [ ]` tasks) | **Resume Plan:** Inspect `active_plan`, reconcile unchecked tasks against `git log` / `git status`, report where execution left off, and ask to resume from the first unfinished task. |
| `session_summary` exists + `working_on` has items (no `active_plan`) | **Resume:** "You were mid-work on X. Here's where you left off." |
| `working_on` is empty + `current_milestone` is active | **Fresh start:** "Active milestone is Mx.y. Here's a plan." |
| User provided non-execute intent after `kickoff` | **Scoped:** Use user's directive as session goal, still validate against roadmap |
| `kickoff tooling` | Configure/refresh MCP servers from `profiles/<profile>/profile.yaml` (`recommended_mcps`) and offer approval-gated `--code-only` Graphify installation/graph build if an existing codebase lacks `graphify-out/graph.json` (steps: `setup-init.md` Phase 2 step 3) |
| `kickoff digest` | Read `guides/prompts/digest.md` and follow it (a codebase whose Day 0 is already done, or a re-digest) |
| `kickoff workforce` | Re-audit `00_PROJECT.md`, `20_PROGRESS.yaml`, `50_ROADMAP.md`, `30_DECISIONS.md`, and `brain/systems/*.md` (`integrations/agency_agents.md`) to add needed specialists or retire completed Milestone Agents |

If Graphify is unavailable or unconfigured, the agent silently skips the Code Topology Hook and falls back to standard file exploration tools.

## Steps

- **BOOT & Git Reality Check:** Recover state from `brain/` (the `AGENTS.md` BOOT sequence). Run `git status --short` and `git log -n 5 --oneline` (when in a Git repo) to reconcile uncommitted edits or recent commits with `working_on` / `active_plan` (uncommitted work is unfinished even if the brain on disk says done; for a batch, follow `workflow-batch.md` → Resuming an interrupted batch), and run `python <genos>/guides/scripts/doctor.py <genos>/brain --check-update` (non-blocking; if it prints `NOTICE: genOS <version> is available`, surface a 1-line tip in your kickoff summary without auto-running `update`).
- **Branch Progress (DEC-025):** On the default branch, skip this. On any other branch without its own `brain/progress/<branch>.yaml`, run `python <genos>/guides/scripts/team.py start` before the first `PROGRESS` checkpoint. Run `start --move` instead when the unfinished work in `20_PROGRESS.yaml` is this branch's own: `git diff <default branch> -- <genos>/brain/20_PROGRESS.yaml` shows it was recorded here, or the human says so. If you are unsure, or the command cannot tell which branch is the default, ask the human.
- **Team Check (DEC-025):** In a Git repo, run `git fetch --prune`, then `team.py board` and `team.py catchup` (`guides/prompts/workflow-team.md` → Board, Catching up). Report only what they list: an `OVERLAP` with this work, a `DECISION NOT LANDED` on the same question, or landed work this session has not seen. On the Execute route, stop for the human only if one of them contradicts the plan.
- **Check Execute Route First:** If the user invoked `kickoff execute the approved plan: <path> [options]`, checkpoint `active_plan: "<path>"` and the first open task into `PROGRESS.working_on`, then execute `<path>` immediately via `executing-plans` (or `subagent-driven-development` + specified tier routing) without re-planning or asking for plan approval again. Otherwise apply the matching Routing row above. Resume Plan and Resume report where work left off and ask before continuing; continue with the steps below when the route leads to a new plan (Fresh start, Scoped, or a resume the human wants re-planned).

Otherwise, before writing any code:

1. Summarize your understanding of the current project state (or active unfinished plan if `active_plan` is set).
2. Identify the active milestone and explain how this session advances its completion criteria.
3. **Hard Persona Gate (Pre-Planning, Mandatory Tool Call):**
   - Read `brain/60_AGENTS.md` for active roles relevant to the active milestone, `systems_in_scope`, or user intent (always include `ponytail` and `verification-before-completion` for implementation work).
   - Physically open and read each relevant agent's full definition file at repository root (`.cursor/rules/<agent>.mdc` or `.agents/skills/<agent>/SKILL.md`) **before** thinking or formulating the plan. Do not guess agent rules from memory.
   - Cite the file paths inspected and list 2–3 governing rules or anti-patterns that will constrain the plan.
   - **Workforce Gap Check:** Check for domain gaps against the active milestone, `systems_in_scope`, and user intent, comparing against `brain/60_AGENTS.md` including Deferred Agents. If a discipline is uncovered (e.g. security, stats, accessibility), run `python <genos>/guides/scripts/install_agent.py --list <keyword>` and ask human approval before planning.
3b. **Code Topology Hook (Optional):** If Graphify is available, verify graph freshness and query call chains, callers, and blast radius for in-scope components before proposing task breakdowns (otherwise proceed silently with standard file tools).
4. **Ponytail Restraint Filter:** Evaluate the Ladder of Restraint (YAGNI, reuse, stdlib, 1-liner) to prune unnecessary code and features, then present a concise, test-driven implementation plan adhering to the cited agent rules.
4b. **Save the plan:** Save the plan as a Markdown file with `- [ ]` task checkboxes at `docs/plans/YYYY-MM-DD-<milestone-or-goal>.md`, relative to the repository root (in a sidecar install, the project's own `docs/`, never under `genOS/`). The `writing-plans` skill's `docs/superpowers/plans/` location is also fine. Never present the plan only in chat: the execute command and `active_plan` must name this file. Saving it is not modifying the implementation.
5. Identify any architectural risks or dependencies.
6. State your **Model & Session recommendation** per Model & Session Guidance below (`"💡 Recommended Model & Session: [Platform Model] (Thinking/Effort: [Level]) in a [new/continued] session."`).
7. **Designate and output the Recommended Execution Command:** Evaluate task independence and codebase constraints, explicitly designate **exactly ONE** command, naming the saved plan file's real path (never a placeholder), as **`💡 Recommended Execution Command`** with a 1-sentence rationale, present that copy-pasteable block first and prominent, and list the alternatives under `Alternative execution options:` (command blocks and tier routing in Model & Session Guidance → Rules below).
8. Wait for human approval before modifying the implementation. If the human approves in chat instead of typing the command, proceed in this session (even if step 6 recommended a new one) as on the Execute route with the saved plan file as `<path>`: set `active_plan` to it and checkpoint `working_on`.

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
