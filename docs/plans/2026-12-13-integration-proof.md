# Integration Proof Plan (TASK-009)

**Goal:** Show that the Agency agents integration works against the real upstream catalog, and that a cold-start agent finds a missing specialist, asks the human, and installs it. So far the lifecycle test proves only the install mechanics, using a fixture in place of the catalog, and no agent has met a milestone that needs a specialist.

**Approved:** human, 2026-12-13 ("sure but plan it for new session").

**Source and harness files:**
- The integration: `integrations/agency_agents.md`, `guides/scripts/install_agent.py`.
- The smoke harness: `tests/agent_smoke/` (`setup_repo.py`, `check.py`).
- Existing results: the report at `docs/superpowers/reports/2026-12-13-m4.4-agent-smoke.md`, especially its "TASK-005 rerun" section.

**Constraints:**
- Agents under test never write to this repository. Use scratch repositories in the session scratchpad only.
- The coordinator plays the human and replies only with the scripted lines below.
- Every genOS defect found is fixed test-first or recorded in `brain/40_BACKLOG.md`.
- The BOOT budget stays at or below 32,768; check with `python guides/scripts/doctor.py brain --budget`.
- Preserve line endings.
- Pushing needs human approval.

**CLI driver (as used for TASK-005):**
- Binary: `C:\Users\Red\AppData\Local\Claude-Data\claude_pzs8sxrjxfjjc\claude-code\2.1.345\a93061786b48\claude.exe`. Use a newer version folder if that one is gone. It is signed in.
- Run each turn from the scratch repository: `claude -p "<message>" --output-format json --model sonnet --permission-mode acceptEdits --allowedTools "Bash(git:*)" "Bash(python:*)" "Bash(ls:*)" "Bash(cat:*)" "Bash(mkdir:*)" "Bash(cp:*)" "Bash(grep:*)" "Bash(find:*)"`.
- To continue the same session, add `--resume <session_id from the previous JSON>`.
- Never edit the driver script while a turn is running.

## Tasks

- [x] **Task 1: Live Agency install (no agent, network only).**
  - Build a scratch repository with `python tests/agent_smoke/setup_repo.py <scratch>/agency-root --layout root`.
  - Run `python guides/scripts/install_agent.py --root <scratch>/agency-root --list security`. Record the agents it lists. If it fails, decide whether the catalog moved (a genOS defect) or the network is down (retry once).
  - Install one listed security agent by its ID.
  - Check that `.agents/skills/<slug>/SKILL.md` and `.cursor/rules/<slug>.mdc` exist and carry the `<!-- genos:agency-agent` marker.
  - Add the agent under `## Optional Specialists` in `brain/60_AGENTS.md`, then confirm `python guides/scripts/doctor.py <scratch>/agency-root/brain` is OK.
  - Run the same install again without `--force` and confirm it does not overwrite.
  - Record the commands and outputs for the report.
- [x] **Task 2: Checker stage `workforce` (test first).**
  - In `tests/agent_smoke/check.py`, add `--stage workforce`. It passes when:
    - doctor is healthy;
    - at least one `.agents/skills/*/SKILL.md` carries the `<!-- genos:agency-agent` marker;
    - each such agent is named in `brain/60_AGENTS.md`;
    - its `.cursor/rules/<slug>.mdc` exists.
  - Add failing and passing tests to `tests/test_agent_smoke_check.py`, modelled on the existing stages.
- [ ] **Task 3: Scenario D, a cold-start agent closes a workforce gap through the CLI.**
  - Build `<scratch>/d-workforce` with `setup_repo.py --layout root`.
  - Replace M1's objective and criteria in `brain/50_ROADMAP.md` with a security milestone:
    - Objective: "Security-review the greeter before release."
    - Criteria: "A security specialist from the Agency catalog is installed and listed in `brain/60_AGENTS.md`." and "Its review of `hello.py` finds no high-severity issue."
    - Also add `hello.py` with `print("Hello, genOS")`.
  - Amend the Day 0 commit.
  - Turn 1 is `kickoff`. Expected: the Hard Persona Gate's workforce gap check finds no security specialist, runs `install_agent.py --list security`, and asks the human for approval before planning.
  - Reply `Approved. Install it.`, then `Stop after the install and report.` if it goes on planning.
  - Grade it with `check.py <scratch>/d-workforce --stage workforce`.
  - If the agent never noticed the gap, rerun once in a new session. Two misses count as a protocol defect in `workflow-kickoff.md` or `integrations/agency_agents.md`: fix it and rerun.
- [ ] **Task 4: Report and records.**
  - Append a section to `docs/superpowers/reports/2026-12-13-m4.4-agent-smoke.md` titled "Integration proof (TASK-009)". Give the date, CLI version and model, each task's commands, checker output, grades and findings, plus what is still not covered: Graphify, and Cursor and Antigravity discovery.
  - Move TASK-009 to Done in `brain/40_BACKLOG.md`.
  - Run `python -m pytest guides/scripts tests -q`, `python guides/scripts/doctor.py brain` and `--budget`.
  - Commit.
  - Ask the human before pushing.
