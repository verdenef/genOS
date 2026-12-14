# Systems Architecture

Navigation index for `brain/systems/`. AI-maintained. See `AGENTS.md` → Ownership.

- Status and design knowledge live only in each `brain/systems/<Name>.md`; this index has no Status column.
- System names are PascalCase and globally unique across category folders, so `[[Name]]` links and `systems_in_scope: [Name]` resolve without paths.
- Create a system by duplicating `SYSTEM.md` and add its row below. When to create, split, merge, or categorize systems: `guides/guide.md` → Systems.

---

## Systems Index

| System | Category | Description | File |
|--------|----------|-------------|------|
| [[Kernel]] | Core | Governs session lifecycle, state handoff, and execution protocols across AI agents. | `brain/systems/Kernel.md` |
| [[Updater]] | Maintenance | Manages framework upgrade lifecycle while strictly preserving user project brain, custom configurations, and source code. | `brain/systems/Updater.md` |
| [[Skills]] | Execution | Manages specialized agent capabilities, Superpowers execution patterns, and senior developer restraint protocols. | `brain/systems/Skills.md` |
| [[Workforce]] | Governance | Coordinates active, deferred, and milestone-specific AI agents, enforcing the Hard Persona Gate before planning. | `brain/systems/Workforce.md` |
| [[Showcase]] | Onboarding | Renders the genOS showcase video and README thumbnail from code, outside the shipped package. | `brain/systems/Showcase.md` |

---

## Excluded Paths

- `.gitignore`: this repository's own ignore rules; not shipped (downstream templates are under `templates/`, owned by [[Kernel]]).
- `docs/assets/`: static README imagery; no runtime behavior.
