# Autonomous Batch — Reference & Alternative Trigger

> **Primary trigger:** Type `batch` in any AI chat where genOS is loaded.
> **Alternative trigger:** `@workflow-batch.md` for explicit confirmation.
> **Home:** This file is the only home of the Autonomous Batch Protocol (DEC-015). `AGENTS.md` → Commands points here.

Run when the user issues `batch` (`TARGET_SCOPE: AUTO_RECOMMENDED` unless explicit IDs or `ACTIVE_MILESTONE` are given, e.g., `batch M1.2, M1.3`).

---

# Target Configuration
# Set your desired execution scope below:
# - AUTO_RECOMMENDED : Agent analyzes active milestone deliverables and 40_BACKLOG.md Todo (never Icebox) and selects 2-4 cohesive tasks.
# - ACTIVE_MILESTONE  : Executes the current active milestone from 50_ROADMAP.md.
# - [ID_1, ID_2, ...] : Explicit list of IDs (e.g. [M2.2, M2.3] or [TASK-001, TASK-004]).
TARGET_SCOPE: AUTO_RECOMMENDED

---

Execute the genOS Autonomous Batch Development Workflow.

Follow `AGENTS.md` (BOOT, ownership), `guides/prompts/workflow-shutdown.md` (SHUTDOWN), and this file strictly.

You are operating as a continuous autonomous execution engine. Your objective is to drive uninterrupted progress through the designated batch of tasks while maintaining elite code quality, adversarial QA verification, and atomic memory persistence.

---

## Phase 0: Pre-flight Workforce Gate (Mandatory Safety Check)

Before modifying any project files, you must audit the active AI workforce:

1. Read `brain/60_AGENTS.md`.
2. Verify that an active **Builder** role or discipline (e.g., `unity-architect`, `frontend-developer`, `backend-architect`, `test-driven-development`) is registered **and** its definition file is present on disk (`.agents/skills/<name>/SKILL.md` or `.cursor/rules/<name>.mdc` at repository root).
3. Verify that an active **QA/Auditor** role (e.g., `testing-reality-checker`, `engineering-code-reviewer`, `requesting-code-review`, `game-tester`, `test-automator`, `qa-engineer`, or any testing/auditing specialist) is registered **and** present on disk.
4. **HARD SAFETY HALT IF EITHER ROLE IS MISSING:**
   - If no Builder or no QA/Auditor role is registered and present on disk, **STOP IMMEDIATELY**.
   - Do NOT write or modify any code.
   - Inspect the active profile in `profiles/` (or query `python <genos>/guides/scripts/install_agent.py --list <keyword>`, e.g. `testing`).
   - Output the missing role and the exact install command for human approval, e.g.:
     ```markdown
     ⚠️ Pre-flight Safety Gate Triggered: Missing <Builder | QA Auditor>
     Autonomous batch execution requires both a Builder and a dedicated QA/Auditor specialist to ensure code quality and prevent unreviewed regressions.

     Recommended Agent: <category>/<agent>.md (e.g. testing/testing-reality-checker.md)
     Approve installation? I can install it immediately via:
       python <genos>/guides/scripts/install_agent.py <category>/<agent>.md
     and register it in brain/60_AGENTS.md, then resume batch.
     ```
   - Halt execution and wait for human approval.

---

## Phase 1: Target Scope & Batch Triage

Once the Workforce Gate passes:

1. **Resolve `TARGET_SCOPE`:**
   - **Explicit List (`[ID_1, ID_2, ...]`):** Verify that each ID exists in `50_ROADMAP.md` or `40_BACKLOG.md` (`TASK-XXX`).
   - **`ACTIVE_MILESTONE`:** Read `20_PROGRESS.yaml` -> `current_milestone` and execute its deliverables against its criteria from `50_ROADMAP.md`.
   - **`AUTO_RECOMMENDED` (Smart Backlog Clustering):**
     - Read `40_BACKLOG.md` (`## Todo` ONLY — never pull from `## Icebox`) and `50_ROADMAP.md`.
     - Detect the active milestone and systems currently in focus.
     - Cluster **2 to 4 cohesive, related tasks** from the active milestone deliverables and `## Todo` to maximize focus and protect context limits.
2. Verify the local git working tree is clean (`git status --short`) before starting. If it is not, work from an earlier batch may be unfinished: follow **Resuming an interrupted batch** in Phase 3, never start over it.
3. **Scope must be checkable.** Every system in the batch's `systems_in_scope` needs `Runtime References` that cover the files the batch may touch, including ones it will create. If any are missing, **HALT** before writing code: propose the exact reference lines (or `kickoff digest` for an undigested codebase) and wait for human approval. Missing references never count as permission.
4. Present the selected batch, execution order, and **Batch Scope Contract** (approved task IDs, permitted `systems_in_scope`, prohibited out-of-scope side effects, required verification commands, and conditions requiring human re-approval), then apply Branch Progress (`workflow-kickoff.md` → Steps), write the contract's `systems_in_scope` into `20_PROGRESS.yaml` (doctor reads it there) and checkpoint the first task into `working_on` before starting.

---

## Phase 2: The Dual-Persona Execution Loop (Per Task)

Iterate through the batch one task at a time. For each item:

### Step A: Builder Persona Execution
1. Adopt the designated **Builder Persona** from `brain/60_AGENTS.md` (e.g., Unity Architect, Backend Developer). You MUST inspect and read the agent's full definition file (e.g., `.agents/skills/<agent>/SKILL.md` or `.cursor/rules/<agent>.mdc`) to apply its architectural standards, mandatory design rules, and anti-pattern watchlists.
2. Load the relevant `brain/systems/<System>.md` documents listed in `systems_in_scope` to respect system invariants.
3. Implement the required code, assets, and configurations with TDD (failing test first).
4. Run build and test commands to verify clean syntax with zero warnings or compile errors.

### Step B: Deterministic Verification & QA Auditor Review
1. **Deterministic Verification (separate from AI judgment):**
   - Run applicable unit tests, build/type/lint checks, and `python <genos>/guides/scripts/doctor.py <genos>/brain --scope`. The scope check is mandatory in a batch; it is never skipped or recorded as not run. Record exact commands and exit codes.
2. **QA Auditor Review (`independent-subagent` vs `self-review`):**
   - **Preferred (`QA Mode: independent-subagent`):** Where the host runtime supports subagents (e.g., Claude Code subagent (Agent/Task tool), Antigravity `invoke_subagent`, Cursor subagents), dispatch a **fresh reviewer subagent** with zero Builder chat history; where read-only mode is unavailable, instruct it to make no edits. Supply it directly with:
     1. The registered QA Auditor definition file path from `brain/60_AGENTS.md` (e.g., `.agents/skills/<qa-agent>/SKILL.md` or `.cursor/rules/<qa-agent>.mdc`)
     2. Exact roadmap/backlog acceptance criteria, relevant `DEC-XXX` decisions, and `systems_in_scope` invariants
     3. The actual changes: `git diff HEAD` plus contents of new files from `git ls-files --others --exclude-standard`
     4. Exact deterministic test/build command outputs
   - **Fallback (`QA Mode: self-review`):** Only when the host runtime lacks subagent support, adopt the QA Auditor persona in the current session, audit the actual `git diff` against acceptance criteria, record `QA Mode: self-review`, and state that independent context isolation was unavailable. Always report the mode honestly: never label a same-session persona switch as independent QA.
3. **Adversarial Audit Findings & Disposition:**
   - Require every finding to cite `file:line`, violated criteria/invariants, or missing test evidence, and record how each finding was resolved or dispositioned.
4. **Self-Healing Budget (Max 2 Retries):**
   - If any deterministic check or QA audit finding fails:
     - Attempt 1: Diagnose and patch the defect, then re-run deterministic checks and QA review.
     - Attempt 2: Re-test and apply a targeted fix if a secondary error occurs.
     - If still failing after 2 retries: Mark the task as `blocked` in `20_PROGRESS.yaml: blocked`, leave the attempt uncommitted and say so (never commit it as finished work, and never stash it: a stash also removes the `blocked` record), halt the batch run immediately, and report the issue to the human with QA Mode and verification commands and exit codes.
   - Scope-check failures (including `not mapped by any system's Runtime References`) and Batch Scope Contract re-approval conditions are not self-healable: halt and ask the human. Never widen `systems_in_scope`, system `Runtime References`, or `## Excluded Paths` to make `--scope` pass. If the human approves an exception, make the narrowest change that covers it (one path, or one system for this task only) and record the path, the reason, and that the human approved it in `session_summary`.

---

## Phase 3: Atomic Brain Persistence & Sanity Gate

A task is **done only when one commit contains its code, its tests, and its brain updates**. Once deterministic checks have passed and the QA Auditor approves the implementation, do these in order:

1. **Update Systems:** Reflect any updated invariants, API changes, or asset paths in `brain/systems/<System>.md` (only if design/status changed).
2. **Update Roadmap or Backlog:**
   - If the task was a roadmap milestone: follow `workflow-shutdown.md` → "When advancing milestones" (completion evidence, `_TBD_`-criteria guard).
   - If the task was a backlog item: move it from `## Todo` to `## Done` in `40_BACKLOG.md`.
3. **Update Execution RAM (`brain/20_PROGRESS.yaml`):**
   - Record completed work in `session_summary`, including QA Mode and verification commands with exit codes.
   - Update `current_milestone` pointer if advanced.
   - Clear completed task from `working_on` (and set `working_on` to the next batch task if more remain).
4. **Stage Everything Together:** `git add` this task's code, tests, and brain files.
5. **Sanity Gate (Mandatory Integrity Audit):** Run `python <genos>/guides/scripts/doctor.py <genos>/brain --scope STAGED` and confirm exit code `0`. It validates the brain and checks exactly the files the commit will contain. If you change anything after this, stage it and run the gate again.
6. **One Atomic Commit:** `git commit` with the task ID in the message. If the commit fails, the task is not done: fix the cause, and repeat steps 4-6.
7. **Confirm Before Advancing:** `git log -1 --stat` shows the task's code and brain files, and `git status --short` shows nothing left from this task. Only then go to Phase 4.

### Resuming an interrupted batch

Judge progress by committed state, not by what the files on disk or an earlier chat say:

- **A commit on this branch names the task ID and records its completion** (backlog item under `## Done`, roadmap milestone `done`, or the deliverable named as completed in `session_summary`): done. Continue with the task `working_on` names. A commit that only mentions the ID (a plan, a `blocked` note) is not completion.
- **Task listed under `blocked`:** not done. Ask the human before retrying it.
- **Anything uncommitted:** that task is **not done**, even if the brain on disk already says it is. If the implementation is incomplete, finish Step A first. Re-run Step B (checks and QA) on the uncommitted work, then Phase 3 from step 1.
- **You cannot tell which task the uncommitted work belongs to:** halt and ask the human. Do not discard, stash, or commit it.

---

## Phase 4: Auto-Advance & Continuous Execution

Immediately after Atomic Brain Persistence:

1. **Check Remaining Tasks in Batch:**
   - **If more tasks remain in the batch:**
     - **DO NOT PAUSE.**
     - **DO NOT ASK "Should I continue?" or prompt for human input.**
     - Immediately advance to the next item, select the appropriate Builder persona, and loop back to Phase 2.
   - **If all tasks in the batch are finished:**
     - Run the Brain Doctor diagnostic check (`doctor` protocol in `guides/prompts/doctor.md`).
     - Print the **Batch Completion Summary**:
       ```markdown
       🎉 Autonomous Batch Completed!

       | Task ID | Title | Status | Primary Agent | QA Mode | Verification |
       | :--- | :--- | :---: | :--- | :---: | :--- |
       | [ID] | [Task Title] | DONE | [Agent Role] | [`independent-subagent` / `self-review`] | [Exact test/scope command & result] |

       - Systems documents updated where design/invariants changed.
       - Brain structural validation (`doctor.py`) passed with 0 errors.
       - Execution state persisted to Project Brain.
       ```
     - Halt execution and yield control back to the human.

---

## Phase 5: Halting Valves (Emergency Stops)

The agent must pause and notify the human **only** if:
1. A deterministic check or QA finding persists after the 2-retry self-healing budget.
2. An implementation choice fundamentally alters project scope or constraints, requiring human approval for a new `DEC-XXX` decision in `30_DECISIONS.md`.
3. Missing external dependencies or credentials that cannot be resolved in the local workspace.
4. A scope-check failure or any Batch Scope Contract re-approval condition occurs.
