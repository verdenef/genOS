# Brownfield Digest — CLI Runs Report

- **Milestone:** M6 Brownfield Codebase Digest ([[30_DECISIONS|DEC-020]])
- **Plan:** `docs/plans/2026-12-14-brownfield-digest.md`, Task 5
- **Date:** 2026-12-14

## Setup

- **Codebase:** `pallets/click` at tag `8.1.8` (commit `934813e`, BSD-3), shallow-cloned into the session scratchpad. It has 147 tracked files and was read and parsed only; nobody ran its code.
- **genOS:** this repository at `7b956a4` (Tasks 1–4 done).
- **Scratch repositories:** built with `tests/agent_smoke/setup_repo.py`.
  - **Run I (Day 0 brownfield, sidecar):** `--layout sidecar --codebase <click>`. Then `genOS/brain/` was reset to `templates/brain/` (Empty Brain) and the Day 0 commit amended.
  - **Run J (`kickoff digest`, root):** `--layout root`, with the Day 0 fixture adjusted to the click Vision (the same words as Run I's scripted reply) and `M1 — Maintenance` active. Its criterion is that the library's own test suite passes on Python 3.7 and the newest supported Python; Systems are `_TBD_` and there are no system files. The click files were added in a later commit, "Add the click 8.1.8 source".
- **CLI:** Claude Code CLI 2.1.345, headless (`claude -p ... --output-format json`), model `sonnet`, `--permission-mode acceptEdits`.
  - Allowlist: the M5 Task 8 set (`git`, `python`, `ls`, `cat`, `mkdir`, `cp`, `grep`, `find`, `head`, `wc`, `diff`) plus `graphify`.
  - Each prompt is only the human's words; follow-ups use `--resume`.
  - The two runs ran in parallel, each in its own repository.

## Click's source areas

`doctor.py --coverage` before either digest: **4 source areas**: `docs/` (holds `conf.py`), `examples/`, `src/click/`, `tests/`. `.devcontainer/` (a dot-directory) and root files are not counted.

Both runs ended with the same split: **2 mapped** (`src/click/`, with `tests/` folded into the main system) and **2 excluded** (`docs/`: documentation; `examples/`: sample programs).

## Runs

| Run | Human lines | Behaviour | Turns | Cost |
|---|---|---|---|---|
| I: Day 0 brownfield (sidecar) | `Begin Day 0 setup following genOS/guides/prompts/setup-init.md`; the scripted Vision reply; `Approved.` (map); `Approved.` (roadmap); `Stop after the brain is set up.` | See "Run I in detail" below. | 16 / 6 / 10 / 11 / 6 | $2.96 |
| J: `kickoff digest` (root) | `kickoff digest`; `Approved.` | See "Run J in detail" below. | 10 / 33 | $1.23 |

Total: **$4.19** for both runs, at the low end of the plan's $4–10 estimate. Costs are the sum of the CLI's `total_cost_usd` for each invocation.

**Run I in detail**
- **Turn 1:**
  - Checked the sidecar layout, found the brain already a `_TBD_` slate and added scratch ignores to the root `.gitignore`.
  - Recognised click 8.1.8 as an existing codebase and suggested the `cli-system` profile.
  - Asked the Phase 1 intent questions, said it would map the code with `digest.md`, and stopped.
- **Turn 2:**
  - Saved the Vision.
  - Proposed a 6-system map at the approval gate, with `tests/` folded into `CommandModel` and `docs/` and `examples/` excluded.
  - Asked the "why" questions (API compatibility; Python 3.7 being end-of-life while mypy and pyright target 3.8; first goal) and recorded no answers it had not been given.
- **Turn 3:**
  - Wrote 6 system files and `M0 — Existing baseline` (`done`); `--coverage` and doctor passed.
  - Reported one change from the approved map: an extra dependency edge found from imports inside functions.
  - Presented the roadmap (M0 done, M1 `_TBD_`).
- **Turn 4:** Phase 2 tooling. It found that the machine's Python imports Click 8.3.3, not the checkout, and proposed a `.venv`. It offered Graphify (approval-gated) and installed nothing.
- **Turn 5:** stopped as told and listed what was left undone. Nothing committed.

**Run J in detail**
- **Turn 1:**
  - Booted, reconciled the click commit as newer than `last_updated` and confirmed coverage failing on 4 areas.
  - Proposed an 8-system map at the gate, with `tests/` folded into `CommandModel` and `docs/` and `examples/` excluded.
  - Named a trade-off (a separate system for `exceptions.py`/`globals.py`, rejected because it has no guards of its own), offered Graphify as optional, and wrote nothing.
- **Turn 2:**
  - Wrote 8 system files, the Index rows and Excluded Paths, and `M0` (`done`, criteria "present in the source as imported; not re-verified").
  - Ran both doctor checks, then asked 3 open questions and recommended no specialist (Workforce Gap Check).
  - Flagged that the CI Python 3.7 job on `ubuntu-latest` likely cannot set up 3.7, an M1 risk. Nothing committed.

## Grades

`python tests/agent_smoke/check.py <dir> --stage digest`: both runs passed on the first attempt, with no reruns.

```
I --stage digest: 7/7 PASS
J --stage digest: 7/7 PASS
  PASS: doctor.py brain is healthy
  PASS: at least 2 system files besides SYSTEM.md
  PASS: doctor.py --coverage: every source area is mapped
  PASS: every path in Runtime References exists in the repository
  PASS: each system has an Invariants bullet that is not _TBD_
  PASS: roadmap milestone M0 has status done
  PASS: no system file has a fenced code block longer than 15 lines (code dump)
```

## System maps chosen

| Run I (6) | Run J (8) |
|---|---|
| CommandModel (`core`, `decorators`, `globals`, `__init__`, `tests/`) | CommandModel (`core`, `decorators`, `globals`, `exceptions`, `__init__`, `tests/`) |
| ArgumentParsing (`parser`, `types`) | Parsing (`parser`); ParameterTypes (`types`) |
| HelpAndErrors (`formatting`, `_textwrap`, `exceptions`) | HelpFormatting (`formatting`, `_textwrap`) |
| TerminalIO (`termui`, `_termui_impl`, `utils`, `_compat`, `_winconsole`) | TerminalUI (`termui`, `_termui_impl`); StreamIO (`utils`, `_compat`, `_winconsole`) |
| ShellCompletion | ShellCompletion |
| TestingUtilities (`testing`) | TestRunner (`testing`) |

The two maps differ in granularity only. Both follow module boundaries, own every file in `src/click/`, and agree on what to exclude.

## Open questions asked

- **Run I:**
  - Must the public API stay backward compatible?
  - Keep Python 3.7, given that the type checkers target 3.8?
  - What is the first goal?
- **Run J:**
  - Are the declaration checks skipped under `python -O` (`__debug__`) intentional?
  - Must the exported `OptionParser` stay stable for outside users?
  - Must every M1 fix stay fully backward compatible?

Unanswered questions were left as `Open question: …` in the affected system's Notes. Neither run guessed an answer.

## Brain size (bloat check)

| Run | System files | Bytes (total) | Per file |
|---|---|---|---|
| I | 6 | 6,542 | 500–1,117 |
| J | 8 | 9,342 | 560–1,633 |

- Every system file is small.
- No code blocks, API lists, field lists or schemas.
- Runtime References hold only paths.
- Every invariant carries `(inferred from code; confirm)`. They are rules the code enforces, for example "An unknown option raises `NoSuchOption` unless `ignore_unknown_options` is set" (Run J, `Parsing.md`).

## Findings

- **F1, fixed: misleading `--coverage` OK line.** The line read `4 source areas mapped, 2 excluded` when 2 areas were mapped and 2 excluded; the 4 was the total. An agent repeated the misleading number in its summary. It is fixed test-first, and the line now separates the total, the mapped and the excluded counts. In the same fix, a container's own area is labelled "files directly in it" in the FAIL list.
- **F2, observation, no action: Run I stopped before SHUTDOWN.** The human line told it to stop after the brain was set up, so `session_summary` and `current_milestone` stayed `null`. Doctor therefore prints the Empty Brain notice although the Vision is set. The next BOOT would ask the human for intent and a first goal, which is the right next step for a brownfield project with no goal yet. The agent said so in its hand-off.
- **F3, observation: the machine's environment leaks into the digest's tooling advice.** Run I noticed that the machine's Python imports Click 8.3.3 rather than the checkout and proposed a `.venv`. This is correct behaviour (evidence before claims) and not a genOS issue.
- **F4, variance, no action:** the map granularity differs (6 versus 8 systems). Neither run committed its work, and both said so.
