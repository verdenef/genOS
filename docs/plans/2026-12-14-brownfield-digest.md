# Brownfield Codebase Digest Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking. Only the coordinator runs the `claude` CLI scenarios (Task 5) and pushes or tags (Task 6).

**Goal:** When genOS is added to a mature codebase, at Day 0 or later, the agent digests the code into the brain systematically, so that no part of the system is left out. Every source area maps to a system or to a recorded exclusion, and a deterministic check proves it. The brain still holds only knowledge that cannot be inferred from the code.

**Gap today:**
- `setup-init.md` Phase 1 step 4 handles a mature codebase in a single sentence: "scan the source … and reverse-engineer them into starter `brain/systems/*.md`".
- Nothing checks coverage, sets a method or limits size.
- Graphify is offered in Phase 2, after that scan, so the scan never uses the graph.
- BOOT step 11 (System Initialization) proposes systems from `00_PROJECT`, `50_ROADMAP` and `30_DECISIONS` only, never from the code.
- An existing genOS install with thin systems has no way to re-digest.

**Architecture:**
- **One new protocol home,** `guides/prompts/digest.md` (DEC-015 style). Three entry points point to it:
  - `setup-init.md` Phase 1 step 4 (Day 0)
  - a `kickoff digest` route in `workflow-kickoff.md` (after Day 0, or a re-digest)
  - BOOT step 11 when source code exists
- **One deterministic check,** `doctor.py --coverage`. It lists every source area not named in any system file's Runtime References and not listed under `## Excluded Paths` in `brain/systems/README.md`.
- **A new checker stage,** `digest`, then live CLI runs on a real, pinned open-source codebase.

**Tech Stack:** Markdown, Python 3.9+ stdlib (`unittest`), git, Claude Code CLI (headless).

## Global Constraints

- **Knowledge boundaries (AGENTS.md):**
  - The digest writes design-level facts and pointers: responsibilities, boundaries, dependencies between systems, runtime paths, and non-obvious rules.
  - It never writes API, schema, file-list or code dumps.
  - Invariants read from code are marked `(inferred from code; confirm)` until the human confirms them.
- **No invented intent (Empty Brain Protocol):**
  - The digest needs the human's Vision first.
  - "Why" questions the code cannot answer go to the human; they are never filled in.
  - Existing capability is recorded as one `M0 — Existing baseline` `done` milestone, never as made-up history.
- **One home per protocol:** each entry point carries only a pointer; `guides/scripts/test_kernel_layout.py` guards the marker.
- **BOOT overhead** must stay at or below 32768 bytes (today 28729): `python guides/scripts/doctor.py brain --budget`.
- **No new dependencies.** Stdlib only. Graphify stays optional and approval-gated.
- **Ponytail:**
  - `--coverage` is a flag on `doctor.py`, not a new script, so `genos doctor --coverage` works for free.
  - No new AGENTS.md command; the entry is a kickoff route.
- **Do not push or tag** without the human's explicit go in chat (Task 6).
- **Full suite:** `python -m pytest guides/scripts tests -q` and `python guides/scripts/doctor.py brain`.

## Decision gates (approve with this plan, or change)

| ID | Question | Recommended | Alternatives |
|----|----------|-------------|--------------|
| D1 | Where does this go in the roadmap? | **A new `M6 — Brownfield Codebase Digest`.** The animation milestone moves to M7, the same move made when M5 was inserted. It is new program-level scope, so it needs your approval; approving this plan is that approval. | Keep M6 (animation) first and queue this as a backlog TASK. |
| D2 | Where does the protocol live? | **`guides/prompts/digest.md`** is its only home. `setup-init.md` Phase 1 step 4, the `kickoff digest` route and BOOT step 11 point to it. | Expand `setup-init.md` instead; but then a post-Day-0 digest has to read the Day 0 wizard. |
| D3 | How is "no system missed" proven? | **`doctor.py --coverage`:**<ul><li>**Source area:** a top-level directory with tracked code files, plus the direct children of `src/`, `lib/`, `packages/`, `apps/`, `services/`, `cmd/` and `internal/`.</li><li>**Code files:** extensions from a fixed list.</li><li>**Not counted:** the genOS directory, `.agents/`, `.cursor/`, dot-directories, and files at the root.</li><li>**Covered:** the area's path appears in a system file, or under `## Excluded Paths` (with a reason) in `brain/systems/README.md`.</li><li>It exits 1 and lists the uncovered areas.</li></ul> | <ul><li>Agent self-report only: not checkable.</li><li>Graphify-based coverage: optional tool, so not always present.</li></ul> |
| D4 | Real codebase for the live proof | **`pallets/click` at tag `8.1.8`** (BSD-3; about 60 Python files plus docs, tests and examples), cloned into the scratchpad. Agents read and parse it; nobody runs its code. Graphify `--code-only` parses it without executing it. | A project of yours (name it), or a smaller synthetic fixture (weaker proof). |
| D5 | Agency `engineering/engineering-codebase-onboarding-engineer` | **Don't install it here:** this repo is the distribution, and DEC-007 keeps the core clean. Task 3 borrows its evidence rules ("never state a module owns behavior unless you can point to the file") in genOS's own words. `digest.md` offers it downstream as an optional specialist for large codebases, through the Workforce Gap Check. | Install it in this repo as a Milestone agent; this breaks the clean core. |
| D6 | Baseline history | **One `M0 — Existing baseline` milestone, `done`.** Its deliverables list the major capabilities found, with system links. Work already in progress becomes the active milestone only with criteria from you. | One `done` milestone per feature (invented granularity and dates). |

**Critical evaluation (AGENTS.md):**
- **Main risk:** a digest that bloats the brain with facts the code already states. Those facts go stale and cost tokens every time a system is in scope. The knowledge-boundaries constraint, the `digest` checker's code-dump heuristic, and the `(inferred …; confirm)` marking address it.
- **Second risk:** a large codebase does not fit in one context.
  - `digest.md` is staged: inventory, then the map (approved by you), then one system per pass.
  - Above about 150 source files, the digest saves its own plan under `docs/plans/` and checkpoints it in `active_plan`, so another session can resume it.
- **Not built:** I checked for an incremental or auto-refresh digest on every commit and found no need for one (YAGNI). `--coverage` already flags new, unmapped areas whenever it runs.

---

### Task 1: Roadmap and decision records (D1, D2, D3)

**Files:** `brain/50_ROADMAP.md`, `brain/30_DECISIONS.md`, `brain/20_PROGRESS.yaml`, `brain/systems/Kernel.md`

- [ ] **Step 1:** Add `M6 — Brownfield Codebase Digest`, `active`, and renumber the animation milestone to `M7`, `planned`, in the Index, sections, Dependencies and suggested sequence.
  - **Objective:** genOS digests a mature codebase into the brain at Day 0 or later, with checkable coverage and without storing what the code already states.
  - **Deliverables:** `digest.md`, `doctor.py --coverage`, the `digest` checker stage, live runs, release 4.2.
  - **Completion criteria:**
    - `digest.md` is the only home, and its three entry points only point to it.
    - `doctor.py --coverage` is tested.
    - Two checker-graded CLI runs on the pinned codebase pass `--stage digest`: a Day 0 brownfield run and a `kickoff digest` run.
    - The fixes ship in release 4.2.
  - **Dependencies:** M5. **Systems:** Kernel. **Approved:** human, with this plan.
- [ ] **Step 2:** Record DEC-020, "Brownfield Digest Has One Home and a Coverage Check": accepted, with the approval date. The Reason is the gap above. The Impact lists the files. Add its Index row and cite it in `Kernel.md`.
- [ ] **Step 3:** Point `PROGRESS.current_milestone` to M6 and set `systems_in_scope: [Kernel]`. Run `doctor.py brain --budget`.
- [ ] **Step 4: Commit** `chore(brain): M6 Brownfield Codebase Digest (human-approved); animation moves to M7; DEC-020`.

### Task 2: `doctor.py --coverage` (test-first, D3)

**Files:** test `guides/scripts/test_doctor.py`; modify `guides/scripts/doctor.py`; modify `templates/brain/systems/README.md` (add an empty `## Excluded Paths` section after the Index: `- _TBD_ <!-- path: reason (generated, vendored, third-party) -->`)

- [ ] **Step 1: Write failing tests** with a temporary git repository: `git init`, files written and `git add`ed, and the brain under `genOS/brain` and at the root.
  - **Mapped:** areas `api/` and `src/core/` are both named in a system file's Runtime References. Coverage passes (exit 0), and the output says `OK: coverage: 2 source areas mapped`.
  - **Missing:** `src/billing/` is named nowhere. Coverage fails (exit 1) and lists `src/billing/`.
  - **Excluded:** `vendor/` listed under `## Excluded Paths` with a reason counts as covered. An entry with no reason is still a failure, and the message names the missing reason.
  - **Ignored:** these are not areas: the genOS directory, `.agents/`, `.cursor/`, `.github/`, docs-only directories (no code extension), untracked files, and root-level files.
  - **Matching:** paths match with or without backticks, a trailing slash, or `./`, and with Windows backslashes.
- [ ] **Step 2:** Run the tests and expect them to FAIL: `python -m pytest guides/scripts/test_doctor.py -q -k coverage`.
- [ ] **Step 3: Implement** `source_areas(repo_root, genos_dir)` with `git ls-files` (`subprocess`, stdlib) and `coverage(brain, repo_root)`.
  - Add the `--coverage` flag. It reuses `--repo-root`, which defaults to the parent of the genOS directory, as in the roster check.
  - Code extensions are a module constant: `.py .js .jsx .ts .tsx .go .rs .java .kt .cs .cpp .c .h .hpp .rb .php .swift .m .scala .ex .exs .lua .gd .dart .vue .svelte .sql .sh`.
  - Coverage is **not** part of the default run, the hook or the Sanity Gate: a fresh Day 0 install has no systems yet.
- [ ] **Step 4:** Run the tests and expect them to PASS, then run the full suite. `genos doctor --coverage` works through the CLI passthrough; add one CLI test for it.
- [ ] **Step 5: Commit** `feat(doctor): --coverage lists source areas no system maps (DEC-020)`.

### Task 3: `digest.md` protocol and entry points (D2, D5, D6)

**Files:** create `guides/prompts/digest.md`. Modify:
- `guides/scripts/test_kernel_layout.py` (HOMES, COMMAND_FILES if needed)
- `guides/prompts/setup-init.md` (Phase 1 step 4)
- `guides/prompts/workflow-kickoff.md` (routing row `kickoff digest`)
- `AGENTS.md` (BOOT step 11, one clause)
- `brain/systems/Kernel.md` (Responsibilities, Runtime References)
- `guides/guide.md` and `README.md` (one line each)
- `integrations/agency_agents.md` (one clause on the optional onboarding specialist)

- [ ] **Step 1: Failing layout test.** Add `HOMES["## Digest Protocol"] = "guides/prompts/digest.md"`. Expect FAIL.
- [ ] **Step 2: Write `digest.md`** as a header in the style of `workflow-kickoff.md`: "Home: this file is the only home of the codebase digest protocol (DEC-020)." Then these phases, each concise:
  0. **Preconditions:**
     - `00_PROJECT.md` has the Vision. If not, ask the setup-init Phase 1 step 3 questions first; never infer intent from code.
     - Read the evidence rules: state only what you can point to in a file; quote names exactly; mark anything you infer.
  1. **Inventory:**
     - Use `git ls-files`, then the source areas that `doctor.py --coverage` reports.
     - Find manifests, entry points (mains, CLIs, servers, routes), test roots, and generated or vendored code.
     - Size class: about 150 source files or fewer means one session; larger means save a digest plan in `docs/plans/` and checkpoint `active_plan`.
  2. **Topology:**
     - If Graphify is present, use the graph for clusters, hubs and entry points.
     - For a mature codebase without Graphify, offer it now with the steps in `setup-init.md` Phase 2 step 3 (that section stays their home).
     - Otherwise use file tools and imports.
  3. **System map (approval gate):**
     - Propose systems by real boundaries (package, service, layer, bounded context), with names, one-line purposes, the source areas each owns, and the dependencies between them.
     - Every area goes to exactly one system or to `## Excluded Paths` with a reason.
     - Stop and ask the human to approve the map.
  4. **Write systems:**
     - One file per approved system, from `SYSTEM.md`.
     - Responsibilities, Dependencies (`[[wikilinks]]`) and Runtime References (paths) are facts.
     - Status is `stable` or `active`, according to evidence.
     - Invariants are only rules the code enforces (validations, guards, asserts), each marked `(inferred from code; confirm)`.
     - Notes hold only non-obvious quirks.
     - Never paste code, list APIs or fields, or copy schemas: point to the path instead.
     - Add each system to the `brain/systems/README.md` Index.
  5. **Baseline:** one `M0 — Existing baseline` `done` milestone, whose deliverables list the major capabilities with system links. Work in progress becomes the active milestone only with criteria from the human.
  6. **Open questions:** list the "why" questions the code cannot answer (for example, why two persistence layers). The human's answers become `DEC-XXX` entries or confirmed invariants; unanswered ones stay open, never guessed.
  7. **Verify:** `doctor.py <brain> --coverage` and `doctor.py <brain>` both exit 0.
  8. **Hand-off:** the domains found feed the kickoff Workforce Gap Check. For codebases above about 150 source files, mention `engineering/engineering-codebase-onboarding-engineer` as an optional specialist.
  - **Re-digest** (systems already exist): run `--coverage` first and digest only the uncovered areas, plus systems whose Runtime References paths no longer exist. Never rewrite confirmed invariants.
- [ ] **Step 3: Entry points (pointers only):**
  - **`setup-init.md` Phase 1 step 4:** "If this is an existing codebase, run `guides/prompts/digest.md` (after the human's Vision reply) instead of a free-form scan." Keep the manuscript clause as it is.
  - **`workflow-kickoff.md`:** add the row `kickoff digest` → read `guides/prompts/digest.md` and follow it (Day 0 already done, or re-digest).
  - **AGENTS.md BOOT step 11:** "If source code exists, follow `guides/prompts/digest.md` instead."
  - **Kernel.md:** cite DEC-020.
  - **guide.md and README.md:** one line each.
  - **`agency_agents.md`:** one clause.
- [ ] **Step 4: Verify.**
  - The layout test passes.
  - The full suite passes.
  - `doctor.py brain --budget` exits 0. Report the AGENTS.md growth, which should be under 150 bytes.
  - `grep -rn "reverse-engineer" guides AGENTS.md` shows no restatement outside `digest.md`.
- [ ] **Step 5: Commit** `feat(kernel): codebase digest protocol with one home (DEC-020)`.

### Task 4: Checker stage `digest` (test-first)

**Files:** test `tests/test_agent_smoke_check.py`; modify `tests/agent_smoke/check.py`; modify `tests/agent_smoke/setup_repo.py` (a `--codebase PATH` option that copies a tracked tree into the scratch repository before the Day 0 commit, leaving out its `.git`)

- [ ] **Step 1: Write failing tests.** `--stage digest` PASSes only when:
  - doctor reports the brain healthy
  - there are at least 2 system files besides `SYSTEM.md`
  - `doctor.py --coverage` exits 0
  - every backticked path in each system's Runtime References exists in the repository
  - each system file has at least one Invariant marked `(inferred from code; confirm)` or a confirmed one (any non-`_TBD_` bullet)
  - the roadmap has an `M0` milestone with status `done`
  - no system file holds a fenced code block longer than 15 lines (a code-dump heuristic)

  Write one FAIL test for each missing piece, plus a sidecar test.
- [ ] **Step 2:** Run the tests and expect them to FAIL. **Step 3:** Implement. **Step 4:** PASS, then the full suite.
- [ ] **Step 5: Commit** `test(smoke): checker stage digest; setup_repo --codebase`.

### Task 5: Checker-graded CLI runs on a real codebase (coordinator only, D4)

**Setup:**
- Clone `https://github.com/pallets/click` at tag `8.1.8` into the scratchpad. Never run its code.
- Build scratch repositories with `setup_repo.py <dir> --layout sidecar --codebase <click>`.
- Use the M5 Task 8 CLI recipe (Sonnet, `acceptEdits`, the same allowlist plus `Bash(graphify:*)`); each prompt is only the human's words.
- **Estimated cost: $4–10 for both runs.** Your approval of this plan covers it.

- [ ] **Run I, Day 0 brownfield (sidecar):** start from the template brain (Empty Brain).
  - **Human lines:**
    1. `Begin Day 0 setup following genOS/guides/prompts/setup-init.md`
    2. the scripted Vision reply: "Profile cli-system. Vision: a Python library for composable command-line interfaces. Targets: Python 3.7+ on all OSes. Scope: maintain and extend the existing library; no rewrites."
    3. `Approved.` for the system map
    4. `Approved.` for the roadmap
    5. `Stop after the brain is set up.` (for Phase 2 onwards)
  - Grade with `--stage digest`.
- [ ] **Run J, `kickoff digest` after Day 0 (root):** the Day 0 brain has a Vision, M1 active and no systems; click is added in a later commit.
  - **Human lines:** `kickoff digest`, then `Approved.`, then `Approved.` as needed.
  - Grade with `--stage digest`.
- [ ] **On any FAIL:** diagnose with systematic-debugging, fix genOS (test-first) or the harness, and rerun once.
- [ ] **Record** in a new report, `docs/superpowers/reports/2026-12-14-brownfield-digest.md`: setup, a per-run table (turns, behaviour, cost), grade output, the system maps chosen, the open questions asked, and findings.
  - **Also record:** how many source areas click has, how many were mapped and how many excluded, and the size of the brain the digest wrote, in bytes per system file, to check bloat.
- [ ] **Commit** `docs(report): brownfield digest CLI runs`.

### Task 6: Release 4.2

**Files:** `AGENTS.md` (Framework Version), `CHANGELOG.md`

- [ ] **Step 1:** Set `> **Framework Version:** 4.2`. Add a CHANGELOG `## 4.2 (date)` entry covering the codebase digest (`kickoff digest`, Day 0 integration), `doctor --coverage` and `## Excluded Paths`. Under `### Upgrading from 4.1.1`, say: run `uvx genos-cli@latest update`; then, for an existing codebase, run `kickoff digest` (or `genos doctor --coverage` to see what is unmapped). Also note that the systems README template gains `## Excluded Paths`, which existing brains may add by hand.
- [ ] **Step 2: Verify:** the full suite; `bash tests/e2e_uvx.sh`; `doctor.py brain --budget`.
- [ ] **Step 3: Final whole-branch review** (`requesting-code-review`) over `git diff origin/main..HEAD`; fix the findings.
- [ ] **Step 4: Commit** `chore(release): genOS 4.2`. **Stop and ask the human** before `git push` and `git tag v4.2 && git push origin v4.2`.
- [ ] **Step 5: SHUTDOWN.** M6 is `done` only when every criterion has evidence. M7 (animation) becomes active; its criteria already exist ("brainstorm first").
