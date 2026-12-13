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
2. Update `brain/20_PROGRESS.yaml` (execution fields only, including honest `session_summary` and `current_milestone` ID)
3. Record decisions in `brain/30_DECISIONS.md` when applicable; keep Index in sync with entries
4. Update `brain/50_ROADMAP.md` when a milestone is started, completed, cancelled, or its definition changes (status + Index row); before marking one `done`, see When advancing milestones below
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
   - Also set `last_updated` to today's date (`YYYY-MM-DD`): BOOT step 4 compares commits against it.
8. Write self-contained `session_summary`.
9. Brief human summary in chat; durable record is ROADMAP + PROGRESS + Backlog + Decisions. Recommend a new session for the next milestone; never compact as a substitute for SHUTDOWN.
   - The summary states: milestone status (completed or paused mid-milestone), files changed, systems updated, technical debt or blockers, and the recommended next command.

When advancing milestones: first verify that every completion criterion of the finished milestone in `50_ROADMAP.md` has evidence (if one does not, it is not done: pause instead). Then set the finished milestone to `done` in ROADMAP, set the next to `active` (if its completion criteria are empty or `_TBD_`, ask the human for them first; until they answer, keep the finished one `active`, leave `current_milestone` on it, and record the question in `blocked`), and point `PROGRESS.current_milestone` at the new ID.

If PROJECT intent must change, ask the human first. If a new **program-level** roadmap phase needs invented scope, ask the human first (do not fill `_TBD_` stubs).

Only update genOS brain files. Do not modify implementation source code during SHUTDOWN.
