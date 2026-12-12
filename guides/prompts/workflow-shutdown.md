# Shutdown — Reference & Alternative Trigger

> **Primary trigger:** Type `shutdown` in any AI chat where genOS is loaded.
> **Alternative trigger:** `@workflow-shutdown.md` for explicit confirmation.
> **Full protocol definition:** `AGENTS.md` → SHUTDOWN sequence

This file provides detailed reference for the shutdown workflow and serves as an alternative trigger mechanism.

---

Perform the genOS SHUTDOWN procedure following `AGENTS.md` strictly.

Instructions:

1. Determine whether the active milestone (or active plan) is **complete** or **pausing mid-milestone**:
   - **If milestone is complete:** Verify every completion criterion in `50_ROADMAP.md` is satisfied, mark the milestone `done`, activate the next milestone, set `current_milestone` in `20_PROGRESS.yaml` to the next ID, clear `working_on: []`, and set `active_plan: null`.
   - **If pausing mid-milestone:** Leave the active milestone as `active` in `50_ROADMAP.md`. Retain `active_plan` (if mid-plan) and only open, in-flight items in `working_on` so the next session can resume cleanly.
2. Update ONLY the necessary genOS files.
3. Update affected `brain/systems/<Name>.md` documents only if design intent, invariants, dependencies, or Status changed.
4. Update `brain/20_PROGRESS.yaml`:
   - `working_on`, `active_plan`, `systems_in_scope`, `blocked`, `known_issues`
   - `session_summary` (honest, self-contained handoff), `last_updated`, `last_agent`, `last_ide`
5. If implementation required a permanent architectural decision, propose a `DEC-XXX` in `30_DECISIONS.md` and keep the Index synchronized.
6. **Sanity Gate (Mandatory Integrity Audit):**
   - Run `python <genos>/guides/scripts/doctor.py <genos>/brain` and confirm exit code `0`.
   - Fix any reported issues and re-run until `OK:` before finishing.
7. Do NOT modify `00_PROJECT.md` without human approval.
8. Do NOT modify unrelated systems.
9. Produce a concise session report containing:
   - milestone status (completed vs paused mid-milestone)
   - files changed
   - systems updated
   - technical debt or blockers
   - next step / recommended next command

Do not modify implementation source code during SHUTDOWN.
Only update genOS brain files.
