import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
import urllib.error
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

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

    def test_null_with_trailing_comment_is_null(self):
        self.assertIsNone(doctor.parse_progress("blocked: null  # keep me\n")["blocked"])
        self.assertEqual(doctor.parse_progress("blocked: []  # keep me\n")["blocked"], [])

    def test_comments_respect_quotes_and_tabs(self):
        parse = doctor.parse_progress
        self.assertEqual(parse('known_issues: ["Bug #12 crash"]\n')["known_issues"], ["Bug #12 crash"])
        self.assertEqual(parse('known_issues: [a, "b # c"]  # note\n')["known_issues"], ["a", "b # c"])
        self.assertIsNone(parse("blocked:  # todo\n")["blocked"])
        self.assertIsNone(parse("blocked: null\t# x\n")["blocked"])
        self.assertEqual(parse("session_summary: Fixed Bob's bug # note\n")["session_summary"], "Fixed Bob's bug")
        self.assertEqual(parse("working_on:\n  - \"Task #3 (owner: a@b)\"  # c\n")["working_on"], ["Task #3 (owner: a@b)"])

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

    def test_active_milestone_needs_real_completion_criteria(self):
        # TASK-006: the label alone is not enough for the active milestone.
        for empty in ("- **Completion criteria:**\n", "- **Completion criteria:** _TBD_\n", "- **Completion criteria:**\n  - _TBD_\n"):
            with self.subTest(empty=empty):
                (self.brain / "50_ROADMAP.md").write_text(ROADMAP, encoding="utf-8")
                self.edit("50_ROADMAP.md", "- **Completion criteria:**\n  - Tests pass.\n", empty)
                self.assertIn("50_ROADMAP.md: active milestone M1 has empty or _TBD_ '- **Completion criteria:**'", doctor.run(self.brain))

    def test_criteria_items_formats(self):
        # TASK-006: real criteria in any common Markdown shape count; empty or TBD-only ones do not.
        real = {
            "canonical": "- **Completion criteria:**\n  - Tests pass.\n- **Dependencies:** none",
            "inline": "- **Completion criteria:** Tests pass.\n- **Dependencies:** none",
            "label is the last line": "- **Status:** active\n- **Completion criteria:** Tests pass.",
            "star bullets": "- **Completion criteria:**\n    * Tests pass.\n",
            "blank line, column-0 bullets": "- **Completion criteria:**\n\n- Tests pass.\n- **Dependencies:** none",
            "column-0 bold criterion": "- **Completion criteria:**\n\n- **All** tests pass.\n- **Dependencies:** none",
            "bold code criterion": "- **Completion criteria:**\n- **`doctor.py` exits 0** on brain/\n- **Dependencies:** none",
            "indented label": "  - **Completion criteria:**\n      - Tests pass.\n  - **Dependencies:** none",
            "TBD mixed with a real item": "- **Completion criteria:**\n  - _TBD_\n  - Tests pass.\n",
            "CRLF": "- **Completion criteria:**\r\n  - Tests pass.\r\n- **Dependencies:** none",
            "criterion starting with TBD": "- **Completion criteria:**\n  - TBD items are resolved.\n",
            "inline criterion starting with TBD": "- **Completion criteria:** TBD-tagged stubs are gone.\n",
            "label without a bullet": "**Completion criteria:**\n- Tests pass.\n",
            "plus-bullet label and items": "+ **Completion criteria:**\n  + Tests pass.\n",
            "numbered label and items": "1. **Completion criteria:**\n   1. Tests pass.\n",
            "column-0 bold-colon criteria": "- **Completion criteria:**\n- **Performance:** 60 fps.\n- **Stability:** no crash in soak.\n- **Dependencies:** none",
            "#42 is not a heading": "- **Completion criteria:**\n#42 fixed and released.\n",
            "label spacing variant": "- **Completion criteria :**\n  - Tests pass.\n",
        }
        empty = {
            "bare label": "- **Completion criteria:**\n- **Dependencies:** none",
            "inline _TBD_": "- **Completion criteria:** _TBD_\n- **Dependencies:** none",
            "HTML comment only": "- **Completion criteria:** <!-- fill in -->\n- **Dependencies:** none",
            "indented next field": "  - **Completion criteria:**\n    - _TBD_\n  - **Dependencies:** none",
            "tab-indented next field": "\t- **Completion criteria:**\n\t\t- _TBD_\n\t- **Dependencies:** none",
            "TBD variants": "- **Completion criteria:**\n  - _TBD_.\n  - `_TBD_`\n  - [ ] _TBD_\n  - _TBD_ (ask human)\n  - TBD\n  - *TBD*\n  - **TBD**\n",
        }
        for name, body in real.items():
            with self.subTest(real=name):
                self.assertTrue(doctor._criteria_items(body), body)
        # Unsure means pass: a label seen only in prose is not judged (None), never reported empty.
        self.assertIsNone(doctor._criteria_items("- **Objective:** Set the **Completion criteria:** later.\n- **Notes:** see **Completion criteria:** above"))
        # A criterion that happens to be named like a milestone field is not judged when that field follows for real.
        self.assertIsNone(doctor._criteria_items("- **Completion criteria:**\n- **Systems:** combat and save are integrated.\n- **Performance:** 60 fps.\n- **Dependencies:** M1\n- **Systems:** Combat, Save"))
        # The spaced label that _criteria_items accepts also satisfies the "lacks" check.
        spaced = ROADMAP.replace("- **Completion criteria:**\n  - Tests pass.", "- **Completion criteria :**\n  - Tests pass.")
        self.assertEqual(doctor.check_roadmap(spaced, "M1", False), [])
        for name, body in empty.items():
            with self.subTest(empty=name):
                self.assertEqual(doctor._criteria_items(body), [], body)

    def test_planned_milestone_may_have_tbd_criteria(self):
        self.edit("50_ROADMAP.md", "- **Completion criteria:**\n  - Released.\n", "- **Completion criteria:** _TBD_\n")
        self.assertEqual(doctor.run(self.brain), [])

    def test_decision_without_index_row(self):
        self.edit("30_DECISIONS.md", "- **Reason:** See [[Core]].\n", "- **Reason:** x\n\n### DEC-002: Second\n- **Status:** proposed\n")
        self.assertIn("30_DECISIONS.md: section DEC-002 has no Index row", doctor.run(self.brain))

    def test_duplicate_decision_ids_fail(self):
        # M10.1: two branches can both add DEC-002, and a merge keeps both.
        row = "| DEC-001 | accepted | 2026-12-12 | First |\n"
        self.edit("30_DECISIONS.md", row, row + "| DEC-002 | accepted | 2026-12-18 | Alice |\n| DEC-002 | accepted | 2026-12-18 | Bob |\n")
        with (self.brain / "30_DECISIONS.md").open("a", encoding="utf-8") as handle:
            handle.write("\n### DEC-002: Alice\n- **Status:** accepted\n\n### DEC-002: Bob\n- **Status:** accepted\n")
        self.assertEqual(doctor.run(self.brain), [
            "30_DECISIONS.md: DEC-002 has 2 Index rows; IDs must be unique, so delete the stale copy or renumber the entry that has not been merged yet",
            "30_DECISIONS.md: DEC-002 has 2 sections; IDs must be unique, so delete the stale copy or renumber the entry that has not been merged yet",
        ])

    def test_duplicate_milestone_ids_fail(self):
        row = "| M2 | — | planned | Second |\n"
        self.edit("50_ROADMAP.md", row, row + "| M2 | — | planned | Other second |\n")
        with (self.brain / "50_ROADMAP.md").open("a", encoding="utf-8") as handle:
            handle.write("\n---\n\n## M2 — Other second\n\n- **Status:** planned\n- **Completion criteria:** _TBD_\n")
        self.assertEqual(doctor.run(self.brain), [
            "50_ROADMAP.md: M2 has 2 Index rows; IDs must be unique, so delete the stale copy or renumber the entry that has not been merged yet",
            "50_ROADMAP.md: M2 has 2 sections; IDs must be unique, so delete the stale copy or renumber the entry that has not been merged yet",
        ])

    def test_ids_repeated_outside_the_index_are_not_duplicates(self):
        with (self.brain / "30_DECISIONS.md").open("a", encoding="utf-8") as handle:
            handle.write("\n## Review log\n\n| ID | Status |\n|----|--------|\n| DEC-001 | accepted |\n\n```markdown\n### DEC-001: example\n- **Status:** accepted\n```\n\n<!--\n### DEC-001: old draft\n- **Status:** accepted\n-->\n")
        self.assertEqual(doctor.run(self.brain), [])

    def test_examples_in_blocks_are_not_duplicates(self):
        example = "### DEC-001: example\n- **Status:** accepted\n"
        for name, block in (
            ("tilde fence", f"~~~\n{example}~~~\n"),
            ("nested fence", f"````markdown\n```\n{example}```\n{example}````\n"),
            ("fence in a list item", f"- ```\n{example}  ```\n"),
            ("comment after text", f"Note <!-- old\n{example}-->\n"),
            ("unclosed comment", f"<!-- old\n{example}"),
            ("unclosed fence", f"```\n{example}"),
        ):
            with self.subTest(name):
                text = DECISIONS + "\n" + block
                (self.brain / "30_DECISIONS.md").write_text(text, encoding="utf-8")
                self.assertEqual(doctor.run(self.brain), [])

    def test_block_with_a_heading_inside_the_index_is_not_a_duplicate(self):
        row = "| DEC-001 | accepted | 2026-12-12 | First |\n"
        self.edit("30_DECISIONS.md", row, row + f"\n<!--\n{row}## Old\n-->\n")
        self.assertEqual(doctor.run(self.brain), [])

    def test_comment_marker_in_inline_code_hides_nothing(self):
        text = BACKLOG.replace("## Todo\n\n", "## Todo\n\n- [TASK-001] Mention `<!--`\n- [TASK-002] Alice\n- [TASK-002] Bob\n- [TASK-003] Mention `-->`\n\n")
        (self.brain / "40_BACKLOG.md").write_text(text, encoding="utf-8")
        self.assertEqual(len(doctor.run(self.brain)), 1)

    def test_index_split_into_two_tables_passes(self):
        row = "| M2 | — | planned | Second |\n"
        self.edit("50_ROADMAP.md", row, "\n### Planned\n\n| ID | Parent | Status | Title |\n|----|--------|--------|-------|\n" + row)
        self.assertEqual(doctor.run(self.brain), [])

    def test_tables_are_not_judged_without_an_index_heading(self):
        self.edit("30_DECISIONS.md", "## Index", "## Decision Index")
        with (self.brain / "30_DECISIONS.md").open("a", encoding="utf-8") as handle:
            handle.write("\n## Review log\n\n| DEC-001 | accepted | 2026-12-12 | First |\n")
        self.assertEqual(doctor.run(self.brain), [])

    def test_duplicate_task_ids_fail(self):
        for name, todo, done in (
            ("same column", "- [TASK-001] Alice\n- [TASK-001] Bob\n", ""),
            ("resurrected by a merge", "- [TASK-001] Alice\n", "- [TASK-001] Alice. Done\n"),
            ("checkbox item", "- [ ] [TASK-001] Alice\n* [TASK-001] Bob\n", ""),
        ):
            with self.subTest(name):
                text = BACKLOG.replace("## Todo\n\n", f"## Todo\n\n{todo}\n").replace("## Done\n\n", f"## Done\n\n{done}\n")
                (self.brain / "40_BACKLOG.md").write_text(text, encoding="utf-8")
                self.assertEqual(doctor.run(self.brain), [
                    "40_BACKLOG.md: TASK-001 is listed 2 times; IDs must be unique, so delete the stale copy or renumber the entry that has not been merged yet",
                ])

    def test_task_mentions_are_not_duplicates(self):
        text = BACKLOG.replace("## Todo\n\n", "## Todo\n\n- [TASK-001] One\n  - [TASK-001] a note under it\n- [TASK-002] After TASK-001, see [TASK-001]\n<!-- - [TASK-002] example -->\n\n")
        (self.brain / "40_BACKLOG.md").write_text(text, encoding="utf-8")
        self.assertEqual(doctor.run(self.brain), [])

    def test_same_system_name_in_two_places_fails(self):
        # TASK-022: the second file silently replaced the first one's Runtime References.
        for folder, name, listed in (("combat", "Core.md", "combat/Core.md, Core.md"), ("ui", "core.md", "Core.md, ui/core.md")):
            with self.subTest(listed):
                other = self.brain / "systems" / folder
                other.mkdir()
                (other / name).write_text("# Core\n", encoding="utf-8")
                self.assertEqual(doctor.run(self.brain), [f"brain/systems: {listed} share one name; system names must be unique, so rename one"])
                shutil.rmtree(other)

    def test_directory_named_like_a_system_is_not_a_duplicate(self):
        (self.brain / "systems" / "combat" / "Core.md").mkdir(parents=True)
        self.assertEqual(doctor.check_systems(self.brain, ["Core"]), [])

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

    def test_roster_names_are_the_code_spans_leading_the_bullet(self):
        # TASK-009 F11: a cold-start agent's entry without a colon named its file paths, and doctor took them for agents.
        text = (
            "## Milestone Agents\n"
            "- `security-appsec-engineer` (M1) — Agency `security/security-appsec-engineer`; "
            "definition at `.agents/skills/security-appsec-engineer/SKILL.md`. Reviews `hello.py`.\n"
            "## Core Agents\n"
            "- `genos-kickoff`, `genos-shutdown` and `genos-doctor`: lifecycle commands, not `hello.py`.\n"
            "- `engineering/engineering-devops-automator.md` (Agency Agents): release pipelines.\n"
            "- Superpowers `ignored-prose-name` is not a leading name.\n"
        )
        self.assertEqual(
            doctor.roster_names(text),
            ["security-appsec-engineer", "genos-kickoff", "genos-shutdown", "genos-doctor", "engineering-devops-automator"],
        )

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

    def test_schema_version_missing_or_wrong(self):
        self.edit("20_PROGRESS.yaml", "schema_version: 3\n", "")
        self.assertIn("20_PROGRESS.yaml: missing 'schema_version' (expected 3)", doctor.run(self.brain))
        self.edit("20_PROGRESS.yaml", "# comment line\n", "# comment line\nschema_version: 2\n")
        self.assertIn("20_PROGRESS.yaml: schema_version is '2', expected 3", doctor.run(self.brain))

    def test_empty_brain_is_notice_not_failure(self):
        self.edit("00_PROJECT.md", "A thing.", "_TBD_")
        self.edit("20_PROGRESS.yaml", "current_milestone: M1", "current_milestone: null")
        self.assertTrue(doctor.is_empty_brain(self.brain))
        self.assertEqual(doctor.run(self.brain), [])
        out = io.StringIO()
        with redirect_stdout(out):
            code = doctor.main([str(self.brain)])
        self.assertEqual(code, 0)
        self.assertIn("NOTICE: Empty Brain", out.getvalue())

    def test_template_vision_with_html_comment_is_empty(self):
        self.edit("00_PROJECT.md", "A thing.", "_TBD_\n\n<!-- What the project is trying to achieve. -->")
        self.assertTrue(doctor.is_empty_brain(self.brain))

    def test_roster_skipped_with_notice_when_no_discovery_dirs(self):
        import shutil
        shutil.rmtree(self.root / ".agents")
        self.assertEqual(doctor.run(self.brain), [])
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(doctor.main([str(self.brain)]), 0)
        self.assertIn("NOTICE: roster check skipped", out.getvalue())

    def test_null_milestone_still_fails_when_brain_is_initialized(self):
        self.edit("20_PROGRESS.yaml", "current_milestone: M1", "current_milestone: null")
        self.assertFalse(doctor.is_empty_brain(self.brain))
        self.assertIn("20_PROGRESS.yaml: current_milestone is null outside template mode", doctor.run(self.brain))


class TestFix(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.brain = make_brain(Path(self._tmp.name))

    def tearDown(self):
        self._tmp.cleanup()

    def edit(self, name: str, old: str, new: str):
        path = self.brain / name
        text = path.read_text(encoding="utf-8")
        self.assertIn(old, text)
        path.write_text(text.replace(old, new), encoding="utf-8")

    def test_adds_missing_keys_and_nulls_lists(self):
        self.edit("20_PROGRESS.yaml", "active_plan: null\n", "")
        self.edit("20_PROGRESS.yaml", "blocked: []", "blocked: null  # keep me")
        self.edit("20_PROGRESS.yaml", "known_issues: []\n", "")
        changes = doctor.fix(self.brain)
        self.assertEqual(len(changes), 3)
        text = (self.brain / "20_PROGRESS.yaml").read_text(encoding="utf-8")
        self.assertIn("blocked: []  # keep me", text)
        self.assertIn("\nactive_plan: null\n", text)
        self.assertIn("\nknown_issues: []\n", text)
        self.assertEqual(doctor.run(self.brain), [])

    def test_null_list_keeps_tab_comment(self):
        self.edit("20_PROGRESS.yaml", "blocked: []", "blocked: null\t# keep me")
        self.assertEqual(doctor.fix(self.brain), ["20_PROGRESS.yaml: set 'blocked' to []"])
        self.assertIn("blocked: []\t# keep me", (self.brain / "20_PROGRESS.yaml").read_text(encoding="utf-8"))

    def test_bare_key_without_items_becomes_empty_list(self):
        self.edit("20_PROGRESS.yaml", "working_on: []", "working_on:")
        doctor.fix(self.brain)
        self.assertIn("working_on: []", (self.brain / "20_PROGRESS.yaml").read_text(encoding="utf-8"))

    def test_converts_bare_decision_links_only(self):
        core = self.brain / "systems" / "Core.md"
        core.write_text("See [[DEC-001]] and [[DEC-001|alias]].\n", encoding="utf-8")
        changes = doctor.fix(self.brain)
        self.assertEqual(changes, ["systems/Core.md: converted 1 bare decision link(s)"])
        self.assertEqual(core.read_text(encoding="utf-8"), "See [[30_DECISIONS|DEC-001]] and [[DEC-001|alias]].\n")

    def test_never_touches_non_mechanical_issues(self):
        self.edit("20_PROGRESS.yaml", "current_milestone: M1", "current_milestone: M9")
        self.edit("50_ROADMAP.md", "| M1 | — | active |", "| M1 | — | done |")
        before = {p: p.read_bytes() for p in self.brain.rglob("*") if p.is_file()}
        self.assertEqual(doctor.fix(self.brain), [])
        self.assertEqual(before, {p: p.read_bytes() for p in self.brain.rglob("*") if p.is_file()})
        self.assertTrue(doctor.run(self.brain))

    def test_unparseable_progress_is_left_alone(self):
        path = self.brain / "20_PROGRESS.yaml"
        path.write_text("session_summary: Did things: all of them\n", encoding="utf-8")
        self.assertEqual(doctor.fix(self.brain), [])
        self.assertEqual(path.read_text(encoding="utf-8"), "session_summary: Did things: all of them\n")

    def test_idempotent_and_preserves_crlf(self):
        path = self.brain / "20_PROGRESS.yaml"
        path.write_bytes(path.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n").replace(b"active_plan: null\r\n", b""))
        self.assertEqual(len(doctor.fix(self.brain)), 1)
        self.assertEqual(doctor.fix(self.brain), [])
        raw = path.read_bytes()
        self.assertIn(b"active_plan: null\r\n", raw)
        self.assertNotIn(b"\n", raw.replace(b"\r\n", b""))

    def test_cli_fix_flag(self):
        self.edit("20_PROGRESS.yaml", "active_plan: null\n", "")
        out = io.StringIO()
        with redirect_stdout(out):
            code = doctor.main([str(self.brain), "--fix"])
        self.assertEqual(code, 0)
        self.assertIn("FIXED: 20_PROGRESS.yaml: added missing key 'active_plan'", out.getvalue())


class TestBudget(unittest.TestCase):
    ROADMAP_KEY = "50_ROADMAP.md (Index + current milestone)"
    DECISIONS_KEY = "30_DECISIONS.md (Index + proposed)"

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.brain = make_brain(self.root)
        (self.brain.parent / "AGENTS.md").write_bytes(b"# Kernel\n")  # bytes: exact on every OS

    def tearDown(self):
        self._tmp.cleanup()

    def pieces(self):
        overhead, systems = doctor.boot_read_set(self.brain)
        return dict(overhead), dict(systems)

    def replace_in(self, name: str, old: str, new: str):
        path = self.brain / name
        text = path.read_text(encoding="utf-8")
        self.assertIn(old, text)
        path.write_text(text.replace(old, new), encoding="utf-8")

    def test_roadmap_slice_is_index_plus_current_milestone(self):
        roadmap = self.pieces()[0][self.ROADMAP_KEY]
        self.assertIn("## Index", roadmap)
        self.assertIn("## M1 — First", roadmap)
        self.assertNotIn("## Suggested sequence", roadmap)
        self.assertNotIn("## M2 — Second", roadmap)

    def test_roadmap_slice_includes_parent_milestone(self):
        self.replace_in(
            "50_ROADMAP.md",
            "| M2 | — | planned | Second |",
            "| M2 | — | planned | Second |\n| M1.1 | M1 | active | Child |",
        )
        path = self.brain / "50_ROADMAP.md"
        path.write_text(
            path.read_text(encoding="utf-8")
            + "\n---\n\n## M1.1 — Child\n\n- **Status:** active\n- **Completion criteria:**\n  - Done.\n",
            encoding="utf-8",
        )
        self.replace_in("20_PROGRESS.yaml", "current_milestone: M1\n", "current_milestone: M1.1\n")
        roadmap = self.pieces()[0][self.ROADMAP_KEY]
        self.assertIn("## M1.1 — Child", roadmap)
        self.assertIn("## M1 — First", roadmap)
        self.assertNotIn("## M2 — Second", roadmap)

    def test_decisions_slice_is_index_plus_proposed_only(self):
        decisions = self.pieces()[0][self.DECISIONS_KEY]
        self.assertIn("| DEC-001 | accepted |", decisions)
        self.assertNotIn("### DEC-001: First", decisions)
        self.replace_in("30_DECISIONS.md", "- **Status:** accepted", "- **Status:** proposed")
        decisions = self.pieces()[0][self.DECISIONS_KEY]
        self.assertIn("### DEC-001: First", decisions)
        self.assertNotIn("## Template", decisions)

    def test_systems_in_scope_are_reported_not_counted(self):
        overhead, systems = self.pieces()
        self.assertEqual(list(systems), ["systems/Core.md"])
        self.assertNotIn("systems/Core.md", overhead)
        self.assertEqual(overhead["AGENTS.md"], "# Kernel\n")
        self.assertIn("## Vision", overhead["00_PROJECT.md"])

    def test_sizes_ignore_crlf_line_endings(self):
        def total():
            overhead, _ = doctor.boot_read_set(self.brain)
            return sum(len(text.encode("utf-8")) for _, text in overhead)

        lf = total()
        (self.brain.parent / "AGENTS.md").write_bytes(b"# Kernel\r\n")
        path = self.brain / "00_PROJECT.md"
        path.write_bytes(path.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))
        self.assertEqual(total(), lf)

    def test_backtick_proposed_status_is_included(self):
        self.replace_in("30_DECISIONS.md", "- **Status:** accepted", "- **Status:** `proposed`")
        self.assertIn("### DEC-001: First", self.pieces()[0][self.DECISIONS_KEY])

    def test_decisions_without_index_are_counted_once(self):
        self.replace_in("30_DECISIONS.md", "## Index\n", "## Overview\n")
        self.replace_in("30_DECISIONS.md", "- **Status:** accepted", "- **Status:** proposed")
        decisions = self.pieces()[0][self.DECISIONS_KEY]
        self.assertEqual(decisions.count("### DEC-001: First"), 1)

    def test_parent_comes_from_index_rows_only(self):
        path = self.brain / "50_ROADMAP.md"
        path.write_text(
            path.read_text(encoding="utf-8") + "\n| M1 | M2 | note |\n",
            encoding="utf-8",
        )
        self.assertNotIn("## M2 — Second", self.pieces()[0][self.ROADMAP_KEY])

    def test_category_subfolder_system_is_found(self):
        (self.brain / "systems" / "Core.md").unlink()
        (self.brain / "systems" / "core").mkdir()
        (self.brain / "systems" / "core" / "Core.md").write_text("# Core\n", encoding="utf-8")
        self.assertEqual(list(self.pieces()[1]), ["systems/core/Core.md"])

    def test_check_budget_fails_only_over_limit(self):
        overhead, _ = doctor.boot_read_set(self.brain)
        total = sum(len(text.encode("utf-8")) for _, text in overhead)
        self.assertEqual(doctor.check_budget(self.brain, total)[1], [])
        self.assertEqual(len(doctor.check_budget(self.brain, total - 1)[1]), 1)

    def test_cli_budget_flag(self):
        out = io.StringIO()
        with redirect_stdout(out):
            code = doctor.main([str(self.brain), "--budget", "10", "--repo-root", str(self.root)])
        self.assertEqual(code, 1)
        self.assertIn("over the 10-byte budget", out.getvalue())
        self.assertIn("BOOT:", out.getvalue())
        with redirect_stdout(io.StringIO()):
            self.assertEqual(doctor.main([str(self.brain), "--budget", "--repo-root", str(self.root)]), 0)


class TestCoverage(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name).resolve()
        self.git("init", "-q")
        self.brain = make_brain(self.root)
        (self.brain.parent / "AGENTS.md").write_bytes(b"# Kernel\n")

    def tearDown(self):
        self._tmp.cleanup()

    def git(self, *args):
        subprocess.run(["git", "-C", str(self.root), *args], check=True, capture_output=True)

    def track(self, *paths, add=True):
        for rel in paths:
            f = self.root / rel
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text("x = 1\n", encoding="utf-8")
            if add:
                self.git("add", "-f", rel)

    def system(self, refs: str, name: str = "Core"):
        (self.brain / "systems" / f"{name}.md").write_text(f"# {name}\n\n## Runtime References\n{refs}\n\n## Notes\n- `zzz/` is prose.\n", encoding="utf-8")

    def excluded(self, body: str):
        readme = self.brain / "systems" / "README.md"
        readme.write_text(readme.read_text(encoding="utf-8") + f"\n## Excluded Paths\n{body}\n", encoding="utf-8")

    def cov(self):
        return doctor.coverage(self.brain, self.root)

    def main(self, *extra):
        out = io.StringIO()
        with redirect_stdout(out):
            code = doctor.main([str(self.brain), "--coverage", "--repo-root", str(self.root), *extra])
        return code, out.getvalue()

    def test_mapped_areas_pass(self):
        self.track("api/routes.py", "src/core/engine.py")
        self.system("- `api/`\n- src/core/engine.py: the engine")
        self.assertEqual(self.cov(), ([], ["OK: coverage: 2 source areas mapped"]))
        code, out = self.main()
        self.assertEqual(code, 0, out)
        self.assertIn("OK: coverage: 2 source areas mapped", out)

    def test_unmapped_area_fails_and_is_listed(self):
        self.track("api/routes.py", "src/billing/pay.py")
        self.system("- `api/`")
        issues, _ = self.cov()
        self.assertEqual(len(issues), 1)
        self.assertIn("src/billing/", issues[0])
        self.assertNotIn("api/", issues[0])
        code, out = self.main()
        self.assertEqual(code, 1)
        self.assertIn("FAIL: ", out)
        self.assertIn("src/billing/", out)

    def test_excluded_path_with_reason_counts_as_covered(self):
        self.track("api/routes.py", "vendor/lib/x.py")
        self.system("- `api/`")
        self.excluded("- `vendor/`: third-party")
        self.assertEqual(self.cov(), ([], ["OK: coverage: 2 source areas: 1 mapped, 1 excluded"]))

    def test_ok_line_separates_mapped_from_excluded(self):
        self.track("api/a.py", "web/b.py", "vendor/c.py", "gen/d.py")
        self.system("- `api/`\n- `web/`")
        self.excluded("- `vendor/`: third-party\n- `gen/`: generated")
        self.assertEqual(self.cov(), ([], ["OK: coverage: 4 source areas: 2 mapped, 2 excluded"]))

    def test_container_own_area_is_named_as_its_direct_files(self):
        self.track("src/main.rs", "src/core/x.rs")
        self.system("- `src/core/`")
        issues, _ = self.cov()
        self.assertEqual(len(issues), 1)
        self.assertTrue(issues[0].endswith("src/ (files directly in it)"), issues[0])
        self.assertNotIn("src/core/", issues[0])

    def test_container_own_area_is_covered_only_by_its_direct_files(self):
        self.track("src/main.rs", "src/core/x.rs")
        for ref, covered in (("src/main.rs", True), ("`src/`", True), ("src/core/x.rs", False)):
            with self.subTest(ref=ref):
                self.system(f"- {ref}\n- `src/core/`")
                self.assertEqual(self.cov()[0] == [], covered)

    def test_excluded_path_without_reason_fails(self):
        self.track("api/routes.py", "vendor/x.py")
        self.system("- `api/`")
        self.excluded("- vendor/\n- `gen/`:   ")
        issues, _ = self.cov()
        joined = "\n".join(issues)
        self.assertIn("vendor/", joined)
        self.assertIn("gen/", joined)
        self.assertIn("reason is missing", joined)

    def test_tbd_and_comment_exclusions_are_ignored(self):
        self.track("api/routes.py")
        self.system("- `api/`")
        self.excluded("- _TBD_ <!-- path: reason -->\n<!-- - hidden/: nope -->")
        self.assertEqual(self.cov()[0], [])

    def test_ignored_files_and_dirs_are_not_areas(self):
        (self.root / ".gitignore").write_text("ignored_dir/\nignored_root.py\n*.gen.py\n", encoding="utf-8")
        self.git("add", ".gitignore")
        self.track(
            "genOS/tools/t.py", ".agents/skills/s.py", ".cursor/rules/r.py", ".github/workflows/ci.py",
            "docs/guide.md", "docs/img/a.png",
        )
        self.track(
            "ignored_dir/x.py", "ignored_root.py", "api/out.gen.py",
            "node_modules/pkg/index.js", "__pycache__/mod.py", ".venv/lib/site.py",
            add=False,
        )
        self.system("- _TBD_")
        self.assertEqual(self.cov(), ([], ["OK: coverage: 0 source areas mapped"]))

    def test_root_level_tracked_and_untracked_code_files_are_areas(self):
        self.track("top.py")
        self.track("cli.py", add=False)
        self.system("- _TBD_")
        issues, _ = self.cov()
        self.assertEqual(len(issues), 1)
        self.assertIn("cli.py", issues[0])
        self.assertIn("top.py", issues[0])

        # Mapping top.py in Runtime References and excluding cli.py with a reason passes
        self.system("- `top.py`")
        self.excluded("- `cli.py`: local scratch runner")
        self.assertEqual(self.cov(), ([], ["OK: coverage: 2 source areas: 1 mapped, 1 excluded"]))

    def test_repo_with_only_root_source_file_is_not_empty_and_dot_covers_it(self):
        self.track("main.py")
        self.system("- _TBD_")
        issues, _ = self.cov()
        self.assertEqual(len(issues), 1)
        self.assertTrue(issues[0].endswith("main.py"), issues[0])
        self.system("- `./`")
        self.assertEqual(self.cov(), ([], ["OK: coverage: 1 source areas mapped"]))

    def test_untracked_non_ignored_directory_is_an_area(self):
        self.track("scratch/untracked.py", add=False)
        self.system("- _TBD_")
        issues, _ = self.cov()
        self.assertEqual(len(issues), 1)
        self.assertTrue(issues[0].endswith("scratch/"), issues[0])
        self.system("- `scratch/`")
        self.assertEqual(self.cov(), ([], ["OK: coverage: 1 source areas mapped"]))

    def test_coverage_from_subdirectory_repo_root_uses_toplevel_paths(self):
        self.track("app.py", "api/x.py")
        self.system("- _TBD_")
        issues, _ = doctor.coverage(self.brain, self.root / "api")
        self.assertEqual(len(issues), 1)
        self.assertIn("app.py", issues[0])
        self.assertIn("api/", issues[0])
        self.system("- `app.py`\n- `api/`")
        self.assertEqual(doctor.coverage(self.brain, self.root / "api"), ([], ["OK: coverage: 2 source areas mapped"]))

    def test_backticked_dot_covers_container_dir_direct_files(self):
        self.track("src/main.rs", "src/core/x.rs", "app.py")
        self.system("- _TBD_")
        self.assertIn("src/ (files directly in it)", self.cov()[0][0])
        self.system("- `.`")
        self.assertEqual(self.cov()[0], [])

    def test_bare_prose_dot_slash_does_not_map_whole_repo(self):
        self.track("api/x.py", "app.py")
        self.system("- _TBD_\nPaths are relative to ./ in this repo.")
        issues, _ = self.cov()
        self.assertEqual(len(issues), 1)
        self.assertIn("api/", issues[0])
        self.system("- `./`")
        self.assertEqual(self.cov()[0], [])

    def test_excluded_dot_without_reason_hint_is_backticked(self):
        self.track("api/x.py")
        self.system("- _TBD_")
        self.excluded("- `.`")
        self.assertIn("'- `.`: <reason>'", "\n".join(self.cov()[0]))

    def test_root_layout_ignores_only_genos_scripts(self):
        shutil.rmtree(self.root / "genOS")
        brain = self.root / "brain"
        (brain / "systems").mkdir(parents=True)
        self.track("guides/scripts/a.py", "app/main.py")
        (brain / "systems" / "Core.md").write_text("## Runtime References\n- app/\n", encoding="utf-8")
        self.assertEqual(doctor.coverage(brain, self.root), ([], ["OK: coverage: 1 source areas mapped"]))

    def test_root_layout_project_integrations_directory_is_an_area(self):
        shutil.rmtree(self.root / "genOS")
        brain = self.root / "brain"
        (brain / "systems").mkdir(parents=True)
        self.track("guides/scripts/a.py", "integrations/slack.py", "app/main.py")
        (brain / "systems" / "Core.md").write_text("## Runtime References\n- app/\n", encoding="utf-8")
        issues, _ = doctor.coverage(brain, self.root)
        self.assertEqual(len(issues), 1)
        self.assertTrue(issues[0].endswith("integrations/"), issues[0])

    def test_exclusion_covers_only_the_area_it_names_exactly(self):
        self.track("api/server.py", "api/gen_pb2.py")
        self.system("- _TBD_")
        self.excluded("- `api/gen_pb2.py`: generated")
        issues, _ = self.cov()
        self.assertEqual(len(issues), 1)
        self.assertTrue(issues[0].endswith("api/"), issues[0])

    def test_excluded_entry_with_trailing_note_parses_the_path(self):
        self.track("vendor/a.py")
        self.system("- _TBD_")
        self.excluded("- `vendor/` (third-party): bundled")
        self.assertEqual(self.cov()[0], [])

    def test_excluded_entry_as_markdown_link_parses_the_path(self):
        self.track("vendor/a.py")
        self.system("- _TBD_")
        self.excluded("- [vendor](vendor/): bundled")
        self.assertEqual(self.cov()[0], [])

    def test_excluded_bare_path_ignores_code_and_links_in_its_reason(self):
        self.track("gen/a.py")
        self.track("vendor/b.py")
        self.system("- _TBD_")
        self.excluded("- gen/: output of `make proto`\n- vendor/: see [docs](https://x.y)")
        self.assertEqual(self.cov()[0], [])

    def test_norm_path_strips_line_suffix(self):
        for raw in ("src/main.rs:10", "src/main.rs:10-20", "./src/main.rs:3"):
            self.assertEqual(doctor._norm_path(raw), "src/main.rs")
        self.assertEqual(doctor._norm_path("a:b/c.py"), "a:b/c.py")

    def test_top_level_directory_is_the_area_and_container_children_are_areas(self):
        self.track("examples/a/x.py", "examples/b/y.py", "src/core/x.rs")
        self.system("- nothing/here")
        issues, _ = self.cov()
        self.assertEqual(len(issues), 1)
        self.assertIn("2 source area(s)", issues[0])
        self.assertTrue(issues[0].endswith("examples/, src/core/"), issues[0])

    def test_container_with_direct_file_and_unmapped_child_lists_both(self):
        self.track("src/main.rs", "src/core/x.rs", "src/billing/pay.rs")
        self.system("- `src/core/`")
        code, out = self.main()
        self.assertEqual(code, 1)
        issues, _ = self.cov()
        self.assertIn("2 source area(s)", issues[0])
        self.assertTrue(issues[0].endswith("src/ (files directly in it), src/billing/"), issues[0])
        self.assertNotIn("src/core/", issues[0])

    def test_container_listing_does_not_cover_its_children(self):
        self.track("src/billing/pay.rs")
        self.system("- `src/`")
        issues, _ = self.cov()
        self.assertEqual(len(issues), 1)
        self.assertIn("src/billing/", issues[0])

    def test_every_container_name_is_recognised(self):
        for name in ("src", "lib", "packages", "apps", "services", "cmd", "internal"):
            with self.subTest(container=name):
                self.track(f"{name}/one/x.py")
                self.system("- nothing/here")
                issues, _ = self.cov()
                self.assertTrue(issues[0].endswith(f"{name}/one/"), issues[0])
                self.git("rm", "-q", "-f", f"{name}/one/x.py")

    def test_markdown_link_targets_and_bullet_styles(self):
        self.track("api/a.py", "web/b.py", "svc/c.py")
        self.system("- [API](api/)")
        self.excluded("* `web/`: generated\n  - svc/: vendored\n- _TBD_: later")
        self.assertEqual(self.cov()[0], [])

    def test_tbd_only_skips_when_the_path_is_tbd(self):
        self.track("api/a.py", "web/b.py")
        self.system("- `api/`")
        self.excluded("- web/: reason mentions _TBD_ upstream")
        self.assertEqual(self.cov()[0], [])

    def test_matching_ignores_backticks_dot_slash_trailing_slash_and_backslashes(self):
        for ref in ("`src/core`", "./src/core/", "src\\core\\", "`.\\src\\core\\engine.py`", "src/core/engine.py,"):
            with self.subTest(ref=ref):
                (self.root / "src" / "core").mkdir(parents=True, exist_ok=True)
                self.track("src/core/engine.py")
                self.system(f"- {ref}")
                self.assertEqual(self.cov()[0], [])

    def test_only_runtime_references_section_counts(self):
        self.track("src/core/engine.py")
        (self.brain / "systems" / "Core.md").write_text("# Core\n\nSee `src/core/`.\n\n## Runtime References\n- _TBD_\n", encoding="utf-8")
        self.assertEqual(len(self.cov()[0]), 1)

    def test_system_files_in_subfolders_count_but_templates_do_not(self):
        self.track("src/core/engine.py", "api/a.py")
        (self.brain / "systems" / "Engine").mkdir()
        (self.brain / "systems" / "Engine" / "Render.md").write_text("## Runtime References\n- src/core/\n", encoding="utf-8")
        (self.brain / "systems" / "SYSTEM.md").write_text("## Runtime References\n- api/\n", encoding="utf-8")
        issues, _ = self.cov()
        self.assertEqual(len(issues), 1)
        self.assertIn("api/", issues[0])

    def test_not_a_git_repo_is_a_clear_fail(self):
        with tempfile.TemporaryDirectory() as other:
            issues, _ = doctor.coverage(self.brain, Path(other))
        self.assertEqual(len(issues), 1)
        self.assertIn("git", issues[0])

    def test_default_repo_root_comes_from_git(self):
        self.track("api/a.py")
        self.system("- api/")
        out = io.StringIO()
        with redirect_stdout(out):
            code = doctor.main([str(self.brain), "--coverage"])
        self.assertEqual(code, 0, out.getvalue())
        self.assertIn("OK: coverage: 1 source areas mapped", out.getvalue())

    def test_coverage_names_the_file_types_it_did_not_inspect(self):
        for rel in ("Assets/Main.unity", "Assets/A.prefab", "Assets/B.prefab", "Makefile"):
            path = self.root / rel
            path.parent.mkdir(exist_ok=True)
            path.write_text("x\n", encoding="utf-8")
        _, out = self.main()
        self.assertIn("NOTE: coverage inspects code files only; not inspected: 2 .prefab, 1 (no extension), 1 .unity", out)

    def test_coverage_is_off_by_default(self):
        self.track("src/billing/pay.py")
        out = io.StringIO()
        with redirect_stdout(out):
            code = doctor.main([str(self.brain), "--repo-root", str(self.root)])
        self.assertEqual(code, 0, out.getvalue())
        self.assertNotIn("coverage", out.getvalue())

    def test_unhealthy_brain_still_fails_with_coverage(self):
        self.track("api/a.py")
        self.system("- api/")
        (self.brain / "40_BACKLOG.md").unlink()
        self.assertEqual(self.main()[0], 1)


class TestSchemaVersionMatchesTemplate(unittest.TestCase):
    def test_constant_matches_template(self):
        template = SCRIPTS_DIR.parents[1] / "templates" / "brain" / "20_PROGRESS.yaml"
        if not template.exists():
            self.skipTest("templates/ not present (sidecar clone)")
        data = doctor.parse_progress(template.read_text(encoding="utf-8"))
        self.assertEqual(str(data["schema_version"]), str(doctor.SCHEMA_VERSION))


REPO = SCRIPTS_DIR.parents[1]
OLD_SIDECAR_IGNORE = "# Ignore all genOS framework scaffolding in downstream projects\n/*\n\n!/brain/\n!/.gitignore\ncustom-cache/\n"


class TestUpgradeNotices(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.genos = Path(self._tmp.name).resolve() / "genOS"
        shutil.copytree(REPO / "templates" / "brain", self.genos / "brain")
        (self.genos / "AGENTS.md").write_text("# genOS Kernel\n\n> **Framework Version:** 4.1\n", encoding="utf-8")
        for rel in doctor.UPGRADE_MARKERS:
            src = REPO / rel
            dst = self.genos / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dst)
        (self.genos / "templates").mkdir(exist_ok=True)
        shutil.copyfile(REPO / "templates" / "sidecar.gitignore", self.genos / "templates" / "sidecar.gitignore")
        self.brain = self.genos / "brain"

    def tearDown(self):
        self._tmp.cleanup()

    def test_complete_kernel_has_no_notices(self):
        self.assertEqual(doctor.upgrade_notices(self.brain), [])

    def test_no_kernel_agents_md_means_no_notices(self):
        (self.genos / "AGENTS.md").write_text("# My project agents\n", encoding="utf-8")
        (self.genos / "CHANGELOG.md").unlink()
        self.assertEqual(doctor.upgrade_notices(self.brain), [])

    def test_missing_kernel_files_are_reported(self):
        (self.genos / "guides" / "prompts" / "doctor.md").unlink()
        (self.genos / "integrations" / "agency_agents.md").unlink()
        notices = doctor.upgrade_notices(self.brain)
        self.assertEqual(len(notices), 1)
        self.assertIn("genOS upgrade incomplete", notices[0])
        self.assertIn("guides/prompts/doctor.md", notices[0])
        self.assertIn("integrations/agency_agents.md", notices[0])
        self.assertIn("update.md", notices[0])

    def test_old_sidecar_gitignore_is_reported_and_fixed(self):
        (self.genos / ".gitignore").write_text(OLD_SIDECAR_IGNORE, encoding="utf-8")
        gaps = doctor.sidecar_gitignore_gaps(self.genos)
        self.assertIn("!/AGENTS.md", gaps)
        self.assertIn("!/guides/", gaps)
        self.assertNotIn("!/brain/", gaps)
        self.assertTrue(any("predates DEC-014" in n for n in doctor.upgrade_notices(self.brain)))
        changes = doctor.fix(self.brain)
        self.assertTrue(any(".gitignore" in c and "git add genOS/" in c for c in changes), changes)
        text = (self.genos / ".gitignore").read_text(encoding="utf-8")
        self.assertTrue(text.startswith(OLD_SIDECAR_IGNORE))
        self.assertIn("\n!/guides/\n", text)
        self.assertEqual(doctor.sidecar_gitignore_gaps(self.genos), [])
        self.assertEqual(doctor.fix(self.brain), [])  # idempotent
        self.assertEqual(doctor.upgrade_notices(self.brain), [])

    def test_fresh_sidecar_clone_without_templates_has_no_notices(self):
        # DEC-014 keeps templates/ git-ignored, so a teammate's fresh clone has no genOS/templates/.
        shutil.copyfile(REPO / "templates" / "sidecar.gitignore", self.genos / ".gitignore")
        shutil.rmtree(self.genos / "templates")
        self.assertEqual(doctor.upgrade_notices(self.brain), [])
        self.assertEqual(doctor.fix(self.brain), [])

    def test_crlf_gitignore_stays_crlf(self):
        (self.genos / ".gitignore").write_bytes(OLD_SIDECAR_IGNORE.replace("\n", "\r\n").encode("utf-8"))
        doctor.fix(self.brain)
        raw = (self.genos / ".gitignore").read_bytes()
        self.assertIn(b"\r\n!/guides/\r\n", raw)
        self.assertNotIn(b"\n", raw.replace(b"\r\n", b""))

    def test_root_style_gitignore_is_left_alone(self):
        (self.genos / ".gitignore").write_text("__pycache__/\n", encoding="utf-8")
        self.assertEqual(doctor.sidecar_gitignore_gaps(self.genos), [])
        self.assertEqual(doctor.fix(self.brain), [])

    def test_main_prints_notices_and_still_passes(self):
        (self.genos / ".gitignore").write_text(OLD_SIDECAR_IGNORE, encoding="utf-8")
        out = io.StringIO()
        with redirect_stdout(out):
            code = doctor.main([str(self.brain)])
        self.assertEqual(code, 0, out.getvalue())
        self.assertIn("NOTICE: genOS/.gitignore predates DEC-014", out.getvalue())

    def test_template_mode_prints_no_upgrade_notices(self):
        (self.genos / "guides" / "prompts" / "doctor.md").unlink()
        out = io.StringIO()
        with redirect_stdout(out):
            doctor.main([str(self.brain), "--template"])
        self.assertNotIn("upgrade incomplete", out.getvalue())


class TestUpdateDiscovery(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name).resolve()
        self.genos = self.root / "genOS"
        shutil.copytree(REPO / "templates" / "brain", self.genos / "brain")
        (self.genos / "AGENTS.md").write_text("# genOS Kernel\n\n> **Framework Version:** 4.2.1\n", encoding="utf-8")
        self.brain = self.genos / "brain"
        self.cache_dir = self.root / "cache"
        self.env = {
            "GENOS_CACHE_DIR": str(self.cache_dir),
            "CI": "",
            "GENOS_NO_UPDATE_CHECK": "",
        }

    def tearDown(self):
        self._tmp.cleanup()

    def test_newer_pypi_version_prints_notice_and_caches(self):
        calls = []

        def fake_fetch(url, timeout):
            calls.append((url, timeout))
            return json.dumps({"info": {"version": "4.3"}})

        with mock.patch.dict(os.environ, self.env):
            notice = doctor.check_for_update(self.brain, fetcher=fake_fetch, now=1000.0)
            self.assertEqual(
                notice,
                "genOS 4.3 is available (installed: 4.2.1). Run 'uvx genos-cli@latest update' or type 'update' in chat.",
            )
            self.assertEqual(len(calls), 1)
            self.assertEqual(calls[0], (doctor.PYPI_JSON_URL, doctor.UPDATE_TIMEOUT_SECONDS))

            # Fresh cache (< 24h) avoids a second network request.
            notice_cached = doctor.check_for_update(self.brain, fetcher=fake_fetch, now=1000.0 + 3600)
            self.assertEqual(notice_cached, notice)
            self.assertEqual(len(calls), 1)

            # Upgrading local AGENTS.md silences notice immediately without deleting cache.
            (self.genos / "AGENTS.md").write_text("# genOS Kernel\n\n> **Framework Version:** 4.3\n", encoding="utf-8")
            self.assertIsNone(doctor.check_for_update(self.brain, fetcher=fake_fetch, now=1000.0 + 3600))
            self.assertEqual(len(calls), 1)

    def test_expired_and_skewed_cache_refetch(self):
        versions = iter(["4.3", "4.4", "4.5"])

        def fake_fetch(url, timeout):
            return json.dumps({"info": {"version": next(versions)}})

        with mock.patch.dict(os.environ, self.env):
            first = doctor.check_for_update(self.brain, fetcher=fake_fetch, now=1000.0)
            self.assertIn("4.3", first)
            expired = doctor.check_for_update(self.brain, fetcher=fake_fetch, now=1000.0 + doctor.UPDATE_CACHE_TTL)
            self.assertIn("4.4", expired)
            # Clock moved backwards relative to cached timestamp -> treat as stale.
            skewed = doctor.check_for_update(self.brain, fetcher=fake_fetch, now=100.0)
            self.assertIn("4.5", skewed)

    def test_legacy_3_1_kernel_gets_notice(self):
        (self.genos / "AGENTS.md").write_text("# genOS Kernel\n\nlegacy 3.1\n", encoding="utf-8")
        with mock.patch.dict(os.environ, self.env):
            notice = doctor.check_for_update(
                self.brain,
                fetcher=lambda url, timeout: json.dumps({"info": {"version": "4.3"}}),
                now=1000.0,
            )
        self.assertIn("genOS 4.3 is available (installed: 3.1 or older)", notice)

    def test_network_and_malformed_payload_fail_silently(self):
        for bad_fetcher in (
            lambda u, t: (_ for _ in ()).throw(urllib.error.URLError("offline")),
            lambda u, t: (_ for _ in ()).throw(TimeoutError("timed out")),
            lambda u, t: "{not-json",
            lambda u, t: json.dumps({"info": {"version": "4.3-rc1"}}),
        ):
            with self.subTest(bad_fetcher=bad_fetcher), mock.patch.dict(os.environ, self.env):
                cache_file = self.cache_dir / "update_check.json"
                if cache_file.exists():
                    cache_file.unlink()
                self.assertIsNone(doctor.check_for_update(self.brain, fetcher=bad_fetcher, now=1000.0))

    def test_corrupt_cache_file_recovers_via_fetch(self):
        self.cache_dir.mkdir(parents=True)
        (self.cache_dir / "update_check.json").write_text("{broken", encoding="utf-8")
        with mock.patch.dict(os.environ, self.env):
            notice = doctor.check_for_update(
                self.brain,
                fetcher=lambda u, t: json.dumps({"info": {"version": "4.3"}}),
                now=1000.0,
            )
        self.assertIn("genOS 4.3 is available", notice)

    def test_ci_and_opt_out_env_skip_fetch_while_false_values_allow_it(self):
        called = 0

        def fake_fetch(url, timeout):
            nonlocal called
            called += 1
            return json.dumps({"info": {"version": "99.0"}})

        for key in ("CI", "GENOS_NO_UPDATE_CHECK"):
            with self.subTest(key=key), mock.patch.dict(os.environ, {**self.env, key: "1"}):
                self.assertIsNone(doctor.check_for_update(self.brain, fetcher=fake_fetch, now=1000.0))
                self.assertEqual(called, 0)

        with mock.patch.dict(os.environ, {**self.env, "CI": "0", "GENOS_NO_UPDATE_CHECK": "false"}):
            notice = doctor.check_for_update(self.brain, fetcher=fake_fetch, now=1000.0)
            self.assertIn("genOS 99.0 is available", notice)
            self.assertEqual(called, 1)

    def test_main_check_update_flag_and_offline_default(self):
        self.cache_dir.mkdir(parents=True)
        (self.cache_dir / "update_check.json").write_text(
            json.dumps({"checked_at": time.time(), "latest": "99.0"}),
            encoding="utf-8",
        )
        with mock.patch.dict(os.environ, self.env):
            # Default run without --check-update stays completely silent.
            out_default = io.StringIO()
            with redirect_stdout(out_default):
                code = doctor.main([str(self.brain)])
            self.assertEqual(code, 0)
            self.assertNotIn("genOS 99.0 is available", out_default.getvalue())

            # --check-update prints the NOTICE and still exits 0.
            out_checked = io.StringIO()
            with redirect_stdout(out_checked):
                code = doctor.main([str(self.brain), "--check-update"])
            self.assertEqual(code, 0)
            self.assertIn("NOTICE: genOS 99.0 is available", out_checked.getvalue())

            # --template skips update checks even when --check-update is passed.
            out_template = io.StringIO()
            with redirect_stdout(out_template):
                code = doctor.main([str(self.brain), "--template", "--check-update"])
            self.assertEqual(code, 0)
            self.assertNotIn("genOS 99.0 is available", out_template.getvalue())


class TestBranchProgress(unittest.TestCase):
    """brain/progress/<branch>.yaml is the active progress file on that branch (DEC-025)."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name).resolve()
        for args in (("init", "-q"), ("symbolic-ref", "HEAD", "refs/heads/feat/login")):
            self.git(*args)
        self.brain = make_brain(self.root)
        (self.brain / "systems" / "Billing.md").write_text("# Billing\n\n## Runtime References\n- `billing/`\n", encoding="utf-8")

    def tearDown(self):
        self._tmp.cleanup()

    def git(self, *args):
        return subprocess.run(["git", "-C", str(self.root), *args], check=True, capture_output=True, text=True)

    def branch_file(self, text: str = PROGRESS, branch: str = "feat/login") -> Path:
        path = self.brain / "progress" / f"{branch}.yaml"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def main(self, *extra) -> tuple[int, str]:
        out = io.StringIO()
        with redirect_stdout(out):
            code = doctor.main([str(self.brain), *extra])
        return code, out.getvalue()

    def test_active_file_is_the_branch_file_with_fallback(self):
        shared = self.brain / "20_PROGRESS.yaml"
        self.assertEqual(doctor.active_progress(self.brain, "feat/login"), shared)
        own = self.branch_file()
        self.assertEqual(doctor.active_progress(self.brain, "feat/login"), own)
        for other in ("", "main", "feat-login", "Feat/Login", "../20_PROGRESS"):
            with self.subTest(branch=other):
                self.assertEqual(doctor.active_progress(self.brain, other), shared)

    def test_current_branch(self):
        self.assertEqual(doctor.current_branch(self.brain), "feat/login")
        self.git("-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false", "commit", "-q", "--allow-empty", "-m", "x")
        self.git("tag", "feat/login")  # a tag of the same name must not change the answer
        self.assertEqual(doctor.current_branch(self.brain), "feat/login")
        self.git("checkout", "-q", "--detach")
        self.assertEqual(doctor.current_branch(self.brain), "")
        with tempfile.TemporaryDirectory() as outside:
            self.assertEqual(doctor.current_branch(Path(outside)), "")

    def test_branch_file_pointer_and_scope_are_checked(self):
        self.branch_file(PROGRESS.replace("current_milestone: M1", "current_milestone: M2").replace("[Core]", "[Gone]"))
        code, out = self.main()
        self.assertEqual(code, 1)
        self.assertIn("progress/feat/login.yaml current_milestone 'M2' is 'planned', expected 'active'", out)
        self.assertIn("systems_in_scope: no brain/systems/Gone.md", out)

    def test_every_branch_file_must_parse_but_only_the_active_pointer_is_judged(self):
        self.branch_file(PROGRESS.replace("current_milestone: M1", "current_milestone: M9"), "feat/other")
        code, out = self.main()
        self.assertEqual(code, 0, out)
        self.assertIn("NOTICE: progress/feat/other.yaml is not read on branch feat/login", out)
        self.branch_file("not yaml\n", "feat/other")
        code, out = self.main()
        self.assertEqual(code, 1)
        self.assertIn("FAIL: progress/feat/other.yaml: line 1", out)

    def test_branch_option_names_the_branch_for_a_detached_checkout(self):
        self.branch_file(PROGRESS.replace("current_milestone: M1", "current_milestone: M9"))
        self.assertEqual(self.main("--branch", "")[0], 0)
        self.assertEqual(self.main("--branch", "feat/login")[0], 1)

    def test_fix_repairs_branch_files(self):
        path = self.branch_file(PROGRESS.replace("blocked: []", "blocked: null"))
        self.assertEqual(doctor.fix(self.brain), ["progress/feat/login.yaml: set 'blocked' to []"])
        self.assertIn("blocked: []", path.read_text(encoding="utf-8"))

    def test_budget_counts_the_active_file_only(self):
        self.branch_file()
        self.branch_file(PROGRESS, "feat/other")
        labels = [label for label, _ in doctor.boot_read_set(self.brain, "feat/login")[0]]
        self.assertIn("progress/feat/login.yaml", labels)
        self.assertNotIn("20_PROGRESS.yaml", labels)
        self.assertNotIn("progress/feat/other.yaml", labels)
        self.assertIn("progress/feat/login.yaml", self.main("--budget")[1])

    def test_scope_uses_the_branch_file(self):
        (self.root / "billing").mkdir()
        (self.root / "billing" / "pay.py").write_text("x = 1\n", encoding="utf-8")
        self.branch_file(PROGRESS.replace("[Core]", "[Billing]"))
        scope = lambda branch: [i for i in doctor.check_scope(self.brain, self.root, branch=branch)[0] if "billing/pay.py" in i]
        self.assertEqual(scope("feat/login"), [])
        self.assertEqual(len(scope("")), 1)
        self.assertNotIn("billing/pay.py", self.main("--scope")[1])

    def test_file_that_differs_only_in_case_fails_instead_of_looking_like_a_leftover(self):
        self.branch_file()
        code, out = self.main("--branch", "Feat/Login")
        self.assertEqual(code, 1)
        self.assertIn("FAIL: progress/feat/login.yaml is not read on branch Feat/Login: the names differ in letter case", out)
        self.assertNotIn("remove the leftover", out)

    def test_branch_name_the_output_encoding_lacks_does_not_crash(self):
        self.branch_file(branch="feat/\u3042")
        done = subprocess.run(
            [sys.executable, str(Path(doctor.__file__).resolve()), str(self.brain)], env={**os.environ, "PYTHONIOENCODING": "ascii"}, capture_output=True, text=True
        )
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn("NOTICE: progress/feat/\\u3042.yaml is not read", done.stdout)

    def test_odd_scope_value_is_reported_not_raised(self):
        path = self.brain / "20_PROGRESS.yaml"
        path.write_text(PROGRESS.replace("systems_in_scope: [Core]", "systems_in_scope:\n  - []"), encoding="utf-8")
        code, out = self.main()
        self.assertEqual(code, 1)
        self.assertIn("systems_in_scope: no brain/systems/[].md", out)

    def test_staged_scope_refuses_an_ignored_branch_file(self):
        self.branch_file()
        (self.root / ".gitignore").write_text("progress/\n", encoding="utf-8")
        self.git("add", "-A")
        self.assertIn("genOS/brain/progress/feat/login.yaml", self.main("--scope", "STAGED")[1])


class TestScope(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name).resolve()
        self.git("init", "-q")
        self.git("config", "user.name", "t")
        self.git("config", "user.email", "t@t")
        self.git("config", "commit.gpgsign", "false")
        self.brain = make_brain(self.root)
        (self.brain / "systems" / "Core.md").write_text(
            "# Core\n\nDepends on [[30_DECISIONS|DEC-001]].\n\n## Runtime References\n- `api/`\n",
            encoding="utf-8",
        )
        (self.brain / "systems" / "Billing.md").write_text(
            "# Billing\n\n## Runtime References\n- `billing/`\n",
            encoding="utf-8",
        )
        readme = self.brain / "systems" / "README.md"
        readme.write_text(
            readme.read_text(encoding="utf-8")
            + "| [[Billing]] | Domain | Billing logic. | `brain/systems/Billing.md` |\n"
            + "\n## Excluded Paths\n- `vendor/`: third-party\n",
            encoding="utf-8",
        )
        for rel in ("api/routes.py", "billing/pay.py", "vendor/lib.py"):
            p = self.root / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text("x = 1\n", encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "baseline")

    def tearDown(self):
        self._tmp.cleanup()

    def git(self, *args):
        return subprocess.run(["git", "-C", str(self.root), *args], check=True, capture_output=True, text=True)

    def test_structural_validation_message_is_accurate(self):
        out = io.StringIO()
        with redirect_stdout(out):
            code = doctor.main([str(self.brain), "--repo-root", str(self.root)])
        self.assertEqual(code, 0)
        self.assertIn("structural validation passed.", out.getvalue())
        self.assertNotIn("is healthy.", out.getvalue())

    def test_allowed_in_scope_shared_plan_and_excluded_changes_pass(self):
        (self.root / "api" / "routes.py").write_text("x = 2\n", encoding="utf-8")
        (self.root / "vendor" / "lib.py").write_text("x = 2\n", encoding="utf-8")
        plan = self.root / "docs" / "plans" / "2026-12-15-m1.md"
        plan.parent.mkdir(parents=True, exist_ok=True)
        plan.write_text("- [ ] Task 1\n", encoding="utf-8")
        (self.brain / "40_BACKLOG.md").write_text((self.brain / "40_BACKLOG.md").read_text(encoding="utf-8") + "\n", encoding="utf-8")
        issues, report = doctor.check_scope(self.brain, self.root)
        self.assertEqual(issues, [])
        self.assertEqual(len(report), 1)
        self.assertIn("OK: scope:", report[0])

    def test_out_of_scope_code_and_system_doc_fail(self):
        (self.root / "billing" / "pay.py").write_text("x = 2\n", encoding="utf-8")
        (self.brain / "systems" / "Billing.md").write_text("# Billing\n\nUpdated.\n\n## Runtime References\n- `billing/`\n", encoding="utf-8")
        issues, _ = doctor.check_scope(self.brain, self.root)
        joined = "\n".join(issues)
        self.assertIn("billing/pay.py", joined)
        self.assertIn("Billing", joined)
        self.assertIn("Billing.md", joined)

    def test_unmapped_deletion_and_cross_system_rename_are_detected(self):
        # Untracked unmapped file
        unmapped = self.root / "mystery" / "hack.py"
        unmapped.parent.mkdir()
        unmapped.write_text("y = 1\n", encoding="utf-8")
        issues, _ = doctor.check_scope(self.brain, self.root)
        self.assertTrue(any("mystery/hack.py" in i and "not mapped" in i for i in issues), issues)
        unmapped.unlink()

        # Cross-system staged rename from out-of-scope Billing into in-scope Core
        self.git("mv", "billing/pay.py", "api/pay.py")
        issues_rename, _ = doctor.check_scope(self.brain, self.root)
        self.assertTrue(any("billing/pay.py" in i and "Billing" in i for i in issues_rename), issues_rename)

        # Commit and verify --scope HEAD~1 catches committed out-of-scope diff too
        self.git("commit", "-q", "-m", "move billing")
        out = io.StringIO()
        with redirect_stdout(out):
            code = doctor.main([str(self.brain), "--repo-root", str(self.root), "--scope", "HEAD~1"])
        self.assertEqual(code, 1)
        self.assertIn("FAIL: scope:", out.getvalue())

    def test_out_of_scope_unstaged_deletion_is_detected(self):
        (self.root / "billing" / "pay.py").unlink()
        issues, _ = doctor.check_scope(self.brain, self.root)
        self.assertTrue(any("billing/pay.py" in i for i in issues), issues)

    def test_rev_equal_to_directory_name_is_reported_not_path_filter(self):
        issues, report = doctor.check_scope(self.brain, self.root, rev="api")
        self.assertTrue(issues)
        self.assertTrue(issues[0].startswith("scope:"))
        self.assertEqual(report, [])

    def test_rev_starting_with_dash_is_rejected_without_git_call(self):
        issues, report = doctor.check_scope(self.brain, self.root, rev="--output=x")
        self.assertTrue(any("scope:" in i and "--output=x" in i for i in issues))
        self.assertEqual(report, [])
        self.assertFalse((self.root / "x").exists())

    def set_refs(self, system, *paths):
        bullets = "".join(f"- `{p}`\n" for p in paths)
        (self.brain / "systems" / f"{system}.md").write_text(f"# {system}\n\n## Runtime References\n{bullets}", encoding="utf-8")

    def test_file_listed_by_two_systems_needs_both_in_scope(self):
        self.set_refs("Core", "api/", "shared.py")
        self.set_refs("Billing", "billing/", "shared.py")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "refs")
        (self.root / "shared.py").write_text("x = 2\n", encoding="utf-8")
        issues, _ = doctor.check_scope(self.brain, self.root)
        self.assertEqual(len(issues), 1, issues)
        self.assertIn("'shared.py' maps to out-of-scope system(s) Billing", issues[0])
        progress = self.brain / "20_PROGRESS.yaml"
        progress.write_text(progress.read_text(encoding="utf-8").replace("systems_in_scope: [Core]", "systems_in_scope: [Core, Billing]"), encoding="utf-8")
        self.assertEqual(doctor.check_scope(self.brain, self.root)[0], [])

    def test_most_specific_reference_owns_the_file(self):
        self.set_refs("Core", ".", "api/")
        self.set_refs("Billing", "api/billing/")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "refs")
        nested = self.root / "api" / "billing" / "pay.py"
        nested.parent.mkdir()
        nested.write_text("x = 1\n", encoding="utf-8")
        issues, _ = doctor.check_scope(self.brain, self.root)
        self.assertEqual(len(issues), 1, issues)
        self.assertIn("Billing", issues[0])
        nested.unlink()
        (self.root / "api" / "routes.py").write_text("x = 3\n", encoding="utf-8")
        self.assertEqual(doctor.check_scope(self.brain, self.root)[0], [])

    def test_staged_scope_checks_only_the_index(self):
        (self.root / "api" / "routes.py").write_text("x = 2\n", encoding="utf-8")
        self.git("add", "-A")
        (self.root / "billing" / "pay.py").write_text("x = 2\n", encoding="utf-8")  # unstaged: not in this commit
        self.assertEqual(doctor.check_scope(self.brain, self.root, rev="STAGED")[0], [])
        # Staged out-of-scope edit stays a failure after the working tree is put back.
        self.git("add", "billing/pay.py")
        (self.root / "billing" / "pay.py").write_text("x = 1\n", encoding="utf-8")
        issues, _ = doctor.check_scope(self.brain, self.root, rev="STAGED")
        self.assertTrue(any("billing/pay.py" in i for i in issues), issues)

    def test_staged_scope_refuses_an_empty_index_and_an_unstaged_brain(self):
        issues, _ = doctor.check_scope(self.brain, self.root, rev="STAGED")
        self.assertEqual(issues, ["scope: nothing is staged"])
        (self.root / "api" / "routes.py").write_text("x = 2\n", encoding="utf-8")
        self.git("add", "-A")
        self.set_refs("Core", "api/", "billing/")  # widened on disk, not in the commit
        issues, _ = doctor.check_scope(self.brain, self.root, rev="STAGED")
        self.assertTrue(any("unstaged brain changes" in i and "Core.md" in i for i in issues), issues)

    def test_staged_scope_refuses_brain_files_the_commit_does_not_hold(self):
        (self.root / "api" / "routes.py").write_text("x = 2\n", encoding="utf-8")
        self.git("add", "-A")
        # An ignored system doc would otherwise grant ownership from outside the commit.
        local = self.brain / "systems" / "Local.md"
        local.write_text("# Local\n\n## Runtime References\n- `billing/pay.py`\n", encoding="utf-8")
        (self.root / ".git" / "info" / "exclude").write_text("Local.md\n", encoding="utf-8")
        issues, _ = doctor.check_scope(self.brain, self.root, rev="STAGED")
        self.assertTrue(any("Local.md" in i for i in issues), issues)
        local.unlink()
        for flag in ("assume-unchanged", "skip-worktree"):
            with self.subTest(flag=flag):
                progress = (self.brain / "20_PROGRESS.yaml").relative_to(self.root).as_posix()
                self.git("update-index", f"--{flag}", progress)
                issues, _ = doctor.check_scope(self.brain, self.root, rev="STAGED")
                self.assertTrue(any("20_PROGRESS.yaml" in i for i in issues), issues)
                self.git("update-index", f"--no-{flag}", progress)
        self.assertEqual(doctor.check_scope(self.brain, self.root, rev="STAGED")[0], [])

    def test_staged_scope_sees_a_submodule_bump_marked_ignore_all(self):
        self.git("config", "submodule.sub.ignore", "all")
        (self.root / ".gitmodules").write_text('[submodule "sub"]\n\tpath = billing/sub\n\turl = ./x\n\tignore = all\n', encoding="utf-8")
        (self.root / "api" / "routes.py").write_text("x = 2\n", encoding="utf-8")
        self.git("add", "api")
        self.git("update-index", "--add", "--cacheinfo", "160000," + "1" * 40 + ",billing/sub")
        issues, _ = doctor.check_scope(self.brain, self.root, rev="STAGED")
        self.assertTrue(any("billing/sub" in i for i in issues), issues)

    def test_staged_scope_refuses_a_sidecar_that_is_its_own_git_repository(self):
        genos = self.brain.parent
        self.assertNotEqual(genos, self.root)
        (self.root / "AGENTS.md").write_text("Read genOS/AGENTS.md\n", encoding="utf-8")
        for args in (("init", "-q"), ("add", "-A")):
            subprocess.run(["git", "-C", str(genos), *args], check=True, capture_output=True)
        issues, _ = doctor.check_scope(self.brain, genos, rev="STAGED")
        self.assertTrue(any("its own Git repository" in i for i in issues), issues)
        self.assertFalse(any("remove" in i or "delete" in i for i in issues), issues)  # that .git may hold the only brain history
        # A submodule has a .git file: a root install used as one is checked normally.
        (genos / ".git").rename(self.root / "moved.git")
        (genos / ".git").write_text(f"gitdir: {(self.root / 'moved.git').as_posix()}\n", encoding="utf-8")
        issues, _ = doctor.check_scope(self.brain, genos, rev="STAGED")
        self.assertFalse(any("its own Git repository" in i for i in issues), issues)

    def test_staged_scope_allows_a_genos_repository_in_a_project_without_git(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp).resolve()
            brain = make_brain(project)
            (project / "AGENTS.md").write_text("Read genOS/AGENTS.md\n", encoding="utf-8")
            for args in (("init", "-q"), ("add", "-A")):
                subprocess.run(["git", "-C", str(brain.parent), *args], check=True, capture_output=True)
            issues, _ = doctor.check_scope(brain, brain.parent, rev="STAGED")
            self.assertFalse(any("its own Git repository" in i for i in issues), issues)

    def test_staged_scope_refuses_ignored_or_sparse_brain_files(self):
        (self.root / "api" / "routes.py").write_text("x = 2\n", encoding="utf-8")
        self.git("add", "-A")
        billing = self.brain / "systems" / "Billing.md"
        rel = billing.relative_to(self.root).as_posix()
        self.git("update-index", "--skip-worktree", rel)  # what sparse checkout does: in the commit, not on disk
        text = billing.read_bytes()
        billing.unlink()
        issues, _ = doctor.check_scope(self.brain, self.root, rev="STAGED")
        self.assertTrue(any("Billing.md" in i for i in issues), issues)
        self.git("update-index", "--no-skip-worktree", rel)
        billing.write_bytes(text)
        (self.root / ".git" / "info" / "exclude").write_text("40_BACKLOG.md\n", encoding="utf-8")
        self.git("rm", "-q", "--cached", "--ignore-unmatch", (self.brain / "40_BACKLOG.md").relative_to(self.root).as_posix())
        issues, _ = doctor.check_scope(self.brain, self.root, rev="STAGED")
        self.assertTrue(any("40_BACKLOG.md" in i for i in issues), issues)

    def test_repo_root_subfolder_reports_untracked_sibling_outside_scope(self):
        (self.root / "other").mkdir()
        (self.root / "other" / "new.py").write_text("x = 1\n", encoding="utf-8")
        issues, _ = doctor.check_scope(self.brain, self.root / "api")
        self.assertTrue(any("other/new.py" in i for i in issues), issues)

if __name__ == "__main__":
    unittest.main()
