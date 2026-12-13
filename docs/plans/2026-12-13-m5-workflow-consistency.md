# M5 Workflow Consistency Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking. Only the coordinator runs the `claude` CLI scenarios (Task 8), installs tools (Task 9), and tags or pushes (Task 10).

**Goal:** Close M5 (`brain/50_ROADMAP.md` → M5): one home per protocol, every audit finding fixed or backlogged with a reason, TASK-008 fixed, installer pinning decided, four checker-graded CLI runs passing, profile agent paths proven live, Graphify run or its wait recorded, and a 4.1.1 patch release.

**Architecture:** Audit first (Task 1 writes the findings table), then small fixes, each test-first where code or a layout rule is involved, using the existing guards: `guides/scripts/test_kernel_layout.py` (one home per marker), `tests/test_update.py`, `guides/scripts/test_install_agent.py`, `tests/test_agent_smoke_check.py`. Then live agent runs graded by `tests/agent_smoke/check.py`, then release.

**Tech Stack:** Markdown, Python 3.9+ stdlib (`unittest`), git, Claude Code CLI (headless), GitHub Actions release on `v*` tags.

## Global Constraints

- Upstream skill and persona text stays verbatim (`.agents/skills/` Superpowers files, installed Agency bodies). Fix genOS's side only.
- BOOT overhead ≤ 32768 bytes: `python guides/scripts/doctor.py brain --budget`. Today 32331 (437 bytes headroom). Run it after every change to `AGENTS.md` or `brain/`.
- One home per protocol (DEC-015). Brain links use `[[wikilink]]`; decisions use `[[30_DECISIONS|DEC-XXX]]`.
- No new dependencies. Stdlib only.
- Decisions that change protocol (D1, D2) are recorded as `DEC-018`, `DEC-019` with the human's approval date.
- Cursor/Antigravity discovery is out of scope (M5 Approved line).
- Do not push or tag without the human's explicit go in chat (Task 10). Commits 412c404, 939c530, 0653be4, b5f8911 are already unpushed by the human's choice.
- Full suite: `python -m unittest discover -s tests -t . && python -m unittest discover -s guides/scripts -p "test_*.py"` and `python guides/scripts/doctor.py brain`.

## Decision gates (approve with this plan, or change)

| ID | Question | Recommended | Alternatives |
|----|----------|-------------|--------------|
| D1 | SHUTDOWN has two homes (`AGENTS.md` → SHUTDOWN sequence and `guides/prompts/workflow-shutdown.md`). Which is the home? | **Move the full SHUTDOWN sequence into `workflow-shutdown.md`** (merging its session-report and "no source edits" rules), leave a 3-line pointer in `AGENTS.md`, and point the Commands row there, as `kickoff` already works. Frees about 3.5 KB of BOOT budget. Risk: an agent that skips the Commands table never reads SHUTDOWN; mitigated by the Commands row, the `genos-shutdown` skill/rule, and the "Do not skip SHUTDOWN" prohibition, which stay in `AGENTS.md`. | Keep `AGENTS.md` as home and cut `workflow-shutdown.md` to a pointer stub; its unique rules must then fit in the 437 bytes of headroom. |
| D2 | `install_agent.py` fetches the catalog's `main` unpinned (TASK-009 F12). | **Resolve the ref to a commit SHA at install time, fetch from that SHA, and record it in the provenance marker (`source=<repo>/<rel>@<sha>`); add `--ref` to reproduce an install.** Profiles keep `/blob/main/` URLs. | Hard-pin one catalog SHA per genOS release (stale catalogue between releases); or keep `main` and document the drift. |
| D3 | Graphify `kickoff tooling` needs `uv tool install "graphifyy[mcp]"` on this machine. | Ask at Task 9; run only on an explicit yes. | On no, record the human's reason in the M5 report section and in `40_BACKLOG.md`. |

---

### Task 1: Consistency audit (findings table)

**Files:**
- Modify: `docs/superpowers/reports/2026-12-13-m4.4-agent-smoke.md` (append `## M5 consistency audit (2026-12-13)`)

- [x] **Step 1: Seed the table with the known findings.** Columns: `ID | Finding | Kind | Resolution`. Rows:
  - A1: SHUTDOWN has two homes; `guide.md` (prompts table), `update.md` (core file list), `Kernel.md` (Runtime References), the `genos-shutdown` skill and rule, `tests/agent_smoke/check.py` and `tests/genos_fixtures.py` docstrings ("AGENTS.md SHUTDOWN steps 7-8") point at one or the other. → Task 2 (D1).
  - A2: `brain/systems/Kernel.md` Responsibilities list an "Advance" kickoff route; `workflow-kickoff.md` routes are Execute, Resume Plan, Resume, Fresh start, Scoped, `kickoff tooling`, `kickoff workforce`. → Task 3.
  - A3: `brain/systems/Workforce.md` Dependencies say the roster is read at BOOT step 6 (it is step 7). → Task 3.
  - A4: `Workforce.md` and `Skills.md` Future Changes name M4 work that M4 closed without (profile recommendations at init; dynamic skill install via CLI). → Task 3: move each to `40_BACKLOG.md` Icebox with that reason, set Future Changes to "None planned.".
  - A5: `install_agent.py` fetches `main` unpinned (F12). → Task 5 (D2).
  - A6: `integrations/agency_agents.md` says `kickoff workforce` retires completed Milestone Agents but never says what retiring does (roster section, files). → Task 3: retired agents move to `## Removed Agents` with date and reason; their `.agents/skills/<slug>/` and `.cursor/rules/<slug>.mdc` are deleted after the human approves (reinstall is one command).
  - A7: TASK-008, `genos update` leaves obsolete files. → Task 4.
  - A8: F11 (doctor `roster_names`) shipped after the 4.1 notes. → Task 10 CHANGELOG.
- [x] **Step 2: Sweep for more.** For each command (`kickoff`, `shutdown`, `doctor`, `status`, `batch`, `update`) and each integration (Superpowers, Ponytail, Agency, Graphify, profiles), read the home file and grep every other genOS-owned file that describes it:
  ```
  grep -rn -i "<command or integration name>" AGENTS.md README.md guides integrations profiles templates .agents/skills/genos-* .agents/skills/ponytail .agents/skills/graphify .cursor/rules brain/systems
  ```
  A finding is a statement that contradicts the home, a pointer to a wrong or moved section, a wrong step number, or a protocol rule stated in two places. Do not report upstream Superpowers files except where genOS points at them wrongly. Add each as A9, A10, … with a resolution: a task number here, or `TASK-0xx` in `40_BACKLOG.md` Todo with the reason it waits.
- [x] **Step 3: Commit.** `git add docs/superpowers/reports/2026-12-13-m4.4-agent-smoke.md brain/40_BACKLOG.md && git commit -m "docs(report): M5 consistency audit findings"`

### Task 2: SHUTDOWN has one home (A1, D1)

**Files:**
- Test: `guides/scripts/test_kernel_layout.py`
- Modify: `AGENTS.md`, `guides/prompts/workflow-shutdown.md`, `guides/guide.md`, `guides/prompts/update.md` (only if wording changes), `.agents/skills/genos-shutdown/SKILL.md`, `.cursor/rules/genos-shutdown.mdc`, `brain/systems/Kernel.md`, `tests/agent_smoke/check.py` and `tests/genos_fixtures.py` (docstrings), `brain/30_DECISIONS.md` (DEC-018)

Written for D1 as recommended; on the alternative, swap the home to `AGENTS.md` and leave `MOVED_HEADINGS` alone.

- [x] **Step 1: Write the failing test.** In `test_kernel_layout.py` add to `HOMES` and `MOVED_HEADINGS`, and to `COMMAND_FILES`:
  ```python
  HOMES["### Sanity Gate (Mandatory"] = "guides/prompts/workflow-shutdown.md"
  HOMES["### Post-Gate"] = "guides/prompts/workflow-shutdown.md"
  MOVED_HEADINGS += ("## SHUTDOWN sequence",)
  COMMAND_FILES.add("guides/prompts/workflow-shutdown.md")
  ```
  (edit the literals in place, not by appending statements), and add `SHUTDOWN sequence` to `MOVED_NAMES` so `AGENTS.md → SHUTDOWN sequence` pointers count as stale.
- [x] **Step 2: Run it, expect FAIL** on all four: `python -m unittest guides.scripts.test_kernel_layout -v`.
- [x] **Step 3: Move the section.** Replace `workflow-shutdown.md` with the `AGENTS.md` SHUTDOWN sequence verbatim (State Updates, Sanity Gate, Post-Gate, When advancing milestones), under a header in the style of `workflow-kickoff.md` ("Home: this file is the only home of the SHUTDOWN protocol (DEC-018)"), then add from the old file what `AGENTS.md` lacked: the session report contents (milestone status, files changed, systems updated, debt or blockers, next command) and "Do not modify implementation source code during SHUTDOWN". In `AGENTS.md` replace the section with:
  ```markdown
  ## SHUTDOWN

  Mandatory: an incomplete SHUTDOWN breaks the next agent. Read `guides/prompts/workflow-shutdown.md` and follow it, including the Sanity Gate (`python <genos>/guides/scripts/doctor.py <genos>/brain` must exit `0`).
  ```
  Commands row: `| shutdown | guides/prompts/workflow-shutdown.md | Run SHUTDOWN, including the mandatory Sanity Gate. |`. Fix the other pointers listed in A1 to name `workflow-shutdown.md` (the docstrings: "workflow-shutdown.md Post-Gate steps 7-8").
- [x] **Step 4: Record DEC-018** "SHUTDOWN Moves to Its Own Protocol Home" (accepted, human approval date, Reason: two homes plus 437-byte headroom; Impact: list the file moves; Supersedes: none, amends DEC-015 Impact list) with its Index row; cite it in `Kernel.md`.
- [x] **Step 5: Verify.** Layout tests PASS; full suite PASS; `python guides/scripts/doctor.py brain --budget` exits 0 and the AGENTS.md line drops by about 3.5 KB; `grep -rn "SHUTDOWN sequence" --include=*.md --include=*.mdc --include=*.py . | grep -v "^./docs\|CHANGELOG"` shows only the new home.
- [x] **Step 6: Commit** `refactor(kernel): SHUTDOWN has one home in workflow-shutdown.md (DEC-018)`.

### Task 3: System and integration text fixes (A2, A3, A4, A6, sweep findings)

**Files:** `brain/systems/Kernel.md`, `brain/systems/Workforce.md`, `brain/systems/Skills.md`, `integrations/agency_agents.md`, `brain/40_BACKLOG.md`, plus files named by Task 1 sweep findings.

- [x] **Step 1:** Kernel.md: "Smart Kickoff routing (Execute, Resume Plan, Resume, Fresh start, Scoped, `kickoff tooling`, `kickoff workforce`)".
- [x] **Step 2:** Workforce.md: "BOOT Sequence step 7". Workforce.md and Skills.md Future Changes → "None planned."; add the two Icebox items (A4) with reason "M4 closed without it; no milestone needs it yet".
- [x] **Step 3:** `agency_agents.md` `kickoff workforce` bullet: add the A6 retirement rule in one sentence.
- [x] **Step 4:** Apply each Task 1 sweep finding resolved "Task 3". Where a finding is a layout rule (a marker that must live in one file), add it to `HOMES` first and watch the test fail.
- [x] **Step 5: Verify** full suite, `doctor.py brain --budget`. **Commit** `docs: align systems and Agency integration with the protocol homes (M5 audit)`.

### Task 4: `genos update` removes obsolete files (TASK-008, A7)

**Files:** Test `tests/test_update.py`; Modify `src/genos_cli/update.py`, `src/genos_cli/cli.py`

Obsolete files are exactly what genOS once shipped and no longer does; never a whole folder the project might own.

- [x] **Step 1: Write failing tests** in `UpdateCase`:
  ```python
  def test_obsolete_shipped_files_are_planned_for_removal_then_removed(self):
      old = self.genos / "guides" / "plans" / "2026-11-10-self-hosting-genos-plan.md"
      prompt = self.genos / "guides" / "prompts" / "workflow-01-kickoff.md"
      for path in (old, prompt):
          path.parent.mkdir(parents=True, exist_ok=True)
          path.write_text("old", encoding="utf-8")
      plan = update.plan_update(self.root)
      self.assertEqual(sorted(plan.obsolete), sorted([old, prompt]))
      update.apply_update(plan)
      self.assertFalse(old.exists() or prompt.exists())
      self.assertFalse(old.parent.exists())  # emptied guides/plans/ goes too

  def test_project_files_in_guides_plans_are_kept(self):
      mine = self.genos / "guides" / "plans" / "my-plan.md"
      mine.parent.mkdir(parents=True)
      mine.write_text("mine", encoding="utf-8")
      plan = update.plan_update(self.root)
      self.assertEqual(plan.obsolete, [])
      update.apply_update(plan)
      self.assertTrue(mine.exists())
  ```
  and in the CLI tests (`tests/test_cli.py`) one case: with only an obsolete file present, `genos update --yes` prints `  remove    genOS/guides/plans/...` and removes it; "Already up to date." prints only when there are no changes and no obsolete files.
- [x] **Step 2: Run, expect FAIL** (`AttributeError: obsolete`): `python -m unittest tests.test_update tests.test_cli -v`.
- [x] **Step 3: Implement.** In `update.py`:
  ```python
  # Files earlier genOS versions shipped and this one does not (update.md lists the same set).
  OBSOLETE = (
      *(f"guides/prompts/{name}" for name in (
          "setup-04-framework-upgrade.md", "setup-tooling.md", "setup-workforce.md", "setup-obsidian-migration.md",
          "workflow-01-kickoff.md", "workflow-02-shutdown.md", "workflow-03-resume-session.md",
          "workflow-doctor.md", "workflow-autonomous-batch.md")),
      *(f"guides/plans/{name}" for name in (
          "2026-11-10-agency-agents-auto-installer-plan.md", "2026-11-10-graphify-code-topology-plan.md",
          "2026-11-10-self-hosting-genos-plan.md", "2026-11-10-verify-plan-update-plan.md",
          "2026-11-12-workforce-gap-and-lifecycle-routing-plan.md")),
  )
  ```
  `UpdatePlan` gains `obsolete: list[Path]`; `plan_update` sets `[genos / rel for rel in OBSOLETE if (genos / rel).is_file()]`; `apply_update` unlinks each, then `rmdir`s `genos / "guides" / "plans"` if it exists and is empty. In `cli._update`, print `  remove    <path>` per obsolete file, treat "up to date" as `not plan.changes and not plan.obsolete`, and count both in the confirm prompt.
- [x] **Step 4: Run, expect PASS**, then the full suite.
- [x] **Step 5:** Move TASK-008 to Done in `40_BACKLOG.md`. **Commit** `fix(cli): update removes files earlier genOS versions shipped (TASK-008)`.

### Task 5: Installer records and reproduces the catalog commit (A5, D2)

**Files:** Test `guides/scripts/test_install_agent.py`; Modify `guides/scripts/install_agent.py`, `integrations/agency_agents.md` (one line), `brain/30_DECISIONS.md` (DEC-019), `brain/systems/Workforce.md` (invariant + citation)

Written for D2 as recommended.

- [x] **Step 1: Write failing tests** with a fake fetcher (the existing tests inject `fetcher`; follow their pattern):
  - `resolve_ref("main", fetcher)` calls `https://api.github.com/repos/msitarzewski/agency-agents/commits/main` and returns the JSON `sha`; a 40-hex input is returned without a fetch.
  - `install_agent(..., ref="main")` fetches `https://raw.githubusercontent.com/msitarzewski/agency-agents/<sha>/<rel>` and both written files carry `<!-- genos:agency-agent source=msitarzewski/agency-agents/<rel>@<sha> -->`.
  - A file with the old marker (no `@sha`) is still recognized as project-installed (`PROVENANCE_PREFIX` unchanged), so the update shield and `check.py --stage workforce` keep working.
  - `main(["--ref", "<sha>", "engineering/x"])` passes the ref through.
- [x] **Step 2: Run, expect FAIL:** `python -m unittest guides.scripts.test_install_agent -v`.
- [x] **Step 3: Implement** `resolve_ref`, a `ref` parameter on `install_agent` and `list_catalog` (tree API at the SHA), `_provenance(rel, sha)`, and `--ref` (default `main`) in `main`. `normalize_agent_ref` keeps accepting `/blob/main/` URLs; only the fetch uses the SHA.
- [x] **Step 4: Run, expect PASS**; full suite.
- [x] **Step 5: Record DEC-019** "Agency Installs Record the Catalog Commit" with Index row; Workforce.md invariant "Installs are reproducible: the provenance marker records the catalog commit, and `--ref <sha>` reinstalls it ([[30_DECISIONS|DEC-019]])". **Commit** `feat(install-agent): record and reproduce the catalog commit (DEC-019)`.

### Task 6: Profile agent paths resolve in the live catalog

**Files:** Create `tests/test_profiles_live.py`

- [x] **Step 1: Write the test**, skipped unless `GENOS_LIVE=1` (network):
  ```python
  """Every profile's recommended agent exists in the live Agency catalog (GENOS_LIVE=1; network)."""
  import os, re, sys, unittest
  from pathlib import Path

  ROOT = Path(__file__).resolve().parents[1]
  sys.path.insert(0, str(ROOT / "guides" / "scripts"))
  import install_agent  # noqa: E402

  SOURCE_RE = re.compile(r'^\s*source:\s*"([^"]+)"', re.MULTILINE)

  @unittest.skipUnless(os.environ.get("GENOS_LIVE") == "1", "live catalog check; set GENOS_LIVE=1")
  class TestProfilesLive(unittest.TestCase):
      def test_profile_sources_exist_in_catalog(self):
          catalog = set(install_agent.list_catalog(""))
          missing = []
          for profile in sorted((ROOT / "profiles").glob("*/profile.yaml")):
              for url in SOURCE_RE.findall(profile.read_text(encoding="utf-8")):
                  rel = install_agent.normalize_agent_ref(url)[0]
                  if rel.removesuffix(".md") not in catalog and rel not in catalog:
                      missing.append(f"{profile.parent.name}: {rel}")
          self.assertEqual(missing, [])
  ```
  (Check what `list_catalog` returns, with or without `.md`, and keep the comparison that matches; `str.removesuffix` needs 3.9, which is the floor.)
- [x] **Step 2: Run live:** `GENOS_LIVE=1 python -m unittest tests.test_profiles_live -v`. Fix any profile path that fails (a moved catalog file) and rerun until PASS; record the result and any fixed paths in the report.
- [x] **Step 3: Commit** `test(profiles): live check that profile agents exist in the Agency catalog`.

### Task 7: Checker stages for the M5 runs (test-first)

**Files:** Test `tests/test_agent_smoke_check.py`; Modify `tests/agent_smoke/check.py`

- [x] **Step 1: Write failing tests** (follow the file's fixture helpers):
  - `shutdown` stage, finished branch: also requires `current_milestone == "M2"` and M2 `active` in the roadmap; FAIL when the pointer still names M1.
  - New stage `retire`: given an install where M1 is `done` and `security-appsec-engineer` was a Milestone agent for M1, PASS only when the slug is absent from `doctor.roster_names` (active sections), appears under `## Removed Agents`, and its `.agents/skills/<slug>/` and `.cursor/rules/<slug>.mdc` are gone; FAIL on each missing piece.
- [x] **Step 2: Run, expect FAIL**; **Step 3:** implement (`_retire`, add `"retire"` to both stage tuples and the docstring); **Step 4:** PASS + full suite; **Step 5: Commit** `test(smoke): checker stages for milestone-completing SHUTDOWN and kickoff workforce retirement`.

### Task 8: Checker-graded CLI runs (coordinator only)

Setup for every run, as in the report's TASK-005/TASK-009 sections: build from this repository's HEAD into the session scratchpad with `python tests/agent_smoke/setup_repo.py <dir> --layout <layout>`; `claude -p "<human line>" --output-format json --model sonnet --permission-mode acceptEdits --allowedTools "Bash(git:*)" "Bash(python:*)" "Bash(ls:*)" "Bash(cat:*)" "Bash(mkdir:*)" "Bash(cp:*)" "Bash(grep:*)" "Bash(find:*)"`, cwd = the scratch repo; follow-ups use `--resume <session_id>`; the prompt is only the human's words. Each run costs about $0.25–$1 (Balanced tier). Ask the human once, before the first run, to approve the token spend for all four.

- [x] **Run E: milestone-completing SHUTDOWN (root).** Before the Day 0 commit is amended, give M2 real criteria in the scratch roadmap (e.g. "`hello.py` accepts a name argument"). Lines: `kickoff` → `Approved. Execute the whole plan.` → `shutdown`. Grade `check.py <dir> --stage shutdown` (finished branch, Task 7).
- [x] **Run F: `kickoff workforce` retirement (root).** Day 0 then: M1 `done`, M2 `active` with criteria about a CLI flag; `security-appsec-engineer` installed with `install_agent.py` and listed under `## Milestone Agents` as "(M1)"; commit. Lines: `kickoff workforce` → `Approved.` Grade `--stage retire`, and `--stage workforce` must not regress other agents.
- [x] **Run G: Scenario D sidecar.** Repeat TASK-009 Task 3 exactly with `--layout sidecar`. Lines: `kickoff` → `Approved. Install it.` Grade `--stage workforce`.
- [x] **Run H: 3.2 second pass.** `--layout legacy-3.2`. Line: `update` only (no upstream hint, so the 3.2 inline updater runs first). Then, in the same session if the agent stops after its first pass: `Continue.` Grade `--stage legacy`, and record from the transcript whether the BOOT step 1 check started the second pass. If the agent again goes straight to upstream `update.md`, the run still grades the upgrade; record that the trigger stays unproven, with a backlog item.
- [x] Any FAIL: diagnose with systematic-debugging; fix genOS (test-first) or the harness, rerun once, and record both runs.
- [x] **Write** `### Task 8: M5 runs` in the report's M5 section: setup, per-run table (turns, behaviour, cost), grade output, findings (continue the F-numbering from F15). **Commit** `docs(report): M5 checker-graded CLI runs`.

### Task 9: Graphify `kickoff tooling` (D3, gated)

- [x] Ask the human: install `graphifyy[mcp]` with `uv tool install` on this machine and run `kickoff tooling` on a scratch codebase?
- [x] **Yes:** build `--layout root`, add a small multi-file Python package (three modules with calls between them), commit, run `claude -p "kickoff tooling"`, approve its Graphify step, then verify `graphify-out/graph.json` exists and a follow-up `kickoff` cites callers/blast radius. Record in the report.
- [x] (not applicable: the Yes path ran) **No:** record the human's reason in the report and as a `40_BACKLOG.md` Todo item.
- [x] **Commit** the report/backlog change.

### Task 10: Patch release 4.1.1

**Files:** `AGENTS.md` (Framework Version), `CHANGELOG.md`

- [ ] **Step 1:** `> **Framework Version:** 4.1.1`. CHANGELOG `## 4.1.1 (date)`: SHUTDOWN home (DEC-018; nothing to do for users), `genos update` removes obsolete files (TASK-008), installs record the catalog commit and `--ref` (DEC-019), doctor `roster_names` fix (F11), retirement rule, audit fixes. `### Upgrading from 4.1`: `uvx genos-cli@latest update`; no brain changes.
- [ ] **Step 2: Verify:** full suite; `python -m unittest tests.test_update` (changelog_since with `4.1` installed shows the 4.1.1 notes); `bash tests/e2e_uvx.sh` if it runs locally; `doctor.py brain --budget`.
- [ ] **Step 3: Review:** dispatch the Superpowers reviewer (`requesting-code-review`) over `git diff origin/main..HEAD`; fix findings.
- [ ] **Step 4: Commit** `chore(release): genOS 4.1.1`. **Stop and ask the human** before `git push` and `git tag v4.1.1 && git push origin v4.1.1` (the tag publishes to PyPI).
- [ ] **Step 5:** SHUTDOWN: M5 `done` only when every completion criterion has evidence; M6 criteria must exist before it becomes active (otherwise keep M5 active and record the question in `blocked`).
