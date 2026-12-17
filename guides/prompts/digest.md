# Digest — Protocol

> **Triggers:** `kickoff digest`; `setup-init.md` Phase 1 step 4 for an existing codebase; `AGENTS.md` BOOT step 11 when source code exists.
> **Home:** This file is the only home of the codebase digest protocol (DEC-020). Entry points only point here.

---

## Digest Protocol

Turn an existing codebase into brain system files that hold design-level facts and pointers. `<genos>` is the directory that holds the full `AGENTS.md` (`.` for a root install); `brain/` paths are relative to it. Source paths, `docs/plans/` and `active_plan` are relative to the repository root, also in a sidecar install.

### Rules for every phase

- **Evidence:** State only what you can point to in a file. Quote names exactly as the code spells them. Mark anything you infer: invariants with `(inferred from code; confirm)`, anything else with `(inferred)`.
- **Pointers, not dumps:** BOOT loads a system file every time it is in `systems_in_scope`, so each line costs tokens and goes stale when the code changes. In system files, never paste code, never list APIs, endpoints, fields or config values, never copy schemas or file lists (Runtime References excepted), and write no fenced code blocks. Point to the path instead.

### 0. Preconditions

- `brain/00_PROJECT.md` has a Vision. If it is `_TBD_`, ask the `setup-init.md` Phase 1 step 3 questions first and save the answers. Never infer intent from code.
- If `brain/systems/` already has system files, follow **Re-digest** below.

### 1. Inventory

- Run `git ls-files --cached --others --exclude-standard`, then `python <genos>/guides/scripts/doctor.py <genos>/brain --coverage` (CLI installs: `genos doctor --coverage`). It inventories tracked and eligible untracked non-ignored code areas that no system maps yet; that list is your work list. Dot-paths and `node_modules`/`__pycache__` are never eligible. Root-level code files are mapped or excluded individually, or all at once via `` `.` ``. `--coverage` is an area-level inventory (one ref inside an area covers it); `--scope` requires every changed file to sit under a ref.
- Find the manifests, the entry points (mains, CLIs, servers, routes), the test roots, and any generated or vendored code.
- Size: about 150 source files or fewer is one session. Larger: save a digest plan (inventory, map, one task per system) per `workflow-kickoff.md` step 4b, checkpoint `active_plan` and `working_on` (`AGENTS.md` Execution Checkpointing), and resume it in later sessions through the Resume Plan route.

### 2. Topology

- If Graphify is present (`graphify-out/graph.json`), use the graph for clusters, hubs and entry points.
- If the codebase is mature and has no Graphify, offer it now, approval-gated, with the steps in `setup-init.md` Phase 2 step 3 (that section stays their only home).
- Otherwise use file tools and imports.

### 3. System map (approval gate)

- Propose systems along real boundaries: package, service, layer, or bounded context. For each, give a PascalCase name, a one-line purpose, the source areas it owns, and the systems it depends on.
- Assign every source area to exactly one system, or to `## Excluded Paths` with a reason.
- An area whose code enforces no rules of its own is not a system. Fold test roots into the system they test (the main one if they span several). Exclude examples, docs tooling and similar areas, as well as generated, vendored and third-party code.
- **Stop.** Ask the human to approve or change the map. Write nothing in `brain/systems/` before approval.

### 4. Write systems

- Write one file per approved system, copied from `brain/systems/SYSTEM.md`. In a hybrid code + paper repository, use a category folder (e.g. `brain/systems/code/`).
- **Purpose, Responsibilities:** facts you can point to.
- **Dependencies:** `[[SystemName]]` wikilinks.
- **Runtime References:** paths that exist: every source area the system owns (`--coverage` reads this section) plus its entry points. Every path in this section claims ownership for `--scope`, even inside a description, so do not mention another system's paths here. Backtick only paths; `--coverage` and the checker read backticked spans as paths.
- **Status:** `active` if the git log or the human shows ongoing work in it; otherwise `stable`.
- **Invariants:** at least one rule the code enforces (validations, guards, asserts), each ending with `(inferred from code; confirm)`. If a system has none, propose a merge to the human and get the map re-approved; never invent one, and never exclude production code to avoid this.
- **Notes:** only non-obvious quirks. **Future Changes:** only what the human names; otherwise `None known.`
- Add a row for each system to the Systems Index in `brain/systems/README.md`. List excluded areas under its `## Excluded Paths` (add the section if missing) as ``- `path/`: reason`` (the exclusion names the whole area, e.g. `docs/`), and delete the `_TBD_` line.

### 5. Baseline

- Add one milestone, `M0 — Existing baseline`, with status `done`, to `brain/50_ROADMAP.md` (Index row and section). Its deliverables list the major existing capabilities, each with its `[[SystemName]]` link. Invent no dates, phases or history.
- Work already in progress becomes the active milestone only with completion criteria from the human.

### 6. Open questions

- List the "why" questions the code cannot answer (for example, why there are two persistence layers) and ask the human.
- Record each answer as a `DEC-XXX` entry in `brain/30_DECISIONS.md` or as a confirmed invariant (remove its marker).
- Leave unanswered questions open, as `Open question: …` in the affected system's Notes. Never guess an answer.

### 7. Verify

- `python <genos>/guides/scripts/doctor.py <genos>/brain --coverage` and `python <genos>/guides/scripts/doctor.py <genos>/brain` both exit 0. Fix the brain and rerun until they do.

### 8. Hand-off

- Carry the domains you found into the workforce review: on Day 0, the `setup-init.md` Phase 3 workforce audit; on `kickoff digest`, the Workforce Gap Check (`workflow-kickoff.md` step 3).
- For codebases above about 150 source files, mention `engineering/engineering-codebase-onboarding-engineer` as an optional specialist; install it only with the human's approval (`integrations/agency_agents.md`).
- Return to the step that sent you here. From `setup-init.md`, present the roadmap for approval. From `kickoff digest` or BOOT, report the systems written, the exclusions and the open questions.

### Re-digest

- When system files already exist, run `--coverage` first.
- Digest only the uncovered areas, plus systems whose Runtime References paths no longer exist. Use phases 1-4, 6 and 7 for that scope, with the same approval gate.
- Never rewrite confirmed invariants (those without the `(inferred from code; confirm)` marker).
