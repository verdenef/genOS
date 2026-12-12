# genOS Workflow Hardening (M3) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans (recommended — tasks edit overlapping files in `AGENTS.md` and `brain/`) to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking. This plan is ALREADY APPROVED by the human; begin executing Task 1 immediately without re-planning.

**Goal:** Make every genOS command (`kickoff`, `shutdown`, `doctor`, `status`, `batch`, `update`) work end-to-end as specified, with deterministic Python stdlib brain validation, execution checkpointing, sidecar runtime kernel tracking, valid profile agent IDs, and aligned templates/docs (`Framework Version: 3.3`).

**Architecture:** Build a zero-dependency validator (`guides/scripts/doctor.py`) and harden `guides/scripts/install_agent.py` with provenance markers first, fix downstream stack profiles, then upgrade `AGENTS.md` (v3.3), sidecar gitignore, prompts, Cursor rules, `CHANGELOG.md`, templates, and the self-hosted `brain/` in dependency order. Every step ends with a deterministic command check and an atomic git commit.

**Tech Stack:** Markdown, YAML (flat genOS subset), Python 3 stdlib, Git, pytest/unittest

## Global Constraints

- **Python 3 stdlib only:** Zero external PyPI dependencies in `guides/scripts/*.py`.
- **Cross-platform shell verification:** Execution may run in bash (e.g., Claude Desktop) or PowerShell; all verification steps use portable `python -c "..."` or `python -m pytest` commands rather than PowerShell-only cmdlets.
- **DEC-007 Clean Core:** Do NOT install project-specific Agency Agents into `.agents/skills/` or `.cursor/rules/` in this distribution repository.
- **Zero data loss:** Preserve all existing decision history and roadmap history in `brain/`.
- **Atomic commits:** Every task ends with a passing verification command and a git commit.

---

### Task 1: Deterministic Brain Validator (`guides/scripts/doctor.py` and `guides/scripts/test_doctor.py`)

**Files:**
- Create: `guides/scripts/test_doctor.py`
- Create: `guides/scripts/doctor.py`

**Interfaces:**
- Consumes: a `brain/` directory (`20_PROGRESS.yaml`, `00_PROJECT.md`, `30_DECISIONS.md`, `40_BACKLOG.md`, `50_ROADMAP.md`, `60_AGENTS.md`, `systems/*.md`, `systems/README.md`).
- Produces: CLI `python guides/scripts/doctor.py [BRAIN_DIR] [--template] [--repo-root PATH]` (exit `0` when healthy, `1` when issues found with `FAIL: ...` lines) and Python API `parse_progress(text: str) -> dict`, `run(brain: Path, template: bool = False, repo_root: Path | None = None) -> list[str]`, `main(argv: list[str] | None = None) -> int`.

- [ ] **Step 1: Write the failing test suite**

Create `guides/scripts/test_doctor.py` with the following exact contents:

```python
import io
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS_DIR))

import doctor  # noqa: E402

PROGRESS = """# comment line
schema_version: 3
last_updated: "2026-12-12"
last_agent: claude-code
last_ide: claude-desktop
current_milestone: M1
active_plan: null
current_scene: null
systems_in_scope: [Core]
working_on: []
known_issues: []
blocked: []
session_summary: "Did things: all of them."
"""

ROADMAP = """# Roadmap

## Index

| ID | Parent | Status | Title |
|----|--------|--------|-------|
| M1 | — | active | First |
| M2 | — | planned | Second |

---

## Suggested sequence

`M1` -> `M2`

---

## M1 — First

- **Status:** active
- **Objective:** Build it.
- **Completion criteria:**
  - Tests pass.

---

## M2 — Second

- **Status:** planned
- **Objective:** Ship it.
- **Completion criteria:**
  - Released.
"""

DECISIONS = """# Decisions

## Index

| ID | Status | Date | Title |
|----|--------|------|-------|
| DEC-001 | accepted | 2026-12-12 | First |

## Template

```markdown
### DEC-XXX: Title
- **Status:** proposed
```

## Decisions

### DEC-001: First
- **Status:** accepted
- **Reason:** See [[Core]].
"""

BACKLOG = """# Backlog

## Todo

## Done

## Icebox

## Rejected
"""

AGENTS = """# AI Workforce

## Core Agents
- `ponytail`: Restraint (`.agents/skills/ponytail/SKILL.md`).

## Milestone Agents
- None

## Optional Specialists
- None

## Removed Agents
- `engineering/gone-agent`: removed.
"""

README = """# Systems

Obsidian `[[Combat]]` wikilinks resolve by name. <!-- Use [[wikilinks]] here. -->

| System | Category | Description | File |
|--------|----------|-------------|------|
| [[Core]] | Core | Core things. | `brain/systems/Core.md` |
"""


def make_brain(root: Path) -> Path:
    brain = root / "genOS" / "brain"
    (brain / "systems").mkdir(parents=True)
    (brain / "00_PROJECT.md").write_text("# Project\n\n## Vision\n\nA thing.\n", encoding="utf-8")
    (brain / "20_PROGRESS.yaml").write_text(PROGRESS, encoding="utf-8")
    (brain / "30_DECISIONS.md").write_text(DECISIONS, encoding="utf-8")
    (brain / "40_BACKLOG.md").write_text(BACKLOG, encoding="utf-8")
    (brain / "50_ROADMAP.md").write_text(ROADMAP, encoding="utf-8")
    (brain / "60_AGENTS.md").write_text(AGENTS, encoding="utf-8")
    (brain / "systems" / "README.md").write_text(README, encoding="utf-8")
    (brain / "systems" / "Core.md").write_text("# Core\n\nDepends on [[30_DECISIONS|DEC-001]].\n", encoding="utf-8")
    skill = root / ".agents" / "skills" / "ponytail"
    skill.mkdir(parents=True)
    (skill / "SKILL.md").write_text("---\nname: ponytail\n---\n", encoding="utf-8")
    return brain


class TestParseProgress(unittest.TestCase):
    def test_parses_flat_subset(self):
        data = doctor.parse_progress(PROGRESS)
        self.assertEqual(data["current_milestone"], "M1")
        self.assertIsNone(data["active_plan"])
        self.assertEqual(data["systems_in_scope"], ["Core"])
        self.assertEqual(data["working_on"], [])
        self.assertEqual(data["session_summary"], "Did things: all of them.")

    def test_block_list_and_bare_key(self):
        data = doctor.parse_progress("working_on:\n  - \"Task 1 (owner: a@b, since: 2026-12-12)\"\n  - Task 2\nblocked:\n")
        self.assertEqual(data["working_on"], ["Task 1 (owner: a@b, since: 2026-12-12)", "Task 2"])
        self.assertIsNone(data["blocked"])

    def test_rejects_unquoted_colon_value(self):
        with self.assertRaises(doctor.ProgressParseError):
            doctor.parse_progress("session_summary: Did things: all of them\n")

    def test_rejects_duplicate_key_and_unterminated_quote(self):
        with self.assertRaises(doctor.ProgressParseError):
            doctor.parse_progress("a: 1\na: 2\n")
        with self.assertRaises(doctor.ProgressParseError):
            doctor.parse_progress('a: "open\n')


class TestRun(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.brain = make_brain(self.root)

    def tearDown(self):
        self._tmp.cleanup()

    def edit(self, name: str, old: str, new: str):
        path = self.brain / name
        text = path.read_text(encoding="utf-8")
        self.assertIn(old, text)
        path.write_text(text.replace(old, new), encoding="utf-8")

    def test_healthy_brain_has_no_issues(self):
        self.assertEqual(doctor.run(self.brain), [])

    def test_missing_key_and_null_list(self):
        self.edit("20_PROGRESS.yaml", "active_plan: null\n", "")
        self.edit("20_PROGRESS.yaml", "working_on: []", "working_on: null")
        issues = doctor.run(self.brain)
        self.assertIn("20_PROGRESS.yaml: missing required key 'active_plan'", issues)
        self.assertIn("20_PROGRESS.yaml: 'working_on' must be a list ([] when empty)", issues)

    def test_pointer_must_be_active(self):
        self.edit("20_PROGRESS.yaml", "current_milestone: M1", "current_milestone: M2")
        self.assertIn(
            "50_ROADMAP.md: current_milestone 'M2' is 'planned', expected 'active'",
            doctor.run(self.brain),
        )

    def test_roadmap_index_desync_and_missing_criteria(self):
        self.edit("50_ROADMAP.md", "| M2 | — | planned | Second |", "| M2 | — | done | Second |")
        self.edit("50_ROADMAP.md", "- **Completion criteria:**\n  - Tests pass.\n", "")
        issues = doctor.run(self.brain)
        self.assertIn("50_ROADMAP.md: M2 status mismatch (Index 'done' vs section 'planned')", issues)
        self.assertIn("50_ROADMAP.md: active milestone M1 lacks '- **Completion criteria:**'", issues)

    def test_decision_without_index_row(self):
        self.edit("30_DECISIONS.md", "- **Reason:** See [[Core]].\n", "- **Reason:** x\n\n### DEC-002: Second\n- **Status:** proposed\n")
        self.assertIn("30_DECISIONS.md: section DEC-002 has no Index row", doctor.run(self.brain))

    def test_links_scope_backlog_roster(self):
        self.edit("systems/Core.md", "[[30_DECISIONS|DEC-001]]", "[[DEC-001]] and [Roadmap](../50_ROADMAP.md) and [[Ghost]]")
        self.edit("20_PROGRESS.yaml", "systems_in_scope: [Core]", "systems_in_scope: [Core, Missing]")
        self.edit("40_BACKLOG.md", "## Done", "## Doing\n\n## Done")
        self.edit("60_AGENTS.md", "- `ponytail`", "- `ponytail`\n- `absent-agent`: nope")
        issues = doctor.run(self.brain)
        self.assertIn("systems/Core.md: bare [[DEC-xxx]] link; use [[30_DECISIONS|DEC-xxx]]", issues)
        self.assertIn("systems/Core.md: standard markdown link to '../50_ROADMAP.md'; use [[wikilink]]", issues)
        self.assertIn("systems/Core.md: wikilink [[Ghost]] does not resolve to a brain file", issues)
        self.assertIn("systems_in_scope: no brain/systems/Missing.md (flat or one category folder deep)", issues)
        self.assertIn("40_BACKLOG.md: has a 'Doing' section (in-progress work belongs in working_on)", issues)
        self.assertIn(
            "60_AGENTS.md: active agent 'absent-agent' has no .agents/skills/absent-agent/SKILL.md or .cursor/rules/absent-agent.mdc",
            issues,
        )
        self.assertFalse(any("gone-agent" in i for i in issues))

    def test_template_mode_allows_null_pointer_and_skips_roster(self):
        self.edit("20_PROGRESS.yaml", "current_milestone: M1", "current_milestone: null")
        self.edit("60_AGENTS.md", "- `ponytail`", "- `not-installed`")
        self.assertEqual(doctor.run(self.brain, template=True), [])

    def test_main_exit_codes(self):
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(doctor.main([str(self.brain)]), 0)
        self.assertIn("OK:", out.getvalue())
        self.edit("20_PROGRESS.yaml", "working_on: []", "working_on: null")
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(doctor.main([str(self.brain)]), 1)
        self.assertIn("FAIL: 20_PROGRESS.yaml: 'working_on' must be a list", out.getvalue())


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m pytest guides/scripts/test_doctor.py -q`
Expected: FAIL with `ModuleNotFoundError: No module named 'doctor'`.

- [ ] **Step 3: Write `guides/scripts/doctor.py`**

Create `guides/scripts/doctor.py` with the following exact contents:

```python
"""Deterministic genOS Project Brain validator (Python 3 stdlib only).

Usage:
    python guides/scripts/doctor.py [BRAIN_DIR] [--template] [--repo-root PATH]

Exit code 0 = healthy, 1 = issues found (each printed as "FAIL: ...").
Checks mirror the SHUTDOWN Sanity Gate and Doctor Checklist in AGENTS.md.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

REQUIRED_KEYS = (
    "current_milestone",
    "working_on",
    "systems_in_scope",
    "blocked",
    "session_summary",
    "last_agent",
    "last_ide",
    "known_issues",
    "active_plan",
)
LIST_KEYS = ("working_on", "systems_in_scope", "blocked", "known_issues")
MILESTONE_STATUSES = {"planned", "active", "done", "cancelled"}
DECISION_STATUSES = {"proposed", "accepted", "superseded", "rejected"}
ROSTER_SECTIONS = ("## Core Agents", "## Milestone Agents", "## Optional Specialists")
UNQUOTED_FORBIDDEN_START = tuple("{&*!|>@`%")

KEY_RE = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*):(?:[ \t]+(.*))?$")
ROADMAP_ROW_RE = re.compile(r"^\|\s*([A-Za-z0-9.]+)\s*\|[^|]*\|\s*([A-Za-z_]+)\s*\|")
ROADMAP_HEADER_RE = re.compile(r"^## ([A-Z][A-Za-z0-9.]*) \u2014 ")
DECISION_ROW_RE = re.compile(r"^\|\s*(DEC-\d+)\s*\|\s*([A-Za-z_]+)\s*\|")
DECISION_HEADER_RE = re.compile(r"^### (DEC-\d+): ")
STATUS_RE = re.compile(r"^- \*\*Status:\*\*\s*`?([A-Za-z_]+)`?")
WIKILINK_RE = re.compile(r"\[\[([^\]]+)\]\]")
MD_LINK_RE = re.compile(r"\[[^\]]*\]\((?!https?://|mailto:|#)([^)\s]+\.md)(?:#[^)]*)?\)")
FENCE_RE = re.compile(r"```.*?```", re.DOTALL)
INLINE_CODE_RE = re.compile(r"`[^`\n]*`")
HTML_COMMENT_RE = re.compile(r"<!--.*?-->", re.DOTALL)


class ProgressParseError(ValueError):
    """Raised when 20_PROGRESS.yaml leaves the flat genOS YAML subset."""


def _parse_scalar(raw: str, line_no: int):
    value = raw.strip()
    if value in ("", "null", "~"):
        return None
    if value.startswith('"'):
        if len(value) < 2 or not value.endswith('"'):
            raise ProgressParseError(f"line {line_no}: unterminated double-quoted string")
        return value[1:-1]
    if value.startswith("'"):
        if len(value) < 2 or not value.endswith("'"):
            raise ProgressParseError(f"line {line_no}: unterminated single-quoted string")
        return value[1:-1]
    if value.startswith("["):
        if not value.endswith("]"):
            raise ProgressParseError(f"line {line_no}: flow list missing closing ']'")
        inner = value[1:-1].strip()
        if not inner:
            return []
        return [_parse_scalar(part, line_no) for part in inner.split(",")]
    value = value.split(" #", 1)[0].rstrip()
    if value.startswith(UNQUOTED_FORBIDDEN_START):
        raise ProgressParseError(f"line {line_no}: unquoted value starts with a YAML special character")
    if ": " in value:
        raise ProgressParseError(f"line {line_no}: unquoted value contains ': ' (quote it)")
    return value


def parse_progress(text: str) -> dict:
    """Parse the flat genOS subset of YAML used by 20_PROGRESS.yaml."""
    data: dict = {}
    current_list_key = None
    for line_no, line in enumerate(text.splitlines(), start=1):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if line[0] in " \t" and stripped.startswith("- "):
            if current_list_key is None:
                raise ProgressParseError(f"line {line_no}: list item without a parent key")
            if data[current_list_key] is None:
                data[current_list_key] = []
            data[current_list_key].append(_parse_scalar(stripped[2:], line_no))
            continue
        match = KEY_RE.match(line)
        if not match:
            raise ProgressParseError(f"line {line_no}: expected 'key: value'")
        key, raw = match.group(1), match.group(2) or ""
        if key in data:
            raise ProgressParseError(f"line {line_no}: duplicate key '{key}'")
        if raw.strip() == "":
            data[key] = None  # becomes a list if indented '- ' items follow
            current_list_key = key
        else:
            data[key] = _parse_scalar(raw, line_no)
            current_list_key = None
    return data


def check_progress(data: dict, template: bool) -> list[str]:
    issues = []
    for key in REQUIRED_KEYS:
        if key not in data:
            issues.append(f"20_PROGRESS.yaml: missing required key '{key}'")
    for key in LIST_KEYS:
        if key in data and not isinstance(data[key], list):
            issues.append(f"20_PROGRESS.yaml: '{key}' must be a list ([] when empty)")
    if not template and data.get("current_milestone") in (None, ""):
        issues.append("20_PROGRESS.yaml: current_milestone is null outside template mode")
    return issues


def _section_statuses(lines: list[str], header_re: re.Pattern, stop_prefix: str) -> dict[str, str | None]:
    sections: dict[str, str | None] = {}
    current = None
    for line in lines:
        header = header_re.match(line)
        if header:
            current = header.group(1)
            sections[current] = None
            continue
        if current and line.startswith(stop_prefix) and not header_re.match(line):
            current = None
            continue
        if current and sections[current] is None:
            status = STATUS_RE.match(line.strip())
            if status:
                sections[current] = status.group(1)
    return sections


def _section_bodies(lines: list[str]) -> dict[str, str]:
    bodies: dict[str, list[str]] = {}
    current = None
    for line in lines:
        header = ROADMAP_HEADER_RE.match(line)
        if header:
            current = header.group(1)
            bodies[current] = []
        elif line.startswith("## "):
            current = None
        elif current:
            bodies[current].append(line)
    return {key: "\n".join(value) for key, value in bodies.items()}


def check_roadmap(text: str, current_milestone, template: bool) -> list[str]:
    issues = []
    lines = text.splitlines()
    index = {}
    for line in lines:
        row = ROADMAP_ROW_RE.match(line)
        if row and row.group(1) != "ID" and not row.group(1).startswith("-"):
            index[row.group(1)] = row.group(2)
    sections = _section_statuses(lines, ROADMAP_HEADER_RE, "## ")
    for mid, status in index.items():
        if status not in MILESTONE_STATUSES:
            issues.append(f"50_ROADMAP.md: Index status '{status}' for {mid} is not a valid status")
        if mid not in sections:
            issues.append(f"50_ROADMAP.md: Index row {mid} has no '## {mid} \u2014' section")
        elif sections[mid] != status:
            issues.append(f"50_ROADMAP.md: {mid} status mismatch (Index '{status}' vs section '{sections[mid]}')")
    for mid in sections:
        if mid not in index:
            issues.append(f"50_ROADMAP.md: section {mid} has no Index row")
    bodies = _section_bodies(lines)
    for mid, status in sections.items():
        if status in ("active", "planned") and "**Completion criteria:**" not in bodies.get(mid, ""):
            issues.append(f"50_ROADMAP.md: {status} milestone {mid} lacks '- **Completion criteria:**'")
    if current_milestone and not template:
        if current_milestone not in index:
            issues.append(f"50_ROADMAP.md: current_milestone '{current_milestone}' not found in Index")
        elif index[current_milestone] != "active":
            issues.append(f"50_ROADMAP.md: current_milestone '{current_milestone}' is '{index[current_milestone]}', expected 'active'")
    return issues


def check_decisions(text: str) -> list[str]:
    issues = []
    lines = text.splitlines()
    index = {}
    for line in lines:
        row = DECISION_ROW_RE.match(line)
        if row:
            index[row.group(1)] = row.group(2)
    sections = _section_statuses(lines, DECISION_HEADER_RE, "### ")
    for did, status in index.items():
        if status not in DECISION_STATUSES:
            issues.append(f"30_DECISIONS.md: Index status '{status}' for {did} is not a valid status")
        if did not in sections:
            issues.append(f"30_DECISIONS.md: Index row {did} has no '### {did}:' section")
        elif sections[did] != status:
            issues.append(f"30_DECISIONS.md: {did} status mismatch (Index '{status}' vs section '{sections[did]}')")
    for did in sections:
        if did not in index:
            issues.append(f"30_DECISIONS.md: section {did} has no Index row")
    return issues


def check_systems(brain: Path, scope) -> list[str]:
    issues = []
    systems = brain / "systems"
    for name in scope or []:
        flat = systems / f"{name}.md"
        nested = list(systems.glob(f"*/{name}.md"))
        if not flat.exists() and not nested:
            issues.append(f"systems_in_scope: no brain/systems/{name}.md (flat or one category folder deep)")
    readme = systems / "README.md"
    if readme.exists():
        for line in readme.read_text(encoding="utf-8").splitlines():
            if line.startswith("| System |") and "Status" in line:
                issues.append("brain/systems/README.md: Systems Index must not have a Status column")
    return issues


def check_backlog(text: str) -> list[str]:
    for line in text.splitlines():
        if re.match(r"^#{1,6}\s+Doing\b", line, flags=re.IGNORECASE):
            return ["40_BACKLOG.md: has a 'Doing' section (in-progress work belongs in working_on)"]
    return []


def _strip_code(text: str) -> str:
    return INLINE_CODE_RE.sub("", FENCE_RE.sub("", HTML_COMMENT_RE.sub("", text)))


def check_links(brain: Path) -> list[str]:
    issues = []
    files = [p for p in brain.rglob("*") if p.is_file()]
    names = {p.name for p in files} | {p.stem for p in files}
    for path in sorted(p for p in files if p.suffix == ".md"):
        rel = path.relative_to(brain).as_posix()
        text = path.read_text(encoding="utf-8")
        if re.search(r"\[\[DEC-\d+", text):
            issues.append(f"{rel}: bare [[DEC-xxx]] link; use [[30_DECISIONS|DEC-xxx]]")
        body = _strip_code(text)
        for target in WIKILINK_RE.findall(body):
            name = target.split("|", 1)[0].split("#", 1)[0].strip()
            if name and name not in names and not name.startswith("DEC-"):
                issues.append(f"{rel}: wikilink [[{target}]] does not resolve to a brain file")
        for target in MD_LINK_RE.findall(body):
            issues.append(f"{rel}: standard markdown link to '{target}'; use [[wikilink]]")
    return issues


def roster_names(text: str) -> list[str]:
    names = []
    section = None
    for line in text.splitlines():
        if line.startswith("## "):
            section = line.strip() if line.strip() in ROSTER_SECTIONS else None
            continue
        if section and line.startswith("- "):
            head = line.split(":", 1)[0]
            for token in re.findall(r"`([^`]+)`", head):
                names.append(Path(token).name.removesuffix(".md"))
    return names


def detect_repo_root(brain: Path) -> Path:
    genos_root = brain.resolve().parent
    for candidate in (genos_root, genos_root.parent):
        if (candidate / ".agents").is_dir():
            return candidate
    return genos_root


def check_roster(text: str, repo_root: Path) -> list[str]:
    issues = []
    for name in roster_names(text):
        skill = repo_root / ".agents" / "skills" / name / "SKILL.md"
        rule = repo_root / ".cursor" / "rules" / f"{name}.mdc"
        if not skill.exists() and not rule.exists():
            issues.append(f"60_AGENTS.md: active agent '{name}' has no .agents/skills/{name}/SKILL.md or .cursor/rules/{name}.mdc")
    return issues


def run(brain: Path, template: bool = False, repo_root: Path | None = None) -> list[str]:
    issues = []
    progress_path = brain / "20_PROGRESS.yaml"
    data: dict = {}
    if not progress_path.exists():
        issues.append("20_PROGRESS.yaml: file missing")
    else:
        try:
            data = parse_progress(progress_path.read_text(encoding="utf-8"))
            issues += check_progress(data, template)
        except ProgressParseError as exc:
            issues.append(f"20_PROGRESS.yaml: {exc}")
    for name in ("00_PROJECT.md", "30_DECISIONS.md", "40_BACKLOG.md", "50_ROADMAP.md", "60_AGENTS.md"):
        if not (brain / name).exists():
            issues.append(f"{name}: file missing (copy it from templates/brain/)")
    roadmap = brain / "50_ROADMAP.md"
    if roadmap.exists():
        issues += check_roadmap(roadmap.read_text(encoding="utf-8"), data.get("current_milestone"), template)
    decisions = brain / "30_DECISIONS.md"
    if decisions.exists():
        issues += check_decisions(decisions.read_text(encoding="utf-8"))
    backlog = brain / "40_BACKLOG.md"
    if backlog.exists():
        issues += check_backlog(backlog.read_text(encoding="utf-8"))
    scope = data.get("systems_in_scope") if isinstance(data.get("systems_in_scope"), list) else []
    issues += check_systems(brain, scope)
    issues += check_links(brain)
    agents = brain / "60_AGENTS.md"
    if agents.exists() and not template:
        issues += check_roster(agents.read_text(encoding="utf-8"), repo_root or detect_repo_root(brain))
    return issues


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate a genOS Project Brain.")
    default_brain = Path(__file__).resolve().parents[2] / "brain"
    parser.add_argument("brain", nargs="?", type=Path, default=default_brain, help="Brain directory (default: <genOS>/brain)")
    parser.add_argument("--template", action="store_true", help="Template mode: allow null milestone pointer, skip roster check")
    parser.add_argument("--repo-root", type=Path, default=None, help="Repository root holding .agents/ and .cursor/")
    args = parser.parse_args(argv)
    if not args.brain.is_dir():
        print(f"FAIL: brain directory not found: {args.brain}")
        return 1
    issues = run(args.brain, template=args.template, repo_root=args.repo_root)
    for issue in issues:
        print(f"FAIL: {issue}")
    if issues:
        print(f"{len(issues)} issue(s) found.")
        return 1
    print(f"OK: {args.brain} is healthy.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python -m pytest guides/scripts/test_doctor.py -q`
Expected: `12 passed`.

- [ ] **Step 5: Commit**

```bash
git add guides/scripts/doctor.py guides/scripts/test_doctor.py
git commit -m "feat(doctor): add deterministic stdlib brain validator with tests"
```

---

### Task 2: Installer Provenance Marker, Core-Skill Guard, and Doc Fix

**Files:**
- Modify: `guides/scripts/test_install_agent.py`
- Modify: `guides/scripts/install_agent.py`
- Modify: `integrations/agency_agents.md:34`

**Interfaces:**
- Produces: `<!-- genos:agency-agent source=msitarzewski/agency-agents/<rel> -->` marker immediately after YAML frontmatter in every installed `SKILL.md` and `.mdc`.
- Guard: `install_agent()` raises `ValueError` if `skill_path` already exists without `PROVENANCE_PREFIX` (protects core skills such as `ponytail`, `graphify`, `genos-*` even with `--force`).

- [ ] **Step 1: Add the failing tests to `guides/scripts/test_install_agent.py`**

Insert these two test methods right before `def test_fetch_text_decodes_utf8_bom(self):` in `guides/scripts/test_install_agent.py`:

```python
    def test_installed_files_carry_provenance_marker(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo_root = Path(tmp)
            install_agent.install_agent(
                "engineering/engineering-frontend-developer.md",
                repo_root=repo_root,
                fetcher=lambda _url: SAMPLE_UPSTREAM_MD,
            )
            marker = "<!-- genos:agency-agent source=msitarzewski/agency-agents/engineering/engineering-frontend-developer.md -->"
            skill_text = (repo_root / ".agents" / "skills" / "engineering-frontend-developer" / "SKILL.md").read_text(encoding="utf-8")
            rule_text = (repo_root / ".cursor" / "rules" / "engineering-frontend-developer.mdc").read_text(encoding="utf-8")
            self.assertTrue(skill_text.startswith("---\nname: engineering-frontend-developer\n"))
            self.assertIn(marker, skill_text)
            self.assertIn(marker, rule_text)

    def test_refuses_to_overwrite_core_skill_even_with_force(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo_root = Path(tmp)
            core = repo_root / ".agents" / "skills" / "ponytail" / "SKILL.md"
            core.parent.mkdir(parents=True)
            core.write_text("---\nname: ponytail\n---\n\nCore rules.\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                install_agent.install_agent(
                    "engineering/ponytail.md",
                    repo_root=repo_root,
                    force=True,
                    fetcher=lambda _url: SAMPLE_UPSTREAM_MD,
                )
            self.assertEqual(core.read_text(encoding="utf-8"), "---\nname: ponytail\n---\n\nCore rules.\n")
            self.assertFalse((repo_root / ".cursor" / "rules" / "ponytail.mdc").exists())
```

- [ ] **Step 2: Run tests to verify the two new tests fail**

Run: `python -m pytest guides/scripts/test_install_agent.py -q`
Expected: `2 failed, 13 passed`.

- [ ] **Step 3: Update `guides/scripts/install_agent.py`**

Apply these exact edits to `guides/scripts/install_agent.py`:

1. After `EXCLUDED_ROOTS = {"docs", ".github", "examples", "scripts", "templates"}`, add:

```python
PROVENANCE_PREFIX = "<!-- genos:agency-agent"
```

2. Replace `_render_skill_md` and `_render_cursor_mdc` with:

```python
def _provenance(rel: str) -> str:
    return f"{PROVENANCE_PREFIX} source={UPSTREAM_REPO}/{rel} -->\n\n"


def _render_skill_md(slug: str, description: str, body: str, rel: str) -> str:
    return f"---\nname: {slug}\ndescription: {json.dumps(description)}\n---\n\n{_provenance(rel)}{body}"


def _render_cursor_mdc(description: str, body: str, rel: str) -> str:
    return f'---\ndescription: {json.dumps(description)}\nglobs: ""\nalwaysApply: false\n---\n\n{_provenance(rel)}{body}'
```

3. Replace `install_agent(...)` body after the `if not force and skill_path.exists() and rule_path.exists():` early return with:

```python
    if skill_path.exists() and PROVENANCE_PREFIX not in skill_path.read_text(encoding="utf-8"):
        raise ValueError(
            f"Refusing to overwrite '{slug}': {skill_path} exists and is not an installed Agency agent "
            "(core skill or pre-3.3 install). Delete it manually if you really want to reinstall."
        )

    raw_text = fetcher(raw_url)
    description, body = parse_upstream_agent(raw_text)

    if force or not skill_path.exists():
        skill_path.parent.mkdir(parents=True, exist_ok=True)
        skill_path.write_text(_render_skill_md(slug, description, body, rel), encoding="utf-8")

    if force or not rule_path.exists():
        rule_path.parent.mkdir(parents=True, exist_ok=True)
        rule_path.write_text(_render_cursor_mdc(description, body, rel), encoding="utf-8")

    return {"slug": slug, "rel": rel, "status": "installed", "skill": str(skill_path), "rule": str(rule_path)}
```

- [ ] **Step 4: Run tests to verify all pass**

Run: `python -m pytest guides/scripts/test_install_agent.py -q`
Expected: `15 passed`.

- [ ] **Step 5: Fix `integrations/agency_agents.md` line 34**

Replace line 34 in `integrations/agency_agents.md`:

Old:
```markdown
   - Accepts `<category>/<slug>.md`, short IDs, GitHub blob URLs, or raw URLs.
```

New:
```markdown
   - Accepts `<category>/<slug>.md`, `<category>/<slug>` (without `.md`), GitHub blob/tree URLs, or raw URLs.
```

- [ ] **Step 6: Commit**

```bash
git add guides/scripts/install_agent.py guides/scripts/test_install_agent.py integrations/agency_agents.md
git commit -m "feat(workforce): add agency-agent provenance marker and core-skill overwrite guard"
```

---

### Task 3: Fix Stack Profiles and Custom Profile Schema (`profiles/`)

**Files:**
- Modify: `profiles/cli-system/profile.yaml`
- Modify: `profiles/gamedev/profile.yaml`
- Modify: `profiles/academic-research/profile.yaml`
- Modify: `profiles/README.md`

- [ ] **Step 1: Replace nonexistent `testing/testing-test-engineer.md` in `profiles/cli-system/profile.yaml`**

Replace the last `recommended_agents` entry in `profiles/cli-system/profile.yaml`:

Old:
```yaml
  - id: "testing/testing-test-engineer.md"
    name: "Test Engineer"
    source: "https://github.com/msitarzewski/agency-agents/blob/main/testing/testing-test-engineer.md"
    purpose: "CLI test suites, exit code assertions, and stdin/stdout snapshot testing."
```

New:
```yaml
  - id: "testing/testing-reality-checker.md"
    name: "Reality Checker"
    source: "https://github.com/msitarzewski/agency-agents/blob/main/testing/testing-reality-checker.md"
    purpose: "CLI verification, exit code assertions, edge-case testing, and regression auditing."
```

- [ ] **Step 2: Add Builder and QA roles to `profiles/gamedev/profile.yaml`**

Append these two entries to `recommended_agents` in `profiles/gamedev/profile.yaml` (right before `starter_systems:`):

```yaml
  - id: "game-development/unity/unity-architect.md"
    name: "Unity Architect"
    source: "https://github.com/msitarzewski/agency-agents/blob/main/game-development/unity/unity-architect.md"
    purpose: "Core engine architecture, scene/component systems, and gameplay code (swap for game-development/godot/godot-gameplay-scripter.md or game-development/unreal-engine/unreal-systems-engineer.md for Godot/Unreal)."
  - id: "testing/testing-reality-checker.md"
    name: "Reality Checker"
    source: "https://github.com/msitarzewski/agency-agents/blob/main/testing/testing-reality-checker.md"
    purpose: "Adversarial QA auditing, playtest regression checks, and boundary/invariant verification."
```

- [ ] **Step 3: Add QA/Auditor role to `profiles/academic-research/profile.yaml`**

Append this entry to `recommended_agents` in `profiles/academic-research/profile.yaml` (right before `starter_systems:`):

```yaml
  - id: "testing/testing-reality-checker.md"
    name: "Reality Checker"
    source: "https://github.com/msitarzewski/agency-agents/blob/main/testing/testing-reality-checker.md"
    purpose: "Claims auditing, reproducibility checks, and verification of citations and statistical outputs."
```

- [ ] **Step 4: Align `profiles/README.md` custom-profile schema example**

Replace lines 33-53 in `profiles/README.md`:

Old:
```yaml
recommended_agents:
  - role: "Role Title"
    purpose: "What this specialist owns"
```

New:
```yaml
recommended_agents:
  - id: "<category>/<agent>.md"
    name: "Display Name"
    source: "https://github.com/msitarzewski/agency-agents/blob/main/<category>/<agent>.md"
    purpose: "What this specialist owns"
```

- [ ] **Step 5: Verify every profile agent ID against the live upstream catalog**

Run:
```bash
python -c "import re, sys; from pathlib import Path; sys.path.insert(0, 'guides/scripts'); import install_agent; cat = set(install_agent.list_catalog()); ids = sorted({m for p in Path('profiles').glob('*/profile.yaml') for m in re.findall(r'id:\s*\"([^\"]+/[^\"]+)\"', p.read_text(encoding='utf-8'))}); missing = [i for i in ids if i not in cat]; print(f'checked {len(ids)} IDs, missing={missing}'); assert not missing, missing; print('ALL OK')"
```
Expected: `checked 24 IDs, missing=[]` and `ALL OK`.

- [ ] **Step 6: Commit**

```bash
git add profiles/
git commit -m "fix(profiles): fix nonexistent cli-system agent, add builder/QA roles, align schema docs"
```

---

### Task 4: Harden Kernel Protocols (`AGENTS.md` → Framework Version 3.3)

**Files:**
- Modify: `AGENTS.md`

- [ ] **Step 1: Bump `Framework Version` on line 3**

Old:
```markdown
> **Framework Version:** 3.2
```

New:
```markdown
> **Framework Version:** 3.3
```

- [ ] **Step 2: Update `## Multi-agent protocol` (execution checkpointing + owned `working_on`)**

Replace lines 143-150 in `AGENTS.md`:

Old:
```markdown
## Multi-agent protocol

1. `brain/` is the only shared handoff surface.
2. SHUTDOWN must set a self-contained `session_summary`.
3. Set `last_agent` and `last_ide` (use `cursor`, `antigravity`, or other host name as appropriate).
4. If `working_on` shows conflicting work, do not overlap without human confirmation.
5. Prefer short, atomic brain updates.
```

New:
```markdown
## Multi-agent protocol

1. `brain/` is the only shared handoff surface.
2. **Execution Checkpointing:** When execution begins on an approved plan or milestone, immediately set `active_plan` (if executing a plan file) and write an owned entry to `PROGRESS.working_on` formatted as `"<task> (owner: <agent>@<ide>, since: YYYY-MM-DD)"`, updating it as tasks complete so abrupt session termination preserves recovery state.
3. SHUTDOWN must set a self-contained `session_summary`.
4. Set `last_agent` and `last_ide` (use `cursor`, `antigravity`, `claude-code`, `claude-desktop`, or other host name as appropriate).
5. Before writing `working_on`, check existing entries. If `working_on` shows another owner/session in flight, confirm with the human before overlapping.
6. Prefer short, atomic brain updates.
```

- [ ] **Step 3: Update `## Commands` and `### Kickoff Smart Routing`**

Replace lines 178-203 in `AGENTS.md`:

Old:
```markdown
| Command | Protocol |
|---------|----------|
| `kickoff` | Run BOOT sequence → summarize project state → identify active milestone → **Hard Persona Gate (Pre-Planning):** read `60_AGENTS.md`, physically open and read each active agent's full definition file (`.cursor/rules/<agent>.mdc` or `.agents/skills/<agent>/SKILL.md`) **before** thinking or formulating the plan, cite 2-3 governing rules — do not guess agent rules from memory, check for domain gaps against active milestone, systems_in_scope, or user intent (if uncovered—e.g. security, stats, accessibility—query install_agent.py --list and ask approval before planning) → **Code Topology Hook (Optional):** if Graphify is available, verify graph freshness and query blast radius/callers → **Ponytail Restraint Filter:** evaluate the Ladder of Restraint (YAGNI, reuse, stdlib, 1-liner) to prune unnecessary code/features before proposing the plan → propose test-driven implementation plan → output Model & Session recommendation with copy-pasteable execution command blocks → wait for human approval |
| `shutdown` | Run full SHUTDOWN sequence with mandatory Sanity Gate |
| `doctor` | Run Diagnostic Checklist → auto-repair all fixable issues → output Brain Health Report table |
| `status` | Read `20_PROGRESS.yaml` + active milestone from `50_ROADMAP.md` → present concise summary. No code changes. |
| `batch` | Run Autonomous Batch protocol with `TARGET_SCOPE: AUTO_RECOMMENDED` unless user specifies scope (e.g. `batch M1.2, M1.3`) |
| `update` | Run Framework Update protocol: smart fetch upstream genOS (read-only) → verify if local installation is outdated (stop cleanly if up to date) → present Upgrade & Migration Plan (core files, obsolete v1/v2 prompts, root discovery, strict Brain/agent shields) and wait for human approval → apply updates and run Doctor |

If the message does not match a command, proceed with normal conversation while respecting AGENTS.md rules.

### Kickoff Smart Routing

The `kickoff` command automatically determines session type from brain state:

| Brain state | Agent behavior |
|-------------|---------------|
| `session_summary` exists + `working_on` has items | Resume: "You were mid-work on X. Here's where you left off." |
| `working_on` is empty + `current_milestone` is active | Fresh start: "Active milestone is Mx.y. Here's a plan." |
| Milestone just completed, next milestone exists | Advance: "Mx.y is done. Next up is Mx.z. Here's the plan." |
| User provided intent after `kickoff` | Scoped: Use user's directive as session goal, still validate against roadmap |
| `kickoff tooling` | Configure/refresh MCP servers from `profiles/<profile>/profile.yaml` (`recommended_mcps`) and offer approval-gated `--code-only` Graphify installation/graph build if an existing codebase lacks `graphify-out/graph.json` |
| `kickoff workforce` | Re-audit `00_PROJECT.md`, `20_PROGRESS.yaml`, `50_ROADMAP.md`, `30_DECISIONS.md`, and `brain/systems/*.md` (`integrations/agency_agents.md`) to add needed specialists or retire completed Milestone Agents |

If Graphify is unavailable or unconfigured, the agent silently skips the Code Topology Hook and falls back to standard file exploration tools.
```

New:
```markdown
| Command | Protocol |
|---------|----------|
| `kickoff` | Run BOOT sequence → check **Kickoff Smart Routing** first (if executing an already-approved plan via `kickoff execute the approved plan: <path>`, follow the **Execute** route directly without re-planning). Otherwise: summarize project state → identify active milestone → **Hard Persona Gate (Pre-Planning):** read `60_AGENTS.md`, physically open and read the full definition files (at repo root `.cursor/rules/<agent>.mdc` or `.agents/skills/<agent>/SKILL.md`) of active agents **relevant** to the active milestone, `systems_in_scope`, or user intent (always include `ponytail` and `verification-before-completion` for implementation work) **before** thinking or formulating the plan, cite 2-3 governing rules — do not guess agent rules from memory, check for domain gaps against active milestone, `systems_in_scope`, or user intent (if uncovered—e.g. security, stats, accessibility—query `install_agent.py --list` and ask approval before planning) → **Code Topology Hook (Optional):** if Graphify is available, verify graph freshness and query blast radius/callers → **Ponytail Restraint Filter:** evaluate the Ladder of Restraint (YAGNI, reuse, stdlib, 1-liner) to prune unnecessary code/features before proposing the plan → propose test-driven implementation plan → output Model & Session recommendation with copy-pasteable execution command blocks → wait for human approval |
| `shutdown` | Run full SHUTDOWN sequence with mandatory Sanity Gate (`python <genos>/guides/scripts/doctor.py <genos>/brain`) |
| `doctor` | Run `python <genos>/guides/scripts/doctor.py <genos>/brain` → apply Diagnostic Checklist auto-repairs → re-run `doctor.py` until exit 0 → output Brain Health Report table |
| `status` | Read `20_PROGRESS.yaml` + active milestone from `50_ROADMAP.md` → present concise summary. No code changes. |
| `batch` | Run `## Autonomous Batch Protocol` below with `TARGET_SCOPE: AUTO_RECOMMENDED` unless user specifies scope (e.g. `batch M1.2, M1.3`) |
| `update` | Run Framework Update protocol: smart fetch upstream genOS (read-only) → verify if local installation is outdated (stop cleanly if up to date) → present Upgrade & Migration Plan (core files, changelog summary, obsolete v1/v2 prompts, root discovery, strict Brain/agent shields) and wait for human approval → apply updates and run Doctor |

If the message does not match a command, proceed with normal conversation while respecting AGENTS.md rules.

### Kickoff Smart Routing

The `kickoff` command routes directly based on the command arguments and brain state:

| Condition | Route & Agent behavior |
|-----------|------------------------|
| `kickoff execute the approved plan: <path> [options]` | **Execute (No Re-Plan):** Run BOOT (including Git Reality Check), read `<path>`, checkpoint `active_plan: "<path>"` and the first open task into `PROGRESS.working_on`, then execute `<path>` immediately via `executing-plans` (or `subagent-driven-development` + specified tier routing) without re-planning or asking for plan approval again. |
| `active_plan` is set in PROGRESS (with unchecked `- [ ]` tasks) | **Resume Plan:** Inspect `active_plan`, reconcile unchecked tasks against `git log` / `git status`, report where execution left off, and ask to resume from the first unfinished task. |
| `session_summary` exists + `working_on` has items (no `active_plan`) | **Resume:** "You were mid-work on X. Here's where you left off." |
| `working_on` is empty + `current_milestone` is active | **Fresh start:** "Active milestone is Mx.y. Here's a plan." |
| User provided non-execute intent after `kickoff` | **Scoped:** Use user's directive as session goal, still validate against roadmap |
| `kickoff tooling` | Configure/refresh MCP servers from `profiles/<profile>/profile.yaml` (`recommended_mcps`) and offer approval-gated `--code-only` Graphify installation/graph build if an existing codebase lacks `graphify-out/graph.json` |
| `kickoff workforce` | Re-audit `00_PROJECT.md`, `20_PROGRESS.yaml`, `50_ROADMAP.md`, `30_DECISIONS.md`, and `brain/systems/*.md` (`integrations/agency_agents.md`) to add needed specialists or retire completed Milestone Agents |

If Graphify is unavailable or unconfigured, the agent silently skips the Code Topology Hook and falls back to standard file exploration tools.
```

- [ ] **Step 4: Update `## BOOT sequence`**

Replace lines 206-234 in `AGENTS.md`:

Old:
```markdown
## BOOT sequence

1. Read this file (`AGENTS.md`)
2. Read `brain/00_PROJECT.md`
   - VALIDATE: If Vision is `_TBD_`, activate Empty Brain Protocol and stop.
3. Read `brain/20_PROGRESS.yaml`
   - VALIDATE: File is parseable YAML. All required keys exist:
     `current_milestone`, `working_on`, `systems_in_scope`, `blocked`,
     `session_summary`, `last_agent`, `last_ide`, `known_issues`
   - VALIDATE: If any key is missing, add it with `null` and log a warning.
4. Read `brain/30_DECISIONS.md` — while the log is small, read **all** non-rejected entries (use Index; skip only clearly irrelevant rejected/superseded noise)
   - VALIDATE: Index table row count matches decision section count.
     If mismatched, log warning but continue (Doctor will repair).
5. Read `brain/50_ROADMAP.md` — Index always; then the section for `PROGRESS.current_milestone` (and its parent program milestone if needed for success criteria)
   - VALIDATE: `current_milestone` from PROGRESS points to a valid milestone ID.
   - VALIDATE: That milestone's status is `active` (not `done`/`cancelled`).
   - If pointer is invalid, log error and ask human which milestone is active.
6. Read `brain/60_AGENTS.md` if it exists, to understand the current approved AI workforce.
7. Read `brain/systems/README.md` (navigation only)
8. Read only `brain/systems/<Name>.md` (or within 1-level category subdirectories `brain/systems/**/<Name>.md`) listed in `systems_in_scope` (plus any system the task directly touches)
   - VALIDATE: Every entry in `systems_in_scope` has a corresponding file (searched recursively).
   - If a file is missing, remove the entry and log a warning.
9. Read `brain/40_BACKLOG.md` if ad-hoc queue context is needed
10. **System Initialization Protocol:** Detect whether `brain/systems/` contains only `README.md` and `SYSTEM.md`. If so, recognize that the project has not yet initialized its systems architecture. Read `00_PROJECT.md`, `50_ROADMAP.md`, and `30_DECISIONS.md`. Propose the initial set of project systems and wait for human approval. Upon approval, generate one system document per approved system using `SYSTEM.md`.
11. **Optional Integrations:** If the human requests an integration (e.g., AI workforce evaluation), read the relevant protocol in `integrations/` (using `guides/scripts/install_agent.py` for automated workforce installation upon explicit human approval) and execute it only *after* the roadmap is defined.
12. **If Empty Brain Protocol applies → stop inventing; ask human**
13. Plan against **ROADMAP completion criteria** for `current_milestone` (not chat)
14. Implement (only when intent and required facts exist)
```

New:
```markdown
## BOOT sequence

1. Read this file (`AGENTS.md`)
2. Read `brain/00_PROJECT.md`
   - VALIDATE: If Vision is `_TBD_`, activate Empty Brain Protocol and stop.
3. Read `brain/20_PROGRESS.yaml`
   - VALIDATE: File is parseable YAML. All required keys exist:
     `current_milestone`, `active_plan`, `working_on`, `systems_in_scope`, `blocked`,
     `session_summary`, `last_agent`, `last_ide`, `known_issues` (`current_scene` is optional for spatial/engine projects).
   - VALIDATE: `working_on`, `systems_in_scope`, `blocked`, and `known_issues` are arrays (`[]` when empty). If any scalar key is missing, add `null`; if an array key is missing, add `[]` and log a warning.
4. **Git Reality Check (when in a Git repo):** Run `git status --short` and `git log -n 5 --oneline`. If uncommitted edits or commits newer than `last_updated` exist, report them and reconcile with `working_on` / `active_plan` before proposing next steps.
5. Read `brain/30_DECISIONS.md` — while the log is small, read **all** non-rejected entries (use Index; skip only clearly irrelevant rejected/superseded noise)
   - VALIDATE: Index table row count matches decision section count.
     If mismatched, log warning but continue (Doctor will repair).
6. Read `brain/50_ROADMAP.md` — Index always; then the section for `PROGRESS.current_milestone` (and its parent program milestone if needed for completion criteria)
   - VALIDATE: `current_milestone` from PROGRESS points to a valid milestone ID.
   - VALIDATE: That milestone's status is `active` (not `done`/`cancelled`).
   - If pointer is invalid, log error and ask human which milestone is active.
7. Read `brain/60_AGENTS.md` if it exists, to understand the current approved AI workforce (agent files live under repository root `.agents/skills/` and `.cursor/rules/`).
8. Read `brain/systems/README.md` (navigation only)
9. Read only `brain/systems/<Name>.md` (or within 1-level category subdirectories `brain/systems/**/<Name>.md`) listed in `systems_in_scope` (plus any system the task directly touches)
   - VALIDATE: Every entry in `systems_in_scope` has a corresponding file (searched recursively).
   - If a file is missing, remove the entry and log a warning.
10. Read `brain/40_BACKLOG.md` if ad-hoc queue context is needed
11. **System Initialization Protocol:** Detect whether `brain/systems/` contains only `README.md` and `SYSTEM.md`. If so, recognize that the project has not yet initialized its systems architecture. Read `00_PROJECT.md`, `50_ROADMAP.md`, and `30_DECISIONS.md`. Propose the initial set of project systems and wait for human approval. Upon approval, generate one system document per approved system using `SYSTEM.md`.
12. **Optional Integrations:** If the human requests an integration (e.g., AI workforce evaluation), read the relevant protocol in `integrations/` (using `guides/scripts/install_agent.py` for automated workforce installation upon explicit human approval) and execute it only *after* the roadmap is defined.
13. **If Empty Brain Protocol applies → stop inventing; ask human**
14. Plan (or execute via Smart Routing) against **ROADMAP completion criteria** for `current_milestone` (not chat)
15. Implement (only when intent and required facts exist)
```

- [ ] **Step 5: Update `## SHUTDOWN sequence`, `## Doctor Protocol`, and add `## Autonomous Batch Protocol`**

Replace lines 248-336 in `AGENTS.md`:

Old:
```markdown
### Sanity Gate (Mandatory — Zero Tolerance)

Run every check. If ANY check fails, repair it before completing SHUTDOWN.

**YAML Integrity:**
- [ ] `20_PROGRESS.yaml` parses as valid YAML
- [ ] All required keys present: `current_milestone`, `working_on`, `systems_in_scope`, `blocked`, `session_summary`, `last_agent`, `last_ide`, `known_issues`
- [ ] No unquoted special characters (colons in values, brackets, etc.)
- [ ] `working_on` and `systems_in_scope` are arrays (not strings)

**Milestone Pointer Integrity:**
- [ ] `current_milestone` points to a valid ID in `50_ROADMAP.md`
- [ ] That milestone's status is `active` (not `done`, `planned`, or `cancelled`)
- [ ] If milestone was just completed: old milestone set to `done`, next milestone set to `active`, pointer updated

**Index Synchronization:**
- [ ] Every milestone section header in `50_ROADMAP.md` has a matching Index row
- [ ] Every Index row has a matching section header
- [ ] All statuses in Index match the status in the section body
- [ ] Every decision header in `30_DECISIONS.md` has a matching Index row
- [ ] All decision statuses in Index match their section body

**State Isolation (No Bleed):**
- [ ] `40_BACKLOG.md` has NO "Doing" column or in-progress markers
- [ ] `40_BACKLOG.md` has NO milestone deliverable duplicates
- [ ] `working_on` in PROGRESS contains ONLY open in-flight items for active milestone (cleared to `[]` when milestone is completed)
- [ ] No system outside `systems_in_scope` was modified

**System Scopes:**
- [ ] Every entry in `systems_in_scope` has a file in `brain/systems/` (flat or in a 1-level category subfolder)
- [ ] `brain/systems/README.md` has NO status column

**Cross-References:**
- [ ] All internal brain file links use `[[wikilink]]` syntax (not `[text](file)`)

### Post-Gate
6. Milestone completion vs pause:
   - If milestone was completed: clear `working_on: []` and update `current_milestone` pointer to next milestone.
   - If pausing mid-milestone: retain only open, in-flight tasks in `working_on` so the next session can resume.
7. Set `last_agent` and `last_ide` (use `cursor`, `antigravity`, or other host name as appropriate).
8. Write self-contained `session_summary`.
9. Brief human summary in chat; durable record is ROADMAP + PROGRESS + Backlog + Decisions.

When advancing milestones: set the finished milestone to `done` in ROADMAP, set the next to `active`, and point `PROGRESS.current_milestone` at the new ID.

If PROJECT intent must change, ask the human first. If a new **program-level** roadmap phase needs invented scope, ask the human first (do not fill `_TBD_` stubs).

---

## Doctor Protocol

Run when the user issues the `doctor` command. Perform a comprehensive inspection of all Project Brain files.

### Diagnostic Checklist

1. **YAML Validity (`brain/20_PROGRESS.yaml`):** Verify valid YAML. Confirm all required keys exist. Confirm `working_on` is either `null` or an array. Confirm `systems_in_scope` is an array.
2. **Milestone Pointer Integrity:** Check `current_milestone` points to an actual milestone ID in `50_ROADMAP.md`. Confirm that milestone's status is `active`.
3. **Index Synchronization:** Verify every milestone in `50_ROADMAP.md` has an Index row with matching status. Verify every decision in `30_DECISIONS.md` has an Index row with matching status.
4. **State Isolation:** Confirm `40_BACKLOG.md` has no "Doing" column, no in-progress markers, and no milestone deliverable duplicates. Confirm `00_PROJECT.md` is not empty (unless uninitialized).
5. **System Scopes:** Confirm every entry in `systems_in_scope` has a matching file in `brain/systems/` (flat or in a 1-level category subfolder). Confirm `brain/systems/README.md` has no status column.
6. **Obsidian Compatibility:** Verify all internal brain file cross-references use `[[wikilink]]` syntax.

### Auto-Repair Actions

| Check failure | Repair |
|---------------|--------|
| Missing YAML keys | Add key with `null` default |
| Invalid milestone pointer | Ask human (cannot guess) |
| Index/section desync | Rebuild Index from section headers |
| State bleed (Doing in Backlog) | Remove the invalid column/markers |
| Missing system file for scope entry | Remove from `systems_in_scope` |
| Standard markdown links in brain | Convert to `[[wikilink]]` |
| Stale `working_on` from completed milestone | Clear to `[]` |

### Output

After diagnostics and repairs, output the Brain Health Report:

| Component | Status | Details |
|:---|:---:|:---|
| `00_PROJECT.md` | [✅ / ⚠️ / ❌] | [Status description] |
| `20_PROGRESS.yaml` | [✅ / ⚠️ / ❌] | [YAML validity & current milestone ID] |
| `30_DECISIONS.md` | [✅ / ⚠️ / ❌] | [Decisions count & index sync status] |
| `40_BACKLOG.md` | [✅ / ⚠️ / ❌] | [Queue health & leakage check] |
| `50_ROADMAP.md` | [✅ / ⚠️ / ❌] | [Milestones count & active milestone status] |
| `brain/systems/` | [✅ / ⚠️ / ❌] | [Systems count & scope verification] |
| Obsidian Links | [✅ / ⚠️ / ❌] | [Standard links found & auto-healed count] |
```

New:
```markdown
### Sanity Gate (Mandatory — Zero Tolerance)

First run the deterministic validator from the repo root:
`python <genos>/guides/scripts/doctor.py <genos>/brain` (must exit `0`).
If ANY check fails, repair it before completing SHUTDOWN and re-run `doctor.py`.

**YAML Integrity:**
- [ ] `20_PROGRESS.yaml` parses as valid YAML
- [ ] All required keys present: `current_milestone`, `active_plan`, `working_on`, `systems_in_scope`, `blocked`, `session_summary`, `last_agent`, `last_ide`, `known_issues`
- [ ] No unquoted special characters (colons in values, brackets, etc.)
- [ ] `working_on`, `systems_in_scope`, `blocked`, and `known_issues` are arrays (`[]` when empty)

**Milestone Pointer Integrity:**
- [ ] `current_milestone` points to a valid ID in `50_ROADMAP.md`
- [ ] That milestone's status is `active` (not `done`, `planned`, or `cancelled`)
- [ ] If milestone was just completed: old milestone set to `done`, next milestone set to `active`, pointer updated

**Index Synchronization:**
- [ ] Every milestone section header in `50_ROADMAP.md` has a matching Index row
- [ ] Every Index row has a matching section header
- [ ] All statuses in Index match the status in the section body
- [ ] Every decision header in `30_DECISIONS.md` has a matching Index row
- [ ] All decision statuses in Index match their section body

**State Isolation (No Bleed):**
- [ ] `40_BACKLOG.md` has NO "Doing" column or in-progress markers
- [ ] `40_BACKLOG.md` has NO milestone deliverable duplicates
- [ ] `working_on` in PROGRESS contains ONLY open in-flight items for active milestone (cleared to `[]` when milestone is completed)
- [ ] No system outside `systems_in_scope` was modified

**System Scopes:**
- [ ] Every entry in `systems_in_scope` has a file in `brain/systems/` (flat or in a 1-level category subfolder)
- [ ] `brain/systems/README.md` has NO status column

**Cross-References:**
- [ ] All internal brain file links use `[[wikilink]]` syntax (not `[text](file)`) and decision links use `[[30_DECISIONS|DEC-XXX]]` (no bare `[[DEC-XXX]]` phantom nodes)

### Post-Gate
6. Milestone completion vs pause:
   - If milestone (or active plan) was completed: clear `working_on: []` and `active_plan: null`; if milestone is done, update `current_milestone` pointer to next milestone.
   - If pausing mid-milestone: retain `active_plan` and only open, in-flight tasks in `working_on` so the next session can resume.
7. Set `last_agent` and `last_ide` (use `cursor`, `antigravity`, `claude-code`, `claude-desktop`, or other host name as appropriate).
8. Write self-contained `session_summary`.
9. Brief human summary in chat; durable record is ROADMAP + PROGRESS + Backlog + Decisions.

When advancing milestones: set the finished milestone to `done` in ROADMAP, set the next to `active`, and point `PROGRESS.current_milestone` at the new ID.

If PROJECT intent must change, ask the human first. If a new **program-level** roadmap phase needs invented scope, ask the human first (do not fill `_TBD_` stubs).

---

## Doctor Protocol

Run when the user issues the `doctor` command. First execute `python <genos>/guides/scripts/doctor.py <genos>/brain` (use `--template` when checking `templates/brain`).

### Diagnostic Checklist

1. **YAML Validity (`brain/20_PROGRESS.yaml`):** Verify valid YAML. Confirm all required keys exist (`current_milestone`, `active_plan`, `working_on`, `systems_in_scope`, `blocked`, `session_summary`, `last_agent`, `last_ide`, `known_issues`). Confirm `working_on`, `systems_in_scope`, `blocked`, and `known_issues` are arrays (`[]` when empty — never `null`).
2. **Milestone Pointer Integrity:** Check `current_milestone` points to an actual milestone ID in `50_ROADMAP.md`. Confirm that milestone's status is `active`. Confirm active/planned milestones have `- **Completion criteria:**`.
3. **Index Synchronization:** Verify every milestone in `50_ROADMAP.md` has an Index row with matching status. Verify every decision in `30_DECISIONS.md` has an Index row with matching status.
4. **State Isolation:** Confirm `40_BACKLOG.md` has no "Doing" column, no in-progress markers, and no milestone deliverable duplicates. Confirm `00_PROJECT.md` is not empty (unless uninitialized).
5. **System Scopes:** Confirm every entry in `systems_in_scope` has a matching file in `brain/systems/` (flat or in a 1-level category subfolder). Confirm `brain/systems/README.md` has no status column.
6. **Obsidian Compatibility:** Verify all internal brain file cross-references use `[[wikilink]]` syntax and decision references use `[[30_DECISIONS|DEC-XXX]]` (no bare `[[DEC-XXX]]`).
7. **Workforce Roster Integrity:** Confirm every active agent in `60_AGENTS.md` (`Core Agents`, `Milestone Agents`, `Optional Specialists`) has `.agents/skills/<name>/SKILL.md` or `.cursor/rules/<name>.mdc` at repo root.

### Auto-Repair Actions

| Check failure | Repair |
|---------------|--------|
| Missing YAML keys | Add scalar keys as `null`; list keys as `[]` |
| Missing `60_AGENTS.md` (v2 migration) | Copy `templates/brain/60_AGENTS.md` into `brain/` |
| Invalid milestone pointer | Ask human (cannot guess) |
| Index/section desync | Rebuild Index from section headers |
| State bleed (Doing in Backlog) | Remove the invalid column/markers |
| Missing system file for scope entry | Remove from `systems_in_scope` |
| Standard markdown links or bare `[[DEC-XXX]]` | Convert to `[[wikilink]]` / `[[30_DECISIONS|DEC-XXX]]` |
| Missing agent definition on disk | Ask human to install (`install_agent.py`) or remove from `60_AGENTS.md` |
| Stale `working_on` / `active_plan` from completed milestone | Clear to `[]` / `null` |

### Output

After diagnostics and repairs, re-run `doctor.py` to confirm exit code `0`, then output the Brain Health Report:

| Component | Status | Details |
|:---|:---:|:---|
| `00_PROJECT.md` | [✅ / ⚠️ / ❌] | [Status description] |
| `20_PROGRESS.yaml` | [✅ / ⚠️ / ❌] | [YAML validity & current milestone ID] |
| `30_DECISIONS.md` | [✅ / ⚠️ / ❌] | [Decisions count & index sync status] |
| `40_BACKLOG.md` | [✅ / ⚠️ / ❌] | [Queue health & leakage check] |
| `50_ROADMAP.md` | [✅ / ⚠️ / ❌] | [Milestones count & active milestone status] |
| `brain/systems/` | [✅ / ⚠️ / ❌] | [Systems count & scope verification] |
| `60_AGENTS.md` | [✅ / ⚠️ / ❌] | [Roster files verified on disk] |
| Obsidian Links | [✅ / ⚠️ / ❌] | [Standard/bare links found & auto-healed count] |

---

## Autonomous Batch Protocol

Run when the user issues `batch` (`TARGET_SCOPE: AUTO_RECOMMENDED` unless explicit IDs or `ACTIVE_MILESTONE` are given, e.g., `batch M1.2, M1.3`).

### Phase 0: Pre-flight Workforce Gate
1. Read `brain/60_AGENTS.md`.
2. Confirm both a **Builder** role/discipline (e.g., `unity-architect`, `backend-architect`, `test-driven-development`) and a **QA/Auditor** role (e.g., `testing-reality-checker`, `engineering-code-reviewer`, `requesting-code-review`) are registered and present on disk.
3. **HALT if missing:** Do NOT modify code. Inspect the active profile in `profiles/` and output the missing role plus the exact `python <genos>/guides/scripts/install_agent.py <category>/<agent>.md` command for human approval.

### Phase 1: Scope & Clean-Tree Check
1. Resolve `TARGET_SCOPE`:
   - **Explicit IDs (`[ID_1, ID_2, ...]`):** Verify each ID exists in `50_ROADMAP.md` or `40_BACKLOG.md` (`TASK-XXX`).
   - **`ACTIVE_MILESTONE`:** Execute deliverables of `PROGRESS.current_milestone` from `50_ROADMAP.md`.
   - **`AUTO_RECOMMENDED`:** Cluster **2 to 4 cohesive tasks** from the active milestone deliverables and `40_BACKLOG.md` **## Todo only** (never pull from `Icebox`).
2. Verify `git status --short` is clean before starting; present the batch order and checkpoint the first task into `PROGRESS.working_on`.

### Phase 2: Dual-Persona Loop (Per Task)
1. **Builder:** Physically read the Builder skill/rule file and in-scope `brain/systems/<Name>.md`, implement with TDD, and run build/tests.
2. **QA Auditor:** Physically read the QA/Auditor skill/rule file, verify acceptance criteria, boundary checks, invariants, and test output.
3. **Self-Healing Budget (Max 2 Retries):** Fix up to 2 failures; if still failing, write `blocked` in `20_PROGRESS.yaml`, commit/stash safely or report dirty state, and **halt immediately**.
4. **Atomic Commit:** Commit each verified task (`git commit`) before starting the next task.

### Phase 3: Atomic Brain Persistence & Auto-Advance
1. After each verified task: update `brain/systems/*.md` (only if design/status changed), update `40_BACKLOG.md` (`Todo` → `Done` for backlog items) or `50_ROADMAP.md`, update `20_PROGRESS.yaml`, and run `python <genos>/guides/scripts/doctor.py <genos>/brain`.
2. Advance immediately to the next task without pausing for confirmation unless a **Halting Valve** triggers: (a) failure after 2 retries, (b) scope/architecture change needing a new `DEC-XXX`, or (c) missing external dependency/credentials.
3. When all tasks in the batch finish, output the **Batch Completion Summary** table and yield to the human.
```

- [ ] **Step 6: Update `## Framework Update Protocol` (lines 338-361 in original file)**

Replace the `## Framework Update Protocol` section:

Old:
```markdown
## Framework Update Protocol

Run when the user issues the `update` command, pastes `guides/prompts/update.md`, or uses `@update.md`. Safely verifies drift, plans the upgrade, waits for human approval, and upgrades legacy `v1`/`v2` or outdated `v3` installs with zero data loss in the Project Brain.

### Upgrade Phases
1. **Fetch Upstream (Read-Only):**
   - Check if git remote `upstream` or `origin` tracks `verdenef/genOS`. If yes, fetch `main`.
   - Otherwise, download `https://github.com/verdenef/genOS/archive/refs/heads/main.zip` into a temporary `_genOS_Update/` directory and unpack it (or inspect a human-specified local `genOS` source). Do **not** modify target files yet.
2. **Verify Drift & Detect Generation:**
   - Compare local core files (`AGENTS.md`, `CLAUDE.md` at repo root, `guides/guide.md`, `guides/scripts/install_agent.py`, canonical prompts in `guides/prompts/`, standard `profiles/`, core `.agents/skills/` and `.cursor/rules/`) against upstream, excluding `brain/`.
   - Detect legacy markers (`v1`/`v2`): missing `> **Framework Version:**` or `## Commands` in `AGENTS.md`, obsolete prompt files (`setup-04-framework-upgrade.md`, `setup-tooling.md`, `setup-workforce.md`, `setup-obsidian-migration.md`, `workflow-01-kickoff.md`, `workflow-02-shutdown.md`, `workflow-03-resume-session.md`, `workflow-doctor.md`, `workflow-autonomous-batch.md`), missing repo-root `CLAUDE.md`/`.agents/`/`.cursor/`, or legacy `brain/` formatting (`Status` column in `systems/README.md`, missing keys in `20_PROGRESS.yaml`).
   - Check whether the repository contains an existing coding codebase (skip only blank greenfield or pure non-coding/prose repos; hybrid code + manuscript repos qualify) that lacks `graphify` CLI or `graphify-out/graph.json`.
   - **Short-circuit if current:** If all core files and repo-root discovery files match upstream and no obsolete prompts remain, delete `_genOS_Update/`. If an existing coding codebase lacks `graphify-out/graph.json`, report `genOS is already up to date (v3.2). No changes made. (Tip: existing codebase detected without Graphify — run kickoff tooling to configure local --code-only code topology.)`; otherwise report `genOS is already up to date (v3.2). No changes made.`, and **stop**.
3. **Propose Upgrade Plan & Wait for Approval:**
   - Output a concise Upgrade & Migration Plan showing: detected state → target (`e.g., Legacy v1 → v3.2`), files to add/update (including repo-root `CLAUDE.md`, core `.agents/skills/`, and core `.cursor/rules/` when `genOS/` is nested), obsolete v1/v2 prompts to remove, the **Strict Shield List** below, and any non-destructive Doctor schema repairs needed after sync.
   - When an upgrade is required and an existing coding codebase lacks Graphify, include an approval-gated **Recommended Graphify Setup** section in the plan (`uv tool install "graphifyy[mcp]"`, `.graphifyignore` excluding any manuscript/prose paths like `paper/`, `manuscript/`, `*.tex`, `*.bib`, `*.docx`, `.gitignore` `graphify-out/`, `graphify extract . --code-only`, and MCP registration via `profiles/templates/mcp-graphify.json`).
   - **STOP and wait for explicit human approval** before writing any files.
4. **Strict Shielding & Apply Approved Upgrade:**
   - **NEVER** overwrite, modify, or delete `brain/` during file sync (`00_PROJECT.md`, `20_PROGRESS.yaml`, `30_DECISIONS.md`, `40_BACKLOG.md`, `50_ROADMAP.md`, `60_AGENTS.md`, `brain/systems/*.md`).
   - **NEVER** delete `sidecar .gitignore` (`genOS/.gitignore`), `.obsidian/`, custom profiles in `profiles/`, project-installed Agency Agents in `.agents/skills/` or `.cursor/rules/`, or user source code.
   - Update `AGENTS.md`, `guides/` (`guide.md`, canonical prompts, `guides/scripts/install_agent.py`), standard `profiles/`, repo-root `CLAUDE.md`, and ONLY core genOS skills/rules (`genos*`, `ponytail`, `graphify`, Superpowers). Remove approved obsolete v1/v2 prompts and delete `_genOS_Update/`. If the human explicitly approved the recommended Graphify setup, run it alongside core updates (preserving local `--code-only` constraints and never writing graph artifacts to `brain/`).
5. **Post-Upgrade Doctor & Proof:**
   - Read the **newly updated `AGENTS.md`**, run the Doctor Protocol to verify and non-destructively migrate any legacy v1/v2 `brain/` schema gaps, confirm project-installed Agency Agents and Brain history are intact, and output the Upgrade Summary table (including Graphify readiness status: `Configured`, `Skipped`, or `Tip`).
```

New:
```markdown
## Framework Update Protocol

Run when the user issues the `update` command, pastes `guides/prompts/update.md`, or uses `@update.md`. Safely verifies drift, plans the upgrade, waits for human approval, and upgrades legacy `v1`/`v2` or outdated `v3` installs with zero data loss in the Project Brain.

### Upgrade Phases
1. **Fetch Upstream (Read-Only):**
   - Check if git remote `upstream` or `origin` tracks `verdenef/genOS`. If yes, `git fetch <remote> main` — **never `git merge` upstream `main`** (merging would pull genOS's own self-hosted `brain/` and `docs/`).
   - Otherwise, download `https://github.com/verdenef/genOS/archive/refs/heads/main.zip` into a temporary `_genOS_Update/` directory and unpack it (or inspect a human-specified local `genOS` source). Do **not** modify target files yet.
2. **Verify Drift & Detect Generation:**
   - Read `<upstream>/AGENTS.md` `> **Framework Version:**` as `<target-version>`.
   - Compare local core files (`AGENTS.md`, `CHANGELOG.md`, `CLAUDE.md` and sidecar root `AGENTS.md` pointer if nested, `guides/guide.md`, `guides/scripts/`, canonical prompts in `guides/prompts/`, `templates/`, `integrations/`, `profiles/README.md` + `profiles/templates/` + **only standard `profiles/<name>/` directories that still exist locally** so profiles pruned in Day 0 setup are never re-added, and core `.agents/skills/` + `.cursor/rules/`) against upstream, excluding `brain/`.
   - Detect legacy markers (`v1`/`v2`): missing `> **Framework Version:**` or `## Commands` in `AGENTS.md`, obsolete prompt files (`setup-04-framework-upgrade.md`, `setup-tooling.md`, `setup-workforce.md`, `setup-obsidian-migration.md`, `workflow-01-kickoff.md`, `workflow-02-shutdown.md`, `workflow-03-resume-session.md`, `workflow-doctor.md`, `workflow-autonomous-batch.md`), missing repo-root `CLAUDE.md`/`.agents/`/`.cursor/` (or root `AGENTS.md` pointer when nested), or legacy `brain/` formatting (`Status` column in `systems/README.md`, missing keys in `20_PROGRESS.yaml`, missing `60_AGENTS.md`).
   - Check whether the repository contains an existing coding codebase (skip only blank greenfield or pure non-coding/prose repos; hybrid code + manuscript repos qualify) that lacks `graphify` CLI or `graphify-out/graph.json`.
   - **Short-circuit if current:** If all checked core files and repo-root discovery files match upstream and no obsolete prompts remain, delete `_genOS_Update/`. If an existing coding codebase lacks `graphify-out/graph.json`, report `✅ genOS is already up to date (v<target-version>). No changes made. (Tip: existing codebase detected without Graphify — run kickoff tooling to configure local --code-only code topology.)`; otherwise report `✅ genOS is already up to date (v<target-version>). No changes made.`, and **stop**.
3. **Propose Upgrade Plan & Wait for Approval:**
   - Output a concise Upgrade & Migration Plan showing: detected state → target (`e.g., Legacy v1 → v<target-version>`), relevant `CHANGELOG.md` entries between local and `<target-version>`, files to add/update (including repo-root `CLAUDE.md`, sidecar root `AGENTS.md` pointer, core `.agents/skills/`, and core `.cursor/rules/` when `genOS/` is nested), obsolete v1/v2 prompts to remove, the **Strict Shield List** below, and any non-destructive Doctor schema repairs needed after sync. If `AGENTS.md` has local edits not in upstream, show the diff before overwriting.
   - When an upgrade is required and an existing coding codebase lacks Graphify, include an approval-gated **Recommended Graphify Setup** section in the plan (`uv tool install "graphifyy[mcp]"`, `.graphifyignore` excluding any manuscript/prose paths like `paper/`, `manuscript/`, `*.tex`, `*.bib`, `*.docx`, `.gitignore` `graphify-out/`, `graphify extract . --code-only`, and MCP registration via `profiles/templates/mcp-graphify.json`).
   - **STOP and wait for explicit human approval** before writing any files.
4. **Strict Shielding & Apply Approved Upgrade:**
   - **NEVER** overwrite, modify, or delete `brain/` during file sync (`00_PROJECT.md`, `20_PROGRESS.yaml`, `30_DECISIONS.md`, `40_BACKLOG.md`, `50_ROADMAP.md`, `60_AGENTS.md`, `brain/systems/*.md`).
   - **NEVER** delete `sidecar .gitignore` (`genOS/.gitignore`), `.obsidian/`, custom profiles in `profiles/`, project-installed Agency Agents in `.agents/skills/` or `.cursor/rules/` (identifiable by `<!-- genos:agency-agent` provenance), or user source code.
   - Apply core updates via path-scoped `git checkout <remote>/main -- <core paths>` (if tracking git) or selective copy from `_genOS_Update/`: update `AGENTS.md`, `CHANGELOG.md`, `guides/`, `templates/`, `integrations/`, existing standard `profiles/`, repo-root `CLAUDE.md` (+ root `AGENTS.md` pointer if nested), and ONLY core genOS skills/rules (`genos*`, `ponytail`, `graphify`, Superpowers). Remove approved obsolete v1/v2 prompts and delete `_genOS_Update/`. If the human explicitly approved the recommended Graphify setup, run it alongside core updates (preserving local `--code-only` constraints and never writing graph artifacts to `brain/`).
5. **Post-Upgrade Doctor & Proof:**
   - Read the **newly updated `AGENTS.md`**, run `python <genos>/guides/scripts/doctor.py <genos>/brain`, apply non-destructive Doctor repairs for any legacy v1/v2 `brain/` schema gaps (including copying `templates/brain/60_AGENTS.md` if missing), confirm project-installed Agency Agents and Brain history are intact, and output the Upgrade Summary table (including Graphify readiness status: `Configured`, `Skipped`, or `Tip`).
```

- [ ] **Step 7: Update `## Model & Session Guidance` table, `## Bootstrapping`, and `## Location-Agnostic Pathing`**

Replace the `### Platform Mapping` table (lines 373-383 in original `AGENTS.md`):

Old:
```markdown
### Platform Mapping

| Workflow | Tier | Claude Desktop / Code | Antigravity / Gemini | Cursor / OpenAI | Session Strategy |
|:---|:---:|---|---|---|---|
| `kickoff` (planning) | **Flagship** | `Claude Opus` or `Sonnet (Thinking: High)` | `Gemini Pro (Thinking: High)` | `Sonnet (Reasoning: High)` or `o3/o1` | **New session** always |
| `batch` / Complex build | **Flagship** | `Claude Opus (Thinking: High)` | `Gemini Pro (Thinking: High)` | `Sonnet (High)` or `o3-mini (High)` | **New session** always |
| Implementation / tweaks | **Balanced** | `Claude Sonnet (Thinking: Low/Mid)` | `Gemini Flash (Thinking: Low)` | `Claude Sonnet` | Continue if context clean |
| `shutdown` | **Fast** | `Claude Haiku` | `Gemini Flash` | `Claude Haiku` / `GPT-4o-mini` | Continue current session |
| `doctor` | **Fast** | `Claude Haiku` | `Gemini Flash` | `Claude Haiku` | **New session** if prior was long |
| `status` | **Fast** | Lowest available model | Lowest available model | Lowest available model | Either — minimal tokens |
```

New:
```markdown
### Platform Mapping

| Workflow | Tier | Claude Desktop / Code | Antigravity / Gemini | Cursor / OpenAI | Session Strategy |
|:---|:---:|---|---|---|---|
| `kickoff` (planning) | **Flagship** | Flagship Opus / Sonnet (Thinking: High) | Flagship Pro (Thinking: High) | Flagship reasoning tier (High) | **New session** always |
| `batch` / Complex build | **Flagship** | Flagship Opus (Thinking: High) | Flagship Pro (Thinking: High) | Flagship reasoning tier (High) | **New session** always |
| Implementation / tweaks | **Balanced** | Balanced Sonnet (Thinking: Low/Mid) | Balanced Flash (Thinking: Low) | Balanced coding tier | Continue if context clean |
| `shutdown` | **Fast** | Fast Haiku tier | Fast Flash tier | Fast lightweight tier | Continue current session |
| `doctor` | **Fast** | Fast Haiku tier | Fast Flash tier | Fast lightweight tier | **New session** if prior was long |
| `status` | **Fast** | Lowest available model | Lowest available model | Lowest available model | Either — minimal tokens |
```

And replace `## Bootstrapping` + `## Location-Agnostic Pathing` (lines 421-458 in original `AGENTS.md`):

Old:
```markdown
## Bootstrapping

genOS commands require the agent to know this kernel exists. How this happens depends on the tool.

### Tier 1: Auto-Load (Zero Setup)

IDEs that automatically inject repo-root rules into every session.

| Tool | Mechanism | User action per session |
|------|-----------|----------------------|
| Antigravity | `AGENTS.md` auto-loaded as `<RULE>` | Type `kickoff` |
| Cursor | `.cursor/rules/genos.mdc` with `alwaysApply: true` | Type `kickoff` |
| Claude Code | `CLAUDE.md` references `AGENTS.md` | Type `kickoff` |
| Codex | `AGENTS.md` auto-detected at repo root | Type `kickoff` |

### Tier 2: File Access, No Auto-Load

Tools that can read files but don't auto-inject rules.

| Tool | One-time setup | User action per session |
|------|---------------|----------------------|
| Claude Desktop (with filesystem MCP) | Add `AGENTS.md` as Project Knowledge | Type `kickoff` |
| Grok Bot (with file tools) | Pin `AGENTS.md` path in system prompt | Type `kickoff` |

If no Project/pin support: type `Read AGENTS.md and kickoff`.

### Tier 3: No File Access

Plain web chats without filesystem access cannot read or write brain files. genOS requires filesystem access.

---

## Location-Agnostic Pathing

- genOS may be installed at the repository root or inside a subdirectory (e.g., `genOS/`).
- **CRITICAL:** All file paths mentioned in this kernel (e.g., `brain/00_PROJECT.md`) are relative to the directory containing this `AGENTS.md` file, *not* the repository root.
- Do not store project truth in IDE-local memory or chat.
```

New:
```markdown
## Bootstrapping

genOS commands require the agent to know this kernel exists. How this happens depends on the tool.

### Tier 1: Auto-Load (Zero Setup)

IDEs that automatically inject repo-root rules into every session. When genOS lives in a subdirectory (e.g., `genOS/`), Day 0 setup places thin root pointers (`AGENTS.md`, `CLAUDE.md`, `.cursor/rules/genos.mdc`) at the repository root pointing to `genOS/AGENTS.md`.

| Tool | Mechanism | User action per session |
|------|-----------|----------------------|
| Antigravity | Root `AGENTS.md` auto-loaded as `<RULE>` | Type `kickoff` |
| Cursor | Root `.cursor/rules/genos.mdc` (`alwaysApply: true`) | Type `kickoff` |
| Claude Code | Root `CLAUDE.md` references `AGENTS.md` (or `genOS/AGENTS.md`) | Type `kickoff` |
| Codex | Root `AGENTS.md` auto-detected at repo root | Type `kickoff` |

### Tier 2: File Access, No Auto-Load

Tools that can read files but don't auto-inject rules.

| Tool | One-time setup | User action per session |
|------|---------------|----------------------|
| Claude Desktop (with filesystem MCP) | Add `AGENTS.md` (or `genOS/AGENTS.md`) as Project Knowledge | Type `kickoff` |
| Grok Bot (with file tools) | Pin `AGENTS.md` path in system prompt | Type `kickoff` |

If no Project/pin support: type `Read AGENTS.md and kickoff` (or `Read genOS/AGENTS.md and kickoff` for sidecar installs).

### Tier 3: No File Access

Plain web chats without filesystem access cannot read or write brain files. genOS requires filesystem access.

---

## Location-Agnostic Pathing

- genOS may be installed at the repository root or inside a subdirectory (e.g., `genOS/`).
- **Kernel & Brain paths** (`brain/`, `guides/`, `profiles/`, `templates/`, `integrations/`): always relative to the directory containing the full `AGENTS.md` kernel (`<genos>/`).
- **IDE Discovery paths** (`.agents/skills/`, `.cursor/rules/`, root `CLAUDE.md`, and root `AGENTS.md` pointer): always live at the **repository root** (parent of `genOS/` in sidecar layout) so IDEs discover them automatically.
- Do not store project truth in IDE-local memory or chat.
```

- [ ] **Step 8: Verify `AGENTS.md` invariants and commit**

Run:
```bash
python -c "from pathlib import Path; t = Path('AGENTS.md').read_text(encoding='utf-8'); assert 'Framework Version:** 3.3' in t; assert '## Autonomous Batch Protocol' in t; assert 'doctor.py' in t; assert 'kickoff execute the approved plan:' in t; assert 'v3.2' not in t; assert 'o3-mini' not in t; assert 'either null or an array' not in t; print('AGENTS.md OK')"
```
Expected: `AGENTS.md OK`.

```bash
git add AGENTS.md
git commit -m "feat(kernel): harden workflows, add execute/batch protocols and v3.3 versioning"
```

---

### Task 5: Align Sidecar Gitignore, Prompts, Cursor Rules, Docs, and Add `CHANGELOG.md`

**Files:**
- Create: `CHANGELOG.md`
- Modify: `templates/sidecar.gitignore`
- Modify: `.cursor/rules/genos.mdc`
- Modify: `guides/prompts/workflow-shutdown.md`
- Modify: `guides/prompts/workflow-kickoff.md`
- Modify: `guides/prompts/workflow-batch.md`
- Modify: `guides/prompts/setup-init.md`
- Modify: `guides/prompts/update.md`
- Modify: `README.md`
- Modify: `guides/guide.md`

- [ ] **Step 1: Create `CHANGELOG.md`**

Create `CHANGELOG.md` at repository root with exact contents:

```markdown
# genOS Changelog

## 3.3 (2026-12-12)
- **Execution Checkpointing & Git Reality Check:** Added `active_plan` (`schema_version: 3`) and owned `working_on` checkpointing on execution start; BOOT now runs `git status --short` and `git log -n 5 --oneline` to catch work done outside SHUTDOWN.
- **Kickoff Execute Route & Scoped Persona Gate:** Added explicit `Execute` routing in `AGENTS.md` so `kickoff execute the approved plan: <path>` starts execution directly without re-planning; scoped Hard Persona Gate reads to relevant milestone agents.
- **Kernel-Owned Batch & Mid-Milestone Shutdown:** Moved the 5-phase Autonomous Batch Protocol directly into `AGENTS.md`, fixed `AUTO_RECOMMENDED` to pull from `Todo` (never `Icebox`), wired `install_agent.py` into Phase 0, and fixed `guides/prompts/workflow-shutdown.md` so mid-milestone pauses no longer close active milestones.
- **Deterministic Brain Validator (`guides/scripts/doctor.py`):** Added zero-dependency stdlib validator (`--template`, `--repo-root`) covering YAML validity, milestone/decision index sync, link checks (`[[30_DECISIONS|DEC-XXX]]`), and roster verification; wired into Doctor and SHUTDOWN Sanity Gate.
- **Sidecar Runtime Tracking (DEC-014):** Updated `templates/sidecar.gitignore` so fresh clones retain `genOS/AGENTS.md` and runtime files (`guides/`, `integrations/`, `profiles/`, `CHANGELOG.md`, `LICENSE`, `THIRD_PARTY_NOTICES.md`) while keeping `templates/` and `README.md` ignored; added root `AGENTS.md` pointer guidance for Antigravity/Codex.
- **Updater & Profile Fixes:** Scoped git updates to core paths (never `git merge` upstream `brain/`), preserved Day 0 pruned profiles, added `<!-- genos:agency-agent` provenance markers and core-skill overwrite protection in `install_agent.py`, and fixed invalid/missing profile agents.

## 3.2 (2026-11-17)
- Added Critical Evaluation of Human Proposals (anti-sycophancy rule, DEC-013).
- Mandated single `(Recommended)` execution command designation and ephemeral scratch isolation (DEC-012).
- Added downstream sidecar git isolation template (`templates/sidecar.gitignore`, DEC-011).
- Added codebase-aware Graphify onboarding, `kickoff workforce`/`tooling`, and automatic Workforce Gap Check (DEC-009, DEC-010).
- Added verify-first & plan-gated `update` protocol (`guides/prompts/update.md`, DEC-008).

## 3.1 (2026-11-10)
- Added zero-dependency Agency Agents installer (`guides/scripts/install_agent.py`, DEC-007) and Graphify AST topology hook (DEC-006).
- Added copy-pasteable execution handoffs (DEC-005) and timeless 3-tier model guidance (DEC-002).

## 3.0 (2026-11-09)
- Overhauled genOS around plain-text keyword commands (`kickoff`, `shutdown`, `doctor`, `status`, `batch`, `update`, DEC-001), Hard Persona Gate + Ponytail restraint filter (DEC-003), and dual-method auto-updater with strict Brain shielding (DEC-004).
```

- [ ] **Step 2: Update `templates/sidecar.gitignore` (DEC-014)**

Replace `templates/sidecar.gitignore` with:

```gitignore
# Ignore genOS setup scaffolding in downstream sidecar installs
/*

# Allowlist project memory and the runtime kernel needed on fresh clones (DEC-014)
!/brain/
!/.gitignore
!/AGENTS.md
!/CHANGELOG.md
!/LICENSE
!/THIRD_PARTY_NOTICES.md
!/guides/
!/integrations/
!/profiles/
```

- [ ] **Step 3: Update `.cursor/rules/genos.mdc`**

Replace `.cursor/rules/genos.mdc` with:

```markdown
---
description: "genOS kernel loader — ensures AGENTS.md is read on every session."
alwaysApply: true
---

Read and follow `AGENTS.md` (at the repository root, or `genOS/AGENTS.md` in sidecar installs). It defines the genOS operating system, including commands (`kickoff`, `shutdown`, `doctor`, `status`, `batch`, `update`), BOOT/SHUTDOWN protocols, and all project memory rules.
```

- [ ] **Step 4: Update `guides/prompts/workflow-shutdown.md` to support pausing mid-milestone**

Replace `guides/prompts/workflow-shutdown.md` with:

```markdown
# Shutdown — Reference & Alternative Trigger

> **Primary trigger:** Type `shutdown` in any AI chat where genOS is loaded.
> **Alternative trigger:** `@workflow-shutdown.md` for explicit confirmation.
> **Full protocol definition:** `AGENTS.md` → SHUTDOWN sequence

This file provides detailed reference for the shutdown workflow and serves as an alternative trigger mechanism.

---

Perform the genOS SHUTDOWN procedure following `AGENTS.md` strictly.

Instructions:

1. Determine whether the active milestone (or active plan) is **complete** or **pausing mid-milestone**:
   - **If milestone is complete:** Verify every completion criterion in `50_ROADMAP.md` is satisfied, mark the milestone `done`, activate the next milestone, set `current_milestone` in `20_PROGRESS.yaml` to the next ID, clear `working_on: []`, and set `active_plan: null`.
   - **If pausing mid-milestone:** Leave the active milestone as `active` in `50_ROADMAP.md`. Retain `active_plan` (if mid-plan) and only open, in-flight items in `working_on` so the next session can resume cleanly.
2. Update ONLY the necessary genOS files.
3. Update affected `brain/systems/<Name>.md` documents only if design intent, invariants, dependencies, or Status changed.
4. Update `brain/20_PROGRESS.yaml`:
   - `working_on`, `active_plan`, `systems_in_scope`, `blocked`, `known_issues`
   - `session_summary` (honest, self-contained handoff), `last_updated`, `last_agent`, `last_ide`
5. If implementation required a permanent architectural decision, propose a `DEC-XXX` in `30_DECISIONS.md` and keep the Index synchronized.
6. **Sanity Gate (Mandatory Integrity Audit):**
   - Run `python <genos>/guides/scripts/doctor.py <genos>/brain` and confirm exit code `0`.
   - Fix any reported issues and re-run until `OK:` before finishing.
7. Do NOT modify `00_PROJECT.md` without human approval.
8. Do NOT modify unrelated systems.
9. Produce a concise session report containing:
   - milestone status (completed vs paused mid-milestone)
   - files changed
   - systems updated
   - technical debt or blockers
   - next step / recommended next command

Do not modify implementation source code during SHUTDOWN.
Only update genOS brain files.
```

- [ ] **Step 5: Update `guides/prompts/workflow-kickoff.md`**

Replace `guides/prompts/workflow-kickoff.md` with:

```markdown
# Kickoff — Reference & Alternative Trigger

> **Primary trigger:** Type `kickoff` in any AI chat where genOS is loaded.
> **Alternative trigger:** `@workflow-kickoff.md` for explicit confirmation.
> **Full protocol definition:** `AGENTS.md` → Commands → `kickoff`

This file provides detailed reference for the kickoff workflow and serves as an alternative trigger mechanism.

---

Begin the next development cycle using genOS.

Follow `AGENTS.md` strictly.

1. **BOOT & Git Reality Check:** Recover state from `brain/`. Run `git status --short` and `git log -n 5 --oneline` (when in a Git repo) to reconcile uncommitted edits or recent commits with `working_on` / `active_plan`.
2. **Check Execute Route First:** If the user invoked `kickoff execute the approved plan: <path> [options]`, checkpoint `active_plan: "<path>"` and the first open task into `PROGRESS.working_on`, then execute `<path>` immediately via `executing-plans` (or `subagent-driven-development` + specified tier routing) without re-planning or asking for plan approval again.

Otherwise, before writing any code:

1. Summarize your understanding of the current project state (or active unfinished plan if `active_plan` is set).
2. Identify the active milestone and explain how this session advances its completion criteria.
3. **Hard Persona Gate (Mandatory Tool Call):**
   - Check `brain/60_AGENTS.md` for active roles relevant to the active milestone, `systems_in_scope`, or user intent (always include `ponytail` and `verification-before-completion` for implementation work).
   - Read each relevant agent's full definition file at repository root (`.agents/skills/<agent>/SKILL.md` or `.cursor/rules/<agent>.mdc`).
   - Cite the file paths inspected and list 2–3 governing rules or anti-patterns that will constrain the plan.
   - **Workforce Gap Check:** If an uncovered discipline emerges, run `python <genos>/guides/scripts/install_agent.py --list <keyword>` and ask human approval before planning.
3b. **Code Topology Check (Optional):** If Graphify is available, inspect call chains and blast radius for in-scope components before proposing task breakdowns (otherwise proceed silently with standard file tools).
4. Present a concise, Ponytail-filtered implementation plan adhering to the cited agent rules.
5. Identify any architectural risks or dependencies.
6. State your **Model & Session recommendation** per `AGENTS.md` (`"💡 Recommended Model & Session: [Platform Model] (Thinking/Effort: [Level]) in a [new/continued] session."`).
7. **Designate and output the Recommended Execution Command:**
   Evaluate task independence and codebase constraints, explicitly designate **exactly ONE** command as **`💡 Recommended Execution Command`** with a 1-sentence rationale, and present that copy-pasteable block first and prominent:
   - If sequential / tightly coupled:
     ```
     kickoff execute the approved plan: <path-to-plan>
     ```
   - If independent modular tasks (standard visible rules):
     ```
     kickoff execute the approved plan: <path-to-plan> using subagent-driven-development
     ```
   - If independent tasks with domain constraints / invisible rules / runtime checks:
     ```
     kickoff execute the approved plan: <path-to-plan> using subagent-driven-development; Flagship for design/judgment tasks and all reviewers, Balanced for known-cause fixes, Fast only for mechanical steps (file copies, record updates)
     ```
   Provide alternative options below under `Alternative execution options:`.
8. Wait for human approval before modifying the implementation.

## Variants

- `kickoff` — standard milestone kickoff (or resume if `active_plan` / `working_on` is set)
- `kickoff <intent>` — scoped session with user-directed goal
- `kickoff execute the approved plan: <path> [options]` — immediate execution of an approved plan
- `kickoff tooling` — reconfigure MCP servers (reads profile's `recommended_mcps`)
- `kickoff workforce` — reconfigure AI workforce (follows `integrations/agency_agents.md`)
```

- [ ] **Step 6: Update `guides/prompts/workflow-batch.md`**

Apply these exact edits to `guides/prompts/workflow-batch.md`:

1. Lines 1-17:
Old:
```markdown
# Autonomous Batch — Reference & Alternative Trigger

> **Primary trigger:** Type `batch` in any AI chat where genOS is loaded.
> **Alternative trigger:** `@workflow-batch.md` for explicit confirmation.
> **Full protocol definition:** `AGENTS.md` → Commands → `batch`

This file provides detailed reference for the autonomous batch workflow and serves as an alternative trigger mechanism.

---

# Target Configuration
# Set your desired execution scope below:
# - AUTO_RECOMMENDED : Agent analyzes backlogs and selects a safe, cohesive batch of 2-4 tasks.
# - ACTIVE_MILESTONE  : Executes the current active milestone from 50_ROADMAP.md.
# - [ID_1, ID_2, ...] : Explicit list of IDs (e.g. [M2.2, M2.3] or [BACKLOG-002, BACKLOG-014]).
TARGET_SCOPE: AUTO_RECOMMENDED
```

New:
```markdown
# Autonomous Batch — Reference & Alternative Trigger

> **Primary trigger:** Type `batch` in any AI chat where genOS is loaded.
> **Alternative trigger:** `@workflow-batch.md` for explicit confirmation.
> **Full protocol definition:** `AGENTS.md` → Autonomous Batch Protocol

This file provides detailed reference for the autonomous batch workflow and serves as an alternative trigger mechanism.

---

# Target Configuration
# Set your desired execution scope below:
# - AUTO_RECOMMENDED : Agent analyzes active milestone deliverables and 40_BACKLOG.md Todo (never Icebox) and selects 2-4 cohesive tasks.
# - ACTIVE_MILESTONE  : Executes the current active milestone from 50_ROADMAP.md.
# - [ID_1, ID_2, ...] : Explicit list of IDs (e.g. [M2.2, M2.3] or [TASK-001, TASK-004]).
TARGET_SCOPE: AUTO_RECOMMENDED
```

2. Lines 38-51 (Phase 0 halt block):
Old:
```markdown
   - Inspect the active profile in `profiles/` (e.g., `profiles/gamedev/` or `profiles/web-fullstack/`).
   - Output a clear warning to the user:
     ```markdown
     ⚠️ Pre-flight Safety Gate Triggered: Missing QA Auditor
     Autonomous batch execution requires a dedicated QA/Auditor specialist to ensure code quality and prevent unreviewed regressions.
     
     Recommended Agent: [Agent Name] from msitarzewski/agency-agents
     Installation Guide:
     1. Review the agent definition from the Agency Agents catalog: https://github.com/msitarzewski/agency-agents
     2. Add the approved specialist to brain/60_AGENTS.md under the QA / Testing discipline.
     3. Re-run this prompt once installed.
     ```
   - Halt execution and wait for the user.
```

New:
```markdown
   - Inspect the active profile in `profiles/` (or query `python <genos>/guides/scripts/install_agent.py --list testing`).
   - Output a clear warning to the user:
     ```markdown
     ⚠️ Pre-flight Safety Gate Triggered: Missing QA Auditor
     Autonomous batch execution requires a dedicated QA/Auditor specialist to ensure code quality and prevent unreviewed regressions.

     Recommended Agent: <category>/<agent>.md (e.g. testing/testing-reality-checker.md)
     Approve installation? I can install it immediately via:
       python <genos>/guides/scripts/install_agent.py <category>/<agent>.md
     and register it in brain/60_AGENTS.md, then resume batch.
     ```
   - Halt execution and wait for human approval.
```

3. Lines 61-67 (`AUTO_RECOMMENDED`):
Old:
```markdown
   - **`AUTO_RECOMMENDED` (Smart Backlog Clustering):**
     - Read `40_BACKLOG.md` (Icebox & Todo) and `50_ROADMAP.md`.
     - Detect the active project phase and systems currently in focus.
     - Cluster **2 to 4 cohesive, related tasks** (e.g. grouping UI polish, animation tweaks, or prerequisite mechanics together) to maximize focus and protect context limits.
     - Present the selected batch and execution order before proceeding.
2. Confirm the local git working tree is clean.
```

New:
```markdown
   - **`AUTO_RECOMMENDED` (Smart Backlog Clustering):**
     - Read `40_BACKLOG.md` (`## Todo` ONLY — never pull from `## Icebox`) and `50_ROADMAP.md`.
     - Detect the active milestone and systems currently in focus.
     - Cluster **2 to 4 cohesive, related tasks** to maximize focus and protect context limits.
     - Present the selected batch and execution order before proceeding, and checkpoint the first task into `20_PROGRESS.yaml` → `working_on`.
2. Confirm the local git working tree is clean (`git status --short`).
```

4. Lines 98-114 (Phase 3):
Old:
```markdown
As soon as the QA Auditor approves the implementation:

1. **Update Systems:** Reflect any updated invariants, API changes, or asset paths in `brain/systems/<System>.md`.
2. **Update Roadmap or Backlog:**
   - If the task was a roadmap milestone: mark as `done` in `50_ROADMAP.md` and activate the next milestone.
   - If the task was a backlog item: move it from `Todo`/`Icebox` to `## Done` in `40_BACKLOG.md`.
3. **Update Execution RAM (`brain/20_PROGRESS.yaml`):**
   - Record completed work in `session_summary`.
   - Update `current_milestone` pointer if advanced.
   - Clear completed task from `working_on`.
4. **Sanity Gate (Mandatory Integrity Audit):**
   - Confirm `20_PROGRESS.yaml` is valid YAML.
   - Confirm index tables in `50_ROADMAP.md` and `30_DECISIONS.md` match section headers.
   - Confirm no milestone deliverables leaked into `40_BACKLOG.md`.
   - Confirm all `systems_in_scope` exist in `brain/systems/`.
   - Confirm all file cross-references within the Brain use Obsidian `[[wikilink]]` syntax.
```

New:
```markdown
As soon as the QA Auditor approves the implementation:

1. **Atomic Git Commit:** Commit the verified code and tests for this task (`git commit`) before updating brain handoff state or moving to the next task.
2. **Update Systems:** Reflect any updated invariants, API changes, or asset paths in `brain/systems/<System>.md` (only if design/status changed).
3. **Update Roadmap or Backlog:**
   - If the task was a roadmap milestone: mark as `done` in `50_ROADMAP.md` and activate the next milestone.
   - If the task was a backlog item: move it from `## Todo` to `## Done` in `40_BACKLOG.md`.
4. **Update Execution RAM (`brain/20_PROGRESS.yaml`):**
   - Record completed work in `session_summary`.
   - Update `current_milestone` pointer if advanced.
   - Clear completed task from `working_on` (and set `working_on` to the next batch task if more remain).
5. **Sanity Gate (Mandatory Integrity Audit):**
   - Run `python <genos>/guides/scripts/doctor.py <genos>/brain` and confirm exit code `0`.
```

- [ ] **Step 7: Update `guides/prompts/setup-init.md` (DEC-014 + `doctor.py`)**

Apply these two edits to `guides/prompts/setup-init.md`:

1. Lines 13-15:
Old:
```markdown
   - **Subdirectory Discovery Check:** If genOS is inside a subfolder (e.g. `genOS/`), verify that `.agents/`, `.cursor/`, and a root `CLAUDE.md` pointing to `genOS/AGENTS.md` are placed at the repository root so IDEs auto-discover them.
   - **Sidecar Git Isolation Check:** If genOS is inside a subfolder (e.g. `genOS/`), verify whether `genOS/.gitignore` exists. If missing, copy `templates/sidecar.gitignore` to `genOS/.gitignore` (or create it with `/*`, `!/brain/`, `!/.gitignore`) so downstream git commits never track framework scaffolding. If framework scaffolding was already tracked in git prior to running setup, run `git rm -r --cached --ignore-unmatch genOS/guides genOS/profiles genOS/templates genOS/integrations genOS/AGENTS.md genOS/README.md` to cleanly untrack it.
   - **Repository Root Hygiene & Ephemeral Scratch Isolation:** Inspect the project root `.gitignore`. Ensure ephemeral execution scratch (`.superpowers/`, `.worktrees/`, `.claude/`, `*.tmp`) is ignored. For sidecar setups, offer the user the choice to also ignore the root AI discovery files (`.agents/`, `.cursor/`, `CLAUDE.md`) using `templates/project-root.gitignore` if they want zero AI tooling clutter in their project commits. If ephemeral files or unwanted scaffolding were already tracked, run `git rm -r --cached --ignore-unmatch .superpowers .claude .worktrees` to untrack them.
```

New:
```markdown
   - **Subdirectory Discovery Check:** If genOS is inside a subfolder (e.g. `genOS/`), verify that `.agents/`, `.cursor/`, a root `CLAUDE.md`, and a thin root `AGENTS.md` pointing to `genOS/AGENTS.md` are placed at the repository root so Antigravity, Codex, Cursor, and Claude Code auto-discover the kernel.
   - **Sidecar Git Isolation Check (DEC-014):** If genOS is inside a subfolder (e.g. `genOS/`), verify whether `genOS/.gitignore` exists. If missing, copy `templates/sidecar.gitignore` to `genOS/.gitignore` so Git tracks `genOS/brain/`, `genOS/.gitignore`, and the runtime kernel (`AGENTS.md`, `CHANGELOG.md`, `LICENSE`, `THIRD_PARTY_NOTICES.md`, `guides/`, `integrations/`, `profiles/`) needed on fresh clones while keeping `templates/` and `README.md` ignored. If setup-only scaffolding was previously tracked, run `git rm -r --cached --ignore-unmatch genOS/templates genOS/README.md`.
   - **Repository Root Hygiene & Ephemeral Scratch Isolation:** Inspect the project root `.gitignore`. Ensure ephemeral execution scratch (`.superpowers/`, `.worktrees/`, `.claude/`, `*.tmp`) is ignored. For sidecar setups, offer the user the choice to ignore root AI discovery files (`.agents/`, `.cursor/`, `CLAUDE.md`) via `templates/project-root.gitignore` if they want local-only IDE pointers (keeping `genOS/` runtime files tracked per DEC-014). If ephemeral files were already tracked, run `git rm -r --cached --ignore-unmatch .superpowers .claude .worktrees` to untrack them.
```

2. Lines 78-82:
Old:
```markdown
1. Run the **Brain Doctor self-check**:
   - Verify `brain/20_PROGRESS.yaml` is valid YAML and points to the first active milestone in `50_ROADMAP.md`.
   - Verify index tables in `50_ROADMAP.md` and `30_DECISIONS.md` are synchronized.
   - Verify system files exist in `brain/systems/`.
```

New:
```markdown
1. Run the **Brain Doctor self-check**:
   - Execute `python <genos>/guides/scripts/doctor.py <genos>/brain` and confirm exit code `0` (`OK:`).
```

- [ ] **Step 8: Update `guides/prompts/update.md` (v3.3 sync)**

Replace `guides/prompts/update.md` lines 15-61 with:

```markdown
### 1. Fetch Upstream Source (Read-Only)
Do **not** modify any project files yet. Locate the latest official genOS source (`main`):
- **Git Upstream Method:** If this repository tracks an upstream remote for `verdenef/genOS`, run `git fetch <remote> main`. **Never `git merge` upstream `main`** (that would pull genOS's self-hosted `brain/` and `docs/`).
- **Direct Archive Fetch Method:** Otherwise, download and extract `https://github.com/verdenef/genOS/archive/refs/heads/main.zip` into a temporary `_genOS_Update/` folder via `curl` or PowerShell `Invoke-WebRequest`.
- **Local Drop-In / Path Method:** If `_genOS_Update/` or a local `genOS` source path was provided by the human, inspect it directly.

### 2. Verify Drift & Detect Installation Generation
Determine whether the genOS installation lives at repository root or inside a subdirectory (e.g. `genOS/`), then audit it against upstream:
- **Version Check:** Read upstream `AGENTS.md` `> **Framework Version:**` as `<target-version>`. Compare local core files (`AGENTS.md`, `CHANGELOG.md`, `CLAUDE.md` and root `AGENTS.md` pointer if nested, `guides/guide.md`, `guides/scripts/`, canonical prompts in `guides/prompts/`, `templates/`, `integrations/`, `profiles/README.md` + `profiles/templates/` + **only standard `profiles/<name>/` directories still present locally** so profiles pruned in Day 0 setup are never re-added, and core `.agents/skills/` + `.cursor/rules/`) against upstream, **excluding** `brain/` and `sidecar .gitignore` (`genOS/.gitignore`).
- **Legacy (`v1`/`v2`) Signals:** Note if `AGENTS.md` lacks `## Commands` / `## Framework Update Protocol`, if obsolete replaced prompts exist (`setup-04-framework-upgrade.md`, `setup-tooling.md`, `setup-workforce.md`, `setup-obsidian-migration.md`, `workflow-01-kickoff.md`, `workflow-02-shutdown.md`, `workflow-03-resume-session.md`, `workflow-doctor.md`, `workflow-autonomous-batch.md`), if `CLAUDE.md`/`.agents/`/`.cursor/` (or root `AGENTS.md` pointer when nested) are missing from repo root, or if `brain/` has legacy schema issues (`Status` column in `brain/systems/README.md`, missing keys in `20_PROGRESS.yaml`, missing `60_AGENTS.md`).
- **Graphify Readiness Check:** Check if the host repository has an existing coding codebase (skip only blank greenfield or pure-prose repos; hybrid code + manuscript repos qualify) that lacks `graphify` CLI or `graphify-out/graph.json`.
- **Short-Circuit if Up to Date:** If all checked core framework files and repo-root discovery entries match upstream cleanly and no obsolete prompts remain, delete `_genOS_Update/`. If an existing coding codebase lacks Graphify, output:
  ```
  ✅ genOS is already up to date (v<target-version>). No changes made.
  (Tip: existing codebase detected without Graphify — run kickoff tooling to configure local --code-only code topology.)
  ```
  Otherwise output:
  `✅ genOS is already up to date (v<target-version>). No changes made.`
  and **STOP**.

### 3. Propose Upgrade & Migration Plan (Wait for Approval)
If outdated, present a clear plan before modifying any files:
1. **Detected State → Target:** e.g., `Legacy v1 → v<target-version>` or `v3.2 → v<target-version>`, plus relevant `CHANGELOG.md` entries between local and target.
2. **Core Files to Add/Update:** `AGENTS.md`, `CHANGELOG.md`, `guides/guide.md`, `guides/scripts/`, canonical `guides/prompts/` (`setup-init.md`, `update.md`, `workflow-kickoff.md`, `workflow-shutdown.md`, `workflow-batch.md`), `templates/`, `integrations/`, existing standard `profiles/`, repo-root `CLAUDE.md` (+ root `AGENTS.md` pointer if nested), and core `.agents/skills/` + `.cursor/rules/`. If local `AGENTS.md` has custom edits not in upstream, show the diff before overwriting.
3. **Obsolete v1/v2 Files to Remove (if any):** List exact legacy prompts to prune.
4. **Strict Shield List (Untouched During File Sync):**
   - `brain/` (`00_PROJECT.md`, `20_PROGRESS.yaml`, `30_DECISIONS.md`, `40_BACKLOG.md`, `50_ROADMAP.md`, `60_AGENTS.md`, `brain/systems/*.md`, plus any project-specific subfolders in `brain/`)
   - `sidecar .gitignore` (`genOS/.gitignore`)
   - `.obsidian/` configuration
   - Custom profiles in `profiles/`
   - Project source code
   - Project-installed Agency Agents in `.agents/skills/` or `.cursor/rules/` (identifiable by `<!-- genos:agency-agent` provenance)
5. **Recommended Graphify Setup (Approval-Gated):** If an existing coding codebase lacks Graphify, offer optional setup in the plan (`uv tool install "graphifyy[mcp]"`, `.graphifyignore` excluding any manuscript/prose paths like `paper/`, `manuscript/`, `*.tex`, `*.bib`, `*.docx`, `.gitignore` `graphify-out/`, `graphify extract . --code-only`, and MCP registration via `profiles/templates/mcp-graphify.json`). Skip recommendation entirely if the repo is blank or pure prose.
6. **Post-Sync Doctor Check:** Note any non-destructive `v1`/`v2` schema repairs Doctor will run after syncing (including `templates/brain/60_AGENTS.md` if missing).

**STOP and wait for explicit human approval before applying changes.**

### 4. Apply Approved Upgrade
Once approved:
1. Record before-hashes (or line counts/paths) of `brain/` and any project-installed Agency Agents.
2. Apply approved updates via path-scoped `git checkout <remote>/main -- <core paths>` (if tracking git) or selective copy from `_genOS_Update/`: `AGENTS.md`, `CHANGELOG.md`, `guides/`, `templates/`, `integrations/`, existing standard `profiles/`, repo-root `CLAUDE.md` (+ root `AGENTS.md` pointer if nested), and ONLY core skills/rules (`genos*`, `ponytail`, `graphify`, Superpowers in `.agents/skills/` and `.cursor/rules/`). Never copy upstream `brain/` over the project's `brain/`.
3. If approved by the human, configure Graphify: install tool, write `.graphifyignore`, ensure `.gitignore` contains `graphify-out/`, build graph with `graphify extract . --code-only` (offline, AST-only, zero LLM calls), and wire `graphify-mcp` if `.mcp.json` / `.cursor/mcp.json` is present. Never write graph output into `brain/`.
4. Remove approved obsolete `v1`/`v2` prompt files and delete `_genOS_Update/`.

### 5. Post-Upgrade Doctor & Proof
1. Read the **newly updated `AGENTS.md`** (`Doctor Protocol`), run `python <genos>/guides/scripts/doctor.py <genos>/brain`, and verify/auto-repair any legacy `v1`/`v2` `brain/` schema gaps (`20_PROGRESS.yaml` keys including `active_plan`, missing `60_AGENTS.md`, `[[wikilink]]` syntax, `[[30_DECISIONS|DEC-XXX]]`, `brain/systems/README.md` Status column removal, Index sync) **without** erasing project history. Re-run `doctor.py` until exit `0`.
```

- [ ] **Step 9: Update `README.md`**

Apply these exact edits to `README.md`:

1. Line 3 badge:
Old: `[![Framework Version](https://img.shields.io/badge/genOS-v3.2-2563eb?style=flat-square)](AGENTS.md)`
New: `[![Framework Version](https://img.shields.io/badge/genOS-v3.3-2563eb?style=flat-square)](AGENTS.md)`

2. Lines 140-163 Repository Structure tree:
Old:
```text
├── AGENTS.md                        # Universal kernel — authoritative operational rules
├── CLAUDE.md                        # Claude Code entry point (points to AGENTS.md)
├── LICENSE                          # MIT License for genOS
```
New:
```text
├── AGENTS.md                        # Universal kernel — authoritative operational rules
├── CHANGELOG.md                     # Framework release history
├── CLAUDE.md                        # Claude Code entry point (points to AGENTS.md)
├── LICENSE                          # MIT License for genOS
```
And line 160:
Old:
```text
│   └── scripts/                     # Framework scripts (install_agent.py: Agency Agents auto-installer)
```
New:
```text
│   └── scripts/                     # Framework scripts (doctor.py brain validator, install_agent.py installer)
```

3. Lines 174-189 Option A & Option B sidecar install instructions (DEC-014):
Old:
```text
Install genOS into a `genOS/` subfolder in this repository from https://github.com/verdenef/genOS/archive/refs/heads/main.zip (using a temporary `_genOS_Temp/` folder, then deleting it after):
1. Copy `AGENTS.md`, `guides/`, `profiles/`, `integrations/`, `templates/`, and `README.md` into `genOS/`.
2. Initialize `genOS/brain/` from `templates/brain/` (do NOT copy the upstream repo's self-hosted `brain/`, `docs/superpowers/`, or `scratch/`).
3. Copy `genOS/templates/sidecar.gitignore` to `genOS/.gitignore` (so Git tracks only `genOS/brain/` and `genOS/.gitignore`), and append `genOS/templates/project-root.gitignore` to your project root `.gitignore` to prevent ephemeral AI execution scratch (`.superpowers/`, `.claude/`, `*.tmp`) from leaking into commits.
4. Merge `.agents/` and `.cursor/` into the repository root, and create/append root `CLAUDE.md` so it points to `genOS/AGENTS.md` (preserving any existing files/rules in this repo).
5. Once installed, read `genOS/AGENTS.md` and begin Day 0 setup following `genOS/guides/prompts/setup-init.md`.
```
New:
```text
Install genOS into a `genOS/` subfolder in this repository from https://github.com/verdenef/genOS/archive/refs/heads/main.zip (using a temporary `_genOS_Temp/` folder, then deleting it after):
1. Copy `AGENTS.md`, `CHANGELOG.md`, `LICENSE`, `THIRD_PARTY_NOTICES.md`, `guides/`, `profiles/`, `integrations/`, `templates/`, and `README.md` into `genOS/`.
2. Initialize `genOS/brain/` from `templates/brain/` (do NOT copy the upstream repo's self-hosted `brain/`, `docs/superpowers/`, or `scratch/`).
3. Copy `genOS/templates/sidecar.gitignore` to `genOS/.gitignore` (so Git tracks `genOS/brain/`, `genOS/.gitignore`, and the runtime kernel needed on fresh clones while keeping `templates/` and `README.md` ignored), and append `genOS/templates/project-root.gitignore` to your project root `.gitignore` to prevent ephemeral AI execution scratch (`.superpowers/`, `.claude/`, `*.tmp`) from leaking into commits.
4. Merge `.agents/` and `.cursor/` into the repository root, and create/append root `CLAUDE.md` and a thin root `AGENTS.md` pointer referencing `genOS/AGENTS.md` (preserving any existing files/rules in this repo).
5. Once installed, read `genOS/AGENTS.md` and begin Day 0 setup following `genOS/guides/prompts/setup-init.md`.
```
And lines 185-188:
Old:
```markdown
3. If installing inside a subfolder like `genOS/`:
   - Keep `.agents/`, `.cursor/`, and a root `CLAUDE.md` pointing to `genOS/AGENTS.md` at your repo root so Claude Code and Cursor auto-detect them.
   - Copy [`templates/sidecar.gitignore`](templates/sidecar.gitignore) to `genOS/.gitignore` so Git only tracks `genOS/brain/` and `genOS/.gitignore`. (If scaffolding was previously committed: `git rm -r --cached --ignore-unmatch genOS/guides genOS/profiles genOS/templates genOS/integrations genOS/AGENTS.md genOS/README.md`).
```
New:
```markdown
3. If installing inside a subfolder like `genOS/`:
   - Keep `.agents/`, `.cursor/`, a root `CLAUDE.md`, and a thin root `AGENTS.md` pointer referencing `genOS/AGENTS.md` at your repo root so Antigravity, Codex, Claude Code, and Cursor auto-detect them.
   - Copy [`templates/sidecar.gitignore`](templates/sidecar.gitignore) to `genOS/.gitignore` so Git tracks `genOS/brain/`, `genOS/.gitignore`, and the runtime kernel needed on fresh clones (`AGENTS.md`, `CHANGELOG.md`, `LICENSE`, `THIRD_PARTY_NOTICES.md`, `guides/`, `integrations/`, `profiles/`) while keeping setup scaffolding ignored. (If setup scaffolding was previously committed: `git rm -r --cached --ignore-unmatch genOS/templates genOS/README.md`).
```

- [ ] **Step 10: Fix `guides/guide.md` broken links and sync DEC-014 sidecar instructions**

Apply these exact edits to `guides/guide.md`:

1. Lines 48-67:
Old:
```text
Install genOS into a `genOS/` subfolder in this repository from https://github.com/verdenef/genOS/archive/refs/heads/main.zip (using a temporary `_genOS_Temp/` folder, then deleting it after):
1. Copy `AGENTS.md`, `guides/`, `profiles/`, `integrations/`, `templates/`, and `README.md` into `genOS/`.
2. Initialize `genOS/brain/` from `templates/brain/` (do NOT copy the upstream repo's self-hosted `brain/`, `docs/superpowers/`, or `scratch/`).
3. Copy `genOS/templates/sidecar.gitignore` to `genOS/.gitignore` (so Git tracks only `genOS/brain/` and `genOS/.gitignore`), and append `genOS/templates/project-root.gitignore` to your project root `.gitignore` to prevent ephemeral AI execution scratch (`.superpowers/`, `.claude/`, `*.tmp`) from leaking into commits.
4. Merge `.agents/` and `.cursor/` into the repository root, and create/append root `CLAUDE.md` so it points to `genOS/AGENTS.md` (preserving any existing files/rules in this repo).
5. Once installed, read `genOS/AGENTS.md` and begin Day 0 setup following `genOS/guides/prompts/setup-init.md`.
```
### Option B: Manual Download *(for sandboxed or offline setups)*
1. **Clean Starter Brain:** Because `brain/` inside the upstream genOS repo tracks genOS itself, copy the clean `_TBD_` files from `templates/brain/` into your project's `brain/` directory (the setup wizard also verifies this).
2. **Root Discovery (if placed in a subfolder like `genOS/`):** Keep `.agents/`, `.cursor/`, and a root `CLAUDE.md` pointing to `genOS/AGENTS.md` at the repository root.
3. **Sidecar Git Isolation:** When placing genOS in a subfolder (e.g. `genOS/`), copy `templates/sidecar.gitignore` to `genOS/.gitignore` so Git tracks only `genOS/brain/` and `genOS/.gitignore`, completely ignoring framework scaffolding (`guides/`, `profiles/`, `templates/`, etc.). If an existing project already tracked or pushed scaffolding files to git, untrack them cleanly:
   ```bash
   git rm -r --cached --ignore-unmatch genOS/guides genOS/profiles genOS/templates genOS/integrations genOS/AGENTS.md genOS/README.md
   ```
4. **Root Gitignore Hygiene:** Append [`templates/project-root.gitignore`](templates/project-root.gitignore) to your repository root's `.gitignore` to isolate ephemeral scratch (`.superpowers/`, `.claude/`, `*.tmp`). If already committed, untrack them cleanly:
```

New:
```text
Install genOS into a `genOS/` subfolder in this repository from https://github.com/verdenef/genOS/archive/refs/heads/main.zip (using a temporary `_genOS_Temp/` folder, then deleting it after):
1. Copy `AGENTS.md`, `CHANGELOG.md`, `LICENSE`, `THIRD_PARTY_NOTICES.md`, `guides/`, `profiles/`, `integrations/`, `templates/`, and `README.md` into `genOS/`.
2. Initialize `genOS/brain/` from `templates/brain/` (do NOT copy the upstream repo's self-hosted `brain/`, `docs/superpowers/`, or `scratch/`).
3. Copy `genOS/templates/sidecar.gitignore` to `genOS/.gitignore` (so Git tracks `genOS/brain/`, `genOS/.gitignore`, and the runtime kernel needed on fresh clones while keeping `templates/` and `README.md` ignored), and append `genOS/templates/project-root.gitignore` to your project root `.gitignore` to prevent ephemeral AI execution scratch (`.superpowers/`, `.claude/`, `*.tmp`) from leaking into commits.
4. Merge `.agents/` and `.cursor/` into the repository root, and create/append root `CLAUDE.md` and a thin root `AGENTS.md` pointer referencing `genOS/AGENTS.md` (preserving any existing files/rules in this repo).
5. Once installed, read `genOS/AGENTS.md` and begin Day 0 setup following `genOS/guides/prompts/setup-init.md`.
```

### Option B: Manual Download *(for sandboxed or offline setups)*
1. **Clean Starter Brain:** Because `brain/` inside the upstream genOS repo tracks genOS itself, copy the clean `_TBD_` files from `templates/brain/` into your project's `brain/` directory (the setup wizard also verifies this).
2. **Root Discovery (if placed in a subfolder like `genOS/`):** Keep `.agents/`, `.cursor/`, a root `CLAUDE.md`, and a thin root `AGENTS.md` pointer referencing `genOS/AGENTS.md` at the repository root.
3. **Sidecar Git Isolation:** When placing genOS in a subfolder (e.g. `genOS/`), copy `templates/sidecar.gitignore` to `genOS/.gitignore` so Git tracks `genOS/brain/`, `genOS/.gitignore`, and the runtime kernel (`AGENTS.md`, `CHANGELOG.md`, `LICENSE`, `THIRD_PARTY_NOTICES.md`, `guides/`, `integrations/`, `profiles/`) while keeping setup scaffolding ignored (`templates/`, `README.md`). If setup scaffolding was previously committed, untrack it cleanly:
   ```bash
   git rm -r --cached --ignore-unmatch genOS/templates genOS/README.md
   ```
4. **Root Gitignore Hygiene:** Append [`templates/project-root.gitignore`](../templates/project-root.gitignore) to your repository root's `.gitignore` to isolate ephemeral scratch (`.superpowers/`, `.claude/`, `*.tmp`). If already committed, untrack them cleanly:
```

2. Lines 72-85 Repo Structure tree:
Old:
```text
├── AGENTS.md                        # Universal kernel — authoritative operational rules
├── CLAUDE.md                        # Claude Code entry point (points to AGENTS.md)
```
and
```text
│   └── scripts/                     # Framework scripts (install_agent.py: Agency Agents auto-installer)
```
New:
```text
├── AGENTS.md                        # Universal kernel — authoritative operational rules
├── CHANGELOG.md                     # Framework release history
├── CLAUDE.md                        # Claude Code entry point (points to AGENTS.md)
```
and
```text
│   └── scripts/                     # Framework scripts (doctor.py brain validator, install_agent.py installer)
```

3. Line 163 broken link:
Old: `` - Use [`profiles/templates/mcp-graphify.json`](profiles/templates/mcp-graphify.json) ``
New: `` - Use [`profiles/templates/mcp-graphify.json`](../profiles/templates/mcp-graphify.json) ``

- [ ] **Step 11: Verify Task 5 edits and commit**

Run:
```bash
python -c "from pathlib import Path; g=Path('guides/guide.md').read_text(encoding='utf-8'); assert '../templates/project-root.gitignore' in g and '../profiles/templates/mcp-graphify.json' in g; sg=Path('templates/sidecar.gitignore').read_text(encoding='utf-8'); assert '!/AGENTS.md' in sg and '!/guides/' in sg; gm=Path('.cursor/rules/genos.mdc').read_text(encoding='utf-8'); assert 'update' in gm; wb=Path('guides/prompts/workflow-batch.md').read_text(encoding='utf-8'); assert 'BACKLOG-002' not in wb and 'Icebox' not in wb; assert Path('CHANGELOG.md').exists(); print('TASK 5 OK')"
```
Expected: `TASK 5 OK`.

```bash
git add CHANGELOG.md templates/sidecar.gitignore .cursor/rules/genos.mdc guides/prompts/workflow-shutdown.md guides/prompts/workflow-kickoff.md guides/prompts/workflow-batch.md guides/prompts/setup-init.md guides/prompts/update.md README.md guides/guide.md
git commit -m "feat(workflows): align prompts, sidecar gitignore, cursor loader, docs, and changelog for v3.3"
```

---

### Task 6: Standardize Templates, Clean Brain Links & Ordering, Remove Duplicate Plans

**Files:**
- Modify: `templates/brain/20_PROGRESS.yaml`
- Modify: `templates/brain/50_ROADMAP.md`
- Modify: `brain/20_PROGRESS.yaml`
- Modify: `brain/50_ROADMAP.md`
- Modify: `brain/30_DECISIONS.md`
- Modify: `brain/systems/Kernel.md`
- Modify: `brain/systems/Updater.md`
- Modify: `brain/systems/Skills.md`
- Modify: `brain/systems/Workforce.md`
- Move/Delete: `guides/plans/*` (move `2026-11-10-self-hosting-genos-plan.md` → `docs/superpowers/plans/2026-11-10-self-hosting-genos.md`, remove the 4 duplicate files and `guides/plans/` directory)

- [ ] **Step 1: Update `templates/brain/20_PROGRESS.yaml` and `templates/brain/50_ROADMAP.md`**

In `templates/brain/20_PROGRESS.yaml`, replace lines 5-18:

Old:
```yaml
schema_version: 2

# ISO date of last SHUTDOWN update (YYYY-MM-DD)
last_updated: null

# Who last wrote this file (e.g. cursor-agent, agy-agent, agency:unity-specialist)
last_agent: null

# Host that last wrote this file (e.g. cursor, antigravity, other)
last_ide: null

# ID only — resolve objective/criteria in 50_ROADMAP.md
current_milestone: null
```

New:
```yaml
schema_version: 3

# ISO date of last SHUTDOWN update (YYYY-MM-DD)
last_updated: null

# Who last wrote this file (e.g. cursor-agent, agy-agent, agency:unity-specialist)
last_agent: null

# Host that last wrote this file (e.g. cursor, antigravity, other)
last_ide: null

# ID only — resolve objective/criteria in 50_ROADMAP.md
current_milestone: null

# Relative path to the active implementation plan while executing, or null
active_plan: null
```

In `templates/brain/50_ROADMAP.md`, replace lines 35-41:

Old:
```markdown
- **Status:** planned
- **Objective:** _TBD_
- **Success criteria:**
  - _TBD_
- **Children:** _TBD_
- **Done when:** _TBD_
```

New:
```markdown
- **Status:** planned
- **Objective:** _TBD_
- **Deliverables:**
  - _TBD_
- **Completion criteria:**
  - _TBD_
- **Dependencies:** none
- **Systems:** _TBD_
```

- [ ] **Step 2: Update `brain/20_PROGRESS.yaml`**

In `brain/20_PROGRESS.yaml`:
1. Change `schema_version: 2` to `schema_version: 3`.
2. Right below `current_milestone: M3`, add:
   ```yaml
   # Relative path to the active implementation plan while executing, or null
   active_plan: "docs/superpowers/plans/2026-12-12-genos-workflow-hardening.md"
   ```

- [ ] **Step 3: Update `brain/50_ROADMAP.md`**

In `brain/50_ROADMAP.md`:
1. Convert every bare `[[DEC-0XX]]` in M2 Deliverables (lines 57-69) to `[[30_DECISIONS|DEC-0XX]]` (for `DEC-001` through `DEC-013`).
2. Add `- **Completion criteria:**` to M4 (after `- **Deliverables:**` in `## M4 — Package Distribution & CLI Bootstrapping`):
   ```markdown
   - **Completion criteria:**
     - Running the CLI initializer in a fresh directory scaffolds `brain/` from `templates/brain/` and passes `doctor.py --template`.
     - IDE discovery files (`.cursor`, `CLAUDE.md`, `AGENTS.md`) are wired for both root and sidecar installs.
   ```

- [ ] **Step 4: Reorder DEC-002 and fix bare `[[DEC-XXX]]` links in `brain/30_DECISIONS.md`**

In `brain/30_DECISIONS.md`:
1. Replace every bare `[[DEC-0XX]]` (including inside backticks on lines 106, 108, 123, and line 98) with `[[30_DECISIONS|DEC-0XX]]` (removing backticks around wikilinks so Obsidian indexes them).
2. Move the entire `### DEC-002: Timeless 3-Tier Model Guidance` section so it sits **below** `### DEC-003` and **above** `### DEC-001` (making the Decisions log strictly newest-first from `DEC-014` down to `DEC-001`).

- [ ] **Step 5: Update `brain/systems/*.md`**

In `brain/systems/Kernel.md`, `brain/systems/Updater.md`, `brain/systems/Skills.md`, and `brain/systems/Workforce.md`:
1. Convert every bare `[[DEC-0XX]]` to `[[30_DECISIONS|DEC-0XX]]`.
2. In `brain/systems/Kernel.md`:
   - Line 16: update sidecar git isolation wording to note that `brain/`, `.gitignore`, and runtime kernel files (`AGENTS.md`, `CHANGELOG.md`, `LICENSE`, `THIRD_PARTY_NOTICES.md`, `guides/`, `integrations/`, `profiles/`) are tracked on downstream clones while setup scaffolding (`templates/`, `README.md`) stays untracked (`[[30_DECISIONS|DEC-011]]`, `[[30_DECISIONS|DEC-014]]`).
   - Under `## Runtime References`, add `- \`guides/scripts/doctor.py\`: Deterministic Project Brain validator backing Doctor and SHUTDOWN Sanity Gate.` and `- \`CHANGELOG.md\`: Framework version release history.`
   - Line 35 invariant: update to match `[[30_DECISIONS|DEC-014]]`.
3. In `brain/systems/Updater.md`:
   - Line 15 & 31: note `[[30_DECISIONS|DEC-014]]` alongside `[[30_DECISIONS|DEC-011]]`, and mention shielding of Agency Agents carrying `<!-- genos:agency-agent` provenance.
   - Under `## Runtime References`, add `- \`guides/scripts/doctor.py\`: Deterministic post-upgrade validator.` and `- \`CHANGELOG.md\`: Release notes surfaced during Upgrade Plan review.`

- [ ] **Step 6: Deduplicate `guides/plans/`**

Run:
```bash
git mv guides/plans/2026-11-10-self-hosting-genos-plan.md docs/superpowers/plans/2026-11-10-self-hosting-genos.md
git rm guides/plans/2026-11-10-agency-agents-auto-installer-plan.md guides/plans/2026-11-10-graphify-code-topology-plan.md guides/plans/2026-11-10-verify-plan-update-plan.md guides/plans/2026-11-12-workforce-gap-and-lifecycle-routing-plan.md
```
Confirm `guides/plans/` no longer exists on disk.

- [ ] **Step 7: Verify both real brain and template brain with `doctor.py` and commit**

Run:
```bash
python guides/scripts/doctor.py brain --repo-root .
python guides/scripts/doctor.py templates/brain --template
```
Expected: both print `OK: ... is healthy.` and exit `0`.

```bash
git add templates/brain/ brain/ docs/superpowers/plans/2026-11-10-self-hosting-genos.md
git commit -m "fix(brain): standardize schemas, resolve obsidian DEC links, deduplicate plans"
```

---

### Task 7: Full End-to-End Verification & M3 SHUTDOWN

**Files:**
- Modify: `brain/50_ROADMAP.md` (M3 `done`, M4 `active`)
- Modify: `brain/20_PROGRESS.yaml` (`current_milestone: M4`, `active_plan: null`, `working_on: []`, `last_agent`, `last_ide`, `session_summary`)

- [ ] **Step 1: Run every M3 completion criterion check**

Run:
```bash
python -m pytest guides/scripts -q
python guides/scripts/doctor.py brain --repo-root .
python guides/scripts/doctor.py templates/brain --template
python -c "import re, sys; from pathlib import Path; sys.path.insert(0, 'guides/scripts'); import install_agent; cat = set(install_agent.list_catalog()); ids = sorted({m for p in Path('profiles').glob('*/profile.yaml') for m in re.findall(r'id:\s*\"([^\"]+/[^\"]+)\"', p.read_text(encoding='utf-8'))}); missing = [i for i in ids if i not in cat]; assert not missing, missing; bare = [str(p) for p in Path('brain').rglob('*.md') if '[[DEC-' in p.read_text(encoding='utf-8')]; assert not bare, bare; assert 'Framework Version:** 3.3' in Path('AGENTS.md').read_text(encoding='utf-8'); assert '## 3.3' in Path('CHANGELOG.md').read_text(encoding='utf-8'); print('ALL M3 CRITERIA PASSED')"
```
Expected: `27 passed`, both `doctor.py` calls print `OK:`, and `ALL M3 CRITERIA PASSED`.

- [ ] **Step 2: Execute M3 SHUTDOWN**

1. In `brain/50_ROADMAP.md`:
   - Index table: change `| M3 | — | active | Workflow Hardening |` → `| M3 | — | done | Workflow Hardening |`
   - Index table: change `| M4 | — | planned | Package Distribution & CLI Bootstrapping |` → `| M4 | — | active | Package Distribution & CLI Bootstrapping |`
   - `## M3 — Workflow Hardening`: change `- **Status:** active` → `- **Status:** done`
   - `## M4 — Package Distribution & CLI Bootstrapping`: change `- **Status:** planned` → `- **Status:** active`
2. In `brain/20_PROGRESS.yaml`:
   - `last_updated`: today's ISO date (`"2026-12-12"` or current date)
   - `last_agent`: `claude-code` (or actual agent used)
   - `last_ide`: `claude-desktop`
   - `current_milestone: M4`
   - `active_plan: null`
   - `systems_in_scope: [Kernel, Updater, Skills, Workforce]`
   - `working_on: []`
   - `known_issues: []`
   - `blocked: []`
   - `session_summary`: concise, quoted summary stating M3 Workflow Hardening completed (all 27 tests passing, `doctor.py` green on `brain` and `templates/brain`, profiles verified against live catalog, `AGENTS.md` v3.3 + `CHANGELOG.md` + `templates/sidecar.gitignore` DEC-014 shipped) and M4 activated.

- [ ] **Step 3: Re-run Sanity Gate (`doctor.py`) and commit**

Run:
```bash
python guides/scripts/doctor.py brain --repo-root .
```
Expected: `OK: ... is healthy.` (exit `0`).

```bash
git add brain/50_ROADMAP.md brain/20_PROGRESS.yaml
git commit -m "chore(brain): complete M3 Workflow Hardening and activate M4"
```
