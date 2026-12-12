# Kickoff — Reference & Alternative Trigger

> **Primary trigger:** Type `kickoff` in any AI chat where genOS is loaded.
> **Alternative trigger:** `@workflow-kickoff.md` for explicit confirmation.
> **Full protocol definition:** `AGENTS.md` → Commands → `kickoff`

This file provides detailed reference for the kickoff workflow and serves as an alternative trigger mechanism.

---

Begin the next development cycle using genOS.

Follow `AGENTS.md` strictly.

1. **BOOT & Git Reality Check:** Recover state from `brain/`. Run `git status --short` and `git log -n 5 --oneline` (when in a Git repo) to reconcile uncommitted edits or recent commits with `working_on` / `active_plan`.
2. **Check Execute Route First:** If the user invoked `kickoff execute the approved plan: <path> [options]`, checkpoint `active_plan: "<path>"` and the first open task into `PROGRESS.working_on`, then execute `<path>` immediately via `executing-plans` (or `subagent-driven-development` + specified tier routing) without re-planning or asking for plan approval again.

Otherwise, before writing any code:

1. Summarize your understanding of the current project state (or active unfinished plan if `active_plan` is set).
2. Identify the active milestone and explain how this session advances its completion criteria.
3. **Hard Persona Gate (Mandatory Tool Call):**
   - Check `brain/60_AGENTS.md` for active roles relevant to the active milestone, `systems_in_scope`, or user intent (always include `ponytail` and `verification-before-completion` for implementation work).
   - Read each relevant agent's full definition file at repository root (`.agents/skills/<agent>/SKILL.md` or `.cursor/rules/<agent>.mdc`).
   - Cite the file paths inspected and list 2–3 governing rules or anti-patterns that will constrain the plan.
   - **Workforce Gap Check:** If an uncovered discipline emerges, run `python <genos>/guides/scripts/install_agent.py --list <keyword>` and ask human approval before planning.
3b. **Code Topology Check (Optional):** If Graphify is available, inspect call chains and blast radius for in-scope components before proposing task breakdowns (otherwise proceed silently with standard file tools).
4. Present a concise, Ponytail-filtered implementation plan adhering to the cited agent rules.
5. Identify any architectural risks or dependencies.
6. State your **Model & Session recommendation** per `AGENTS.md` (`"💡 Recommended Model & Session: [Platform Model] (Thinking/Effort: [Level]) in a [new/continued] session."`).
7. **Designate and output the Recommended Execution Command:**
   Evaluate task independence and codebase constraints, explicitly designate **exactly ONE** command as **`💡 Recommended Execution Command`** with a 1-sentence rationale, and present that copy-pasteable block first and prominent:
   - If sequential / tightly coupled:
     ```
     kickoff execute the approved plan: <path-to-plan>
     ```
   - If independent modular tasks (standard visible rules):
     ```
     kickoff execute the approved plan: <path-to-plan> using subagent-driven-development
     ```
   - If independent tasks with domain constraints / invisible rules / runtime checks:
     ```
     kickoff execute the approved plan: <path-to-plan> using subagent-driven-development; Flagship for design/judgment tasks and all reviewers, Balanced for known-cause fixes, Fast only for mechanical steps (file copies, record updates)
     ```
   Provide alternative options below under `Alternative execution options:`.
8. Wait for human approval before modifying the implementation.

## Variants

- `kickoff` — standard milestone kickoff (or resume if `active_plan` / `working_on` is set)
- `kickoff <intent>` — scoped session with user-directed goal
- `kickoff execute the approved plan: <path> [options]` — immediate execution of an approved plan
- `kickoff tooling` — reconfigure MCP servers (reads profile's `recommended_mcps`)
- `kickoff workforce` — reconfigure AI workforce (follows `integrations/agency_agents.md`)
