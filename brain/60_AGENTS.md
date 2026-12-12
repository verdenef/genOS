# AI Workforce

Authoritative source of truth for the project's AI workforce.
AI-maintained. See `integrations/agency_agents.md` for the selection protocol.

This file tracks which specialist agents (e.g., Agency Agents) are active, deferred, or removed for this project.

## Core Agents
- `ponytail`: Senior developer restraint / Ladder of Restraint enforcement.
- `writing-plans`: Implementation planning and task breakdown.
- `writing-skills`: Skill authoring, testing, and lifecycle management.
- `systematic-debugging`: Root-cause analysis and bug tracing before proposing fixes.
- `test-driven-development`: Red-green-refactor test-driven verification. **Role: Builder discipline.**
- `verification-before-completion`: Evidence and verification before claiming completion.
- `requesting-code-review`: Dispatches the Superpowers reviewer (`.agents/skills/requesting-code-review/code-reviewer.md`). **Role: QA/Auditor.**
- `genos-kickoff`, `genos-shutdown`, `genos-doctor`, `genos-update`: Lifecycle command skills (permanent; they are commands, not milestone personas).

## Milestone Agents
- None

## Optional Specialists
- None

## Deferred Agents
- None

## Removed Agents
- `engineering/engineering-code-reviewer` (Agency Agents): installed and removed on 2026-12-12. This repo is also the genOS distribution, so any project agent in `.agents/skills/` would ship to downstream installs and break the DEC-007 clean core. The existing Superpowers reviewer covers the QA/Auditor role.

## Workforce Rationale
genOS is a markdown protocol plus Python stdlib scripts. Superpowers covers the Builder discipline (TDD) and the QA/Auditor role (code reviewer subagent), so no Agency persona is needed. Re-evaluate if M4 (CLI distribution) adds a packaging or release domain. M4.3 added a packaging/release domain; `engineering/engineering-devops-automator` was declined (clean core), and the Superpowers reviewer checks the release workflow.

## Last Workforce Review
2026-12-13 / M4.3
