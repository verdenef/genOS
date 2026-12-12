# genOS Real-World Readiness (M4) — Design

- **Date:** 2026-12-12
- **Status:** approved by human (design); implementation plans pending per child milestone
- **Amended:** M4.2 protocol homes, decision loading, and the BOOT budget were changed at kickoff by DEC-015 (`brain/30_DECISIONS.md`); `brain/50_ROADMAP.md` holds the binding M4.2 criteria.
- **Roadmap:** `M4` (parent) → `M4.1` Enforcement → `M4.2` Token Efficiency → `M4.3` CLI Distribution
- **Deferred:** Team collaboration for multi-developer GitHub PR workflows is iceboxed as `TASK-001` in `brain/40_BACKLOG.md` until M4 lands.

## Problem

M3 made every genOS command correct *as written*, but three things still block adoption by many real users:

1. **Correctness depends on discipline.** Checkpointing, the Sanity Gate, and SHUTDOWN only happen if the agent chooses to follow them. Nothing runs `doctor.py` automatically, and this repo has no CI.
2. **Token cost grows with project age.** A BOOT currently reads ~97 KB (~24k tokens) before any work: `AGENTS.md` is 41 KB (~18 KB of it rarely-used protocols), and `30_DECISIONS.md` (21 KB for 14 decisions) is read in full and grows with every decision.
3. **Install and upgrade are multi-step prompts an agent must interpret.** There is no versioned, one-command install.

## Decisions taken during brainstorming

| Question | Choice |
|---|---|
| Scope | All three outcomes in one program milestone |
| Structure | Parent `M4` with three ordered, independently verifiable children |
| Enforcement strictness | Block commits only when `brain/` files are staged; never block code-only commits |
| Token optimization | Kernel split + index-first decision loading + measured BOOT budget |
| CLI distribution | Stdlib-only Python package on PyPI (run via `uvx` / `pipx`) |

Order rationale: enforcement is independent of kernel layout and protects the later restructuring; the kernel split must precede the CLI so the CLI packages the final layout instead of being reworked.

## M4.1 — Enforcement

**Objective:** Brain integrity is enforced automatically, without relying on the agent remembering.

**Deliverables**
- `guides/scripts/doctor.py --fix`: applies only mechanical, lossless repairs, then re-validates:
  - add missing `20_PROGRESS.yaml` keys (scalars `null`, lists `[]`)
  - convert `null` list keys to `[]`
  - convert bare `[[DEC-XXX]]` to `[[30_DECISIONS|DEC-XXX]]`
  - Milestone pointer, Index desync, and roster problems stay human decisions (reported, never auto-fixed).
- New `doctor.py` checks: Empty Brain detection (Vision `_TBD_`, reported distinctly from failures) and `schema_version` matching the template's current version.
- Git pre-commit hook (stdlib Python) that runs `doctor.py` only when files under `<genos>/brain/` are staged and blocks the commit on failure. An installer command (`doctor.py --install-hook` or a sibling script) that **chains** onto any existing `pre-commit` hook (husky, pre-commit framework, custom) instead of overwriting it, and is idempotent.
- CI: a GitHub Actions workflow for this repository (pytest on `guides/scripts`, `doctor.py brain`, `doctor.py templates/brain --template`), plus a copyable downstream workflow template under `templates/`.
- Day 0 setup (`setup-init.md`) and `update` offer to install the hook (approval-gated).

**Completion criteria**
- In a temporary git repo: committing an invalid staged brain is blocked; a code-only commit with an invalid brain is not blocked; a valid brain commits.
- Installing the hook over an existing `pre-commit` hook preserves and still runs the original.
- `--fix` repairs each mechanical case in tests and never touches non-mechanical issues.
- CI workflow passes on this repository.

**Risks**
- Hook collisions with existing tooling → chain, never overwrite; tested explicitly.
- Hooks are bypassable (`--no-verify`) → CI is the backstop for teams.

## M4.2 — Token Efficiency

**Objective:** BOOT cost is bounded and does not grow linearly with project history.

**Deliverables**
- Lean always-loaded `AGENTS.md`: Ownership, semantics, Empty Brain, knowledge boundaries, linking, zero-history recovery, multi-agent, critical evaluation, Commands table, BOOT, SHUTDOWN + Sanity Gate, prohibitions.
- On-demand protocol files under `guides/protocols/` for Framework Update, Autonomous Batch, Doctor details, Model & Session Guidance, and Bootstrapping. The Commands table names the exact file to read before executing each command; existing skills (`.agents/skills/genos-*`) point to the same files.
- Index-first decision loading: BOOT reads the `30_DECISIONS.md` Index, then only entries linked from in-scope `brain/systems/*.md` files plus any `proposed` decisions.
- BOOT budget checker (script or `doctor.py` flag) that measures the BOOT read set and fails above the target.
- `DEC-015` recording the kernel split; `CHANGELOG.md` entry with upgrade notes. Likely released as **genOS 4.0** because the kernel layout changes.
- `update` protocol and sidecar gitignore cover `guides/protocols/` (already tracked via `guides/`).

**Completion criteria**
- BOOT read set for this repository is at or below ~40 KB (~10k tokens), enforced by the budget checker in CI.
- `kickoff`, `shutdown`, `doctor`, `status`, `batch`, and `update` each still reach their full protocol (verified by a reference check that every on-demand file named in the Commands table exists and every moved section has exactly one home).
- `doctor.py` passes on `brain/` and `templates/brain --template`.

**Risks**
- Agents skip on-demand files → explicit "read `<file>` before executing" wording in the Commands table and skills; reference check in CI.
- Index-first loading misses a relevant decision → BOOT still reads any decision the task directly touches; `proposed` decisions are always read.

## M4.3 — CLI Distribution

**Objective:** One command installs, upgrades, and validates genOS in any repository.

**Deliverables**
- Stdlib-only Python package exposing `genos init [--sidecar]`, `genos update`, `genos doctor [--fix]`, `genos install-agent`, reusing `doctor.py` and `install_agent.py` logic rather than duplicating it.
- `init` scaffolds `brain/` from `templates/brain/`, the sidecar `.gitignore`, root discovery pointers (`AGENTS.md`, `CLAUDE.md`, `.cursor/rules/genos.mdc`), and offers the M4.1 hook.
- `update` performs the drift check and shows the plan (including `CHANGELOG.md` entries); applies only after confirmation, honoring the Strict Shield List.
- Release pipeline: GitHub Actions publishes to PyPI from git tags (trusted publishing); package version tracks Framework Version.

**Completion criteria**
- `init` in a fresh directory produces a brain that passes `doctor.py --template`.
- IDE discovery files are wired for both root and sidecar installs.
- End-to-end `uvx <package> init` runs in CI on Windows, macOS, and Linux.

**Open items**
- PyPI package name availability (`genos` may be taken; fallback e.g. `genos-cli`).

## Out of scope

- Team collaboration / multi-developer brain (`TASK-001`).
- npm distribution.
- Replacing current integrations (Superpowers, Agency Agents, Graphify, Ponytail); evaluations of external toolkits are separate decisions.
