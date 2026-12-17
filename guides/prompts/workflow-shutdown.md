# Shutdown — Protocol

> **Primary trigger:** Type `shutdown` in any AI chat where genOS is loaded.
> **Alternative trigger:** `@workflow-shutdown.md` for explicit confirmation.
> **Home:** This file is the only home of the SHUTDOWN protocol (DEC-018). `AGENTS.md` → Commands and `AGENTS.md` → SHUTDOWN point here.

---

End the session using genOS.

Follow `AGENTS.md` (BOOT, ownership) and this file strictly.

## SHUTDOWN sequence

Mandatory. Incomplete SHUTDOWN breaks the next agent.

### State Updates
1. Update relevant `brain/systems/<Name>.md` if design intent, invariants, dependencies, or **Status** changed (not for pure code edits)
2. Update the active progress file (`AGENTS.md` → Ownership; execution fields only, including honest `session_summary` and `current_milestone` ID)
3. Record decisions in `brain/30_DECISIONS.md` when applicable; keep Index in sync with entries
4. Update `brain/50_ROADMAP.md` when a milestone is started, completed, cancelled, or its definition changes (status + Index row); before marking one `done`, see When advancing milestones below
5. Update `brain/40_BACKLOG.md` for ad-hoc queue columns only — never milestone status

### Sanity Gate (Mandatory — Zero Tolerance)

1. **Deterministic Structural Gate:** Run `python <genos>/guides/scripts/doctor.py <genos>/brain` from the repo root (must exit `0`; canonical structural checks live in `guides/prompts/doctor.md` → Diagnostic Checklist). When system `Runtime References` are populated, add `--scope` to verify changed files stay within `systems_in_scope`; otherwise say `scope: unverified` in the summary (allowed in supervised work, never in `batch`). Repair any failure and re-run `doctor.py` until exit `0`.
2. **Session-Only Semantic Gate (Agent-Verified):**
   - [ ] If the active milestone was just completed: every completion criterion in `50_ROADMAP.md` has execution evidence, old milestone is set to `done`, next milestone is set to `active`, and `current_milestone` is updated
   - [ ] `40_BACKLOG.md` has no duplicated milestone deliverables or in-progress markers
   - [ ] `working_on` in `20_PROGRESS.yaml` contains only open in-flight items for the active milestone (cleared to `[]` when the milestone is completed)
   - [ ] No system or source path outside `systems_in_scope` was modified without updating scope or human approval

### Post-Gate
6. Milestone completion vs pause:
   - If milestone (or active plan) was completed: clear `working_on: []` and `active_plan: null`; if milestone is done, update `current_milestone` pointer to next milestone (see When advancing milestones below).
   - If pausing mid-milestone: retain `active_plan` and only open, in-flight tasks in `working_on` so the next session can resume.
7. Set `last_agent` and `last_ide` (use `cursor`, `antigravity`, `claude-code`, `claude-desktop`, or other host name as appropriate).
   - Also set `last_updated` to today's date (`YYYY-MM-DD`): BOOT step 4 compares commits against it.
8. Write self-contained `session_summary`.
9. Brief human summary in chat; durable record is ROADMAP + PROGRESS + Backlog + Decisions. Recommend a new session for the next milestone; never compact as a substitute for SHUTDOWN.
   - On a work branch, offer to push (others see only pushed work; never push without approval), and recommend `land` when its work is finished.
   - The summary states: milestone status (completed or paused mid-milestone), files changed, systems updated, technical debt or blockers, and the recommended next command.

When advancing milestones: first verify that every completion criterion of the finished milestone in `50_ROADMAP.md` has evidence (if one does not, it is not done: pause instead). Then set the finished milestone to `done` in ROADMAP, set the next to `active` (if its completion criteria are empty or `_TBD_`, ask the human for them first; until they answer, keep the finished one `active`, leave `current_milestone` on it, and record the question in `blocked`), and point `PROGRESS.current_milestone` at the new ID. On a branch with its own progress file, also point the default branch's `brain/20_PROGRESS.yaml` at the new ID if it named the finished milestone, and rewrite its `session_summary` and `last_updated` to describe the project after this branch lands. Apart from `team.py start --move`, that is the only edit a work branch makes to it.

If PROJECT intent must change, ask the human first. If a new **program-level** roadmap phase needs invented scope, ask the human first (do not fill `_TBD_` stubs).

Only update genOS brain files. Do not modify implementation source code during SHUTDOWN.
