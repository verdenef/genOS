# Backlog

Durable ad-hoc queue for non-milestone work (bugs, ideas). AI-owned. See `AGENTS.md` → Ownership.
**Do not duplicate milestone criteria here.** Planned milestones live strictly in `50_ROADMAP.md`.

**Columns:** Todo | Done | Icebox | Rejected  
**In-progress work lives only in** `brain/20_PROGRESS.yaml` → `working_on` — not here.

**Item format:** `- [TASK-001] Description` optional `(ref: DEC-003)`

---

## Todo

<!-- Queued work not yet started -->

## Done

<!-- Completed items -->

## Icebox

<!-- Deferred, not rejected -->

- [TASK-001] Team collaboration for multi-developer GitHub PR workflows. Deferred until real-world readiness and optimization land. Design constraints found so far: `20_PROGRESS.yaml` is single-writer session RAM, so every PR would conflict on it (needs per-developer working state); `DEC-XXX` / `TASK-XXX` numbering and the Index tables collide across parallel branches (needs collision-free IDs); `working_on` ownership does not coordinate across forks or branches. Likely a breaking brain schema change; promote to a roadmap milestone with human approval before starting.

## Rejected

<!-- Explicitly rejected ideas -->
