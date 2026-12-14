# genOS Stack Profiles

Stack Profiles provide curated, plug-and-play defaults for specific software engineering domains. 

When you run `guides/prompts/setup-init.md`, genOS detects your project environment and asks you to confirm or select a profile. After you confirm, the profile proposes (each item needs your approval):
- **Recommended MCP Tooling:** Live runtime observers tailored to the stack.
- **Starter Systems:** Architectural baseline templates for `brain/systems/`.
- **Specialist AI Workforce:** Tailored roles for `brain/60_AGENTS.md`.

---

## Available Profiles

| Profile | Target Stack | Key Tooling / MCPs | Starter Systems |
| :--- | :--- | :--- | :--- |
| **`web-fullstack`** | React, Next.js, Vue, Svelte, Node | Playwright, PostgreSQL, REST/GraphQL | Auth, Database, FrontendUI, API |
| **`backend-services`** | Go, Rust, Python FastAPI, Java | Docker, Redis, DB inspector, OpenAPI | Gateway, ServiceCore, Database, Messaging |
| **`mobile`** | Flutter, React Native, Swift, Kotlin | Mobile Emulator, Device Logs | Navigation, LocalCache, RemoteSync, UI |
| **`ai-data`** | Python, PyTorch, LangChain, Pandas | Jupyter, Vector DB, Pipeline Monitor | IngestionPipeline, ModelEngine, Evaluation |
| **`cli-system`** | Rust, Go, C/C++, Shell | Terminal Inspector, Native Debugger | CommandDispatcher, ConfigEngine, OutputFormat |
| **`gamedev`** | Unity, Godot, Unreal Engine | Unity/Godot MCP, Asset Inspector | Movement, Combat, Inventory, Audio |
| **`academic-research`** | Markdown, LaTeX, BibTeX, Obsidian, DOCX | PDF/Citation Reader, Python/R Stats Runner | ThesisCore, LiteratureReview, Methodology, AnalysisAndResults |

---

## Creating a Custom Profile

To add a custom profile for your internal company stack:
1. Create a new directory under `profiles/local/<your-profile-name>/` (preferred) or `profiles/<your-custom-name>/` (a name genOS does not ship).
2. Add a `profile.yaml` following the schema below:

These locations are project-owned: `genos update` and the chat `update` command never read, overwrite, or delete them. Prefer them over editing a shipped `profiles/<name>/profile.yaml`. An untouched copy from any earlier genOS release updates silently; if you edit a shipped profile away from every version genOS shipped (checked against the release's hash allowlist), updates report it as a **profile conflict** and never overwrite it silently: `genos update` refuses until you pass `--keep-profiles` (keep your edit, apply everything else) or `--overwrite-profiles` (reset to the shipped default), or answer the interactive `[k]eep / [o]verwrite / [a]bort` prompt; `--yes` alone does not decide a conflict. Chat `update` asks the same keep-or-overwrite question per file.

```yaml
id: custom-profile
name: "Display Name"
description: "High-level summary of the stack."
detection_indicators:
  - "filename_or_config_pattern"
recommended_mcps:
  - id: mcp-id
    name: "Tool Name"
    purpose: "Why this tool is useful"
recommended_agents:
  - id: "<category>/<agent>.md"
    name: "Display Name"
    source: "https://github.com/msitarzewski/agency-agents/blob/main/<category>/<agent>.md"
    purpose: "What this specialist owns"
starter_systems:
  - name: "SystemName"
    purpose: "Core architectural responsibility"
```
