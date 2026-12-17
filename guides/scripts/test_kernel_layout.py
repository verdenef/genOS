"""Kernel layout checks (DEC-015): a lean AGENTS.md and exactly one home per on-demand protocol."""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
KERNEL = ROOT / "AGENTS.md"

# Marker text -> the only file (relative to ROOT) allowed to contain it.
HOMES = {
    "### Diagnostic Checklist": "guides/prompts/doctor.md",
    "### Auto-Repair Actions": "guides/prompts/doctor.md",
    "Phase 0: Pre-flight Workforce Gate": "guides/prompts/workflow-batch.md",
    "Post-Upgrade Doctor & Proof": "guides/prompts/update.md",
    "### Kickoff Smart Routing": "guides/prompts/workflow-kickoff.md",
    "### Platform Mapping": "guides/prompts/workflow-kickoff.md",
    "Tier 1: Auto-Load": "guides/guide.md",
    "### Sanity Gate (Mandatory": "guides/prompts/workflow-shutdown.md",
    "### Post-Gate": "guides/prompts/workflow-shutdown.md",
    "## Digest Protocol": "guides/prompts/digest.md",
    "## Landing (`land`)": "guides/prompts/workflow-team.md",
    "## Who approves what": "guides/prompts/workflow-team.md",
}
MOVED_HEADINGS = (
    "## Doctor Protocol",
    "## Autonomous Batch Protocol",
    "## Framework Update Protocol",
    "## Model & Session Guidance",
    "## Bootstrapping",
    "## SHUTDOWN sequence",
)
COMMAND_FILES = {
    "guides/prompts/workflow-kickoff.md",
    "guides/prompts/doctor.md",
    "guides/prompts/workflow-batch.md",
    "guides/prompts/update.md",
    "guides/prompts/workflow-shutdown.md",
    "guides/prompts/workflow-team.md",
}


MOVED_NAMES = r"(?:Doctor Protocol|Framework Update Protocol|Autonomous Batch Protocol|Model & Session Guidance|Platform Mapping|Bootstrapping|Kickoff Smart Routing|SHUTDOWN sequence)"
# "AGENTS.md -> <moved section>" or "<moved section> ... in AGENTS.md" pointers.
STALE_RE = re.compile(
    rf"AGENTS\.md`?\s*(?:→|->)\s*{MOVED_NAMES}|{MOVED_NAMES}[^|\n]{{0,40}}\bin `?AGENTS\.md"
)
POINTER_DIRS = (".agents", ".cursor", "integrations", "profiles", "templates", "guides")


def corpus() -> dict[str, str]:
    files = [KERNEL, ROOT / "README.md", *sorted((ROOT / "guides").rglob("*.md"))]
    return {p.relative_to(ROOT).as_posix(): p.read_text(encoding="utf-8") for p in files if p.exists()}


class TestKernelLayout(unittest.TestCase):
    def test_moved_sections_left_the_kernel(self):
        lines = KERNEL.read_text(encoding="utf-8").splitlines()
        for heading in MOVED_HEADINGS:
            self.assertNotIn(heading, lines)

    def test_each_marker_has_exactly_one_home(self):
        texts = corpus()
        for marker, home in HOMES.items():
            found = sorted(name for name, text in texts.items() if marker in text)
            self.assertEqual(found, [home], marker)

    def test_no_stale_pointers_to_moved_sections(self):
        files = [KERNEL, ROOT / "README.md", ROOT / "CLAUDE.md"]
        for folder in POINTER_DIRS:
            files += [p for p in (ROOT / folder).rglob("*") if p.suffix in (".md", ".mdc")]
        stale = []
        for path in files:
            if path.is_file():
                for match in STALE_RE.finditer(path.read_text(encoding="utf-8")):
                    stale.append(f"{path.relative_to(ROOT).as_posix()}: {match.group(0)}")
        self.assertEqual(stale, [])

    def test_kickoff_saves_the_plan_to_a_file_under_docs(self):
        # M4.4 smoke: agents presented the plan only in chat, so the execute command and active_plan had no path.
        text = (ROOT / "guides/prompts/workflow-kickoff.md").read_text(encoding="utf-8")
        self.assertIn("Save the plan", text)
        self.assertIn("`docs/plans/YYYY-MM-DD-", text)
        self.assertIn("never a placeholder", text)
        self.assertIn("set `active_plan` to it", text)

    def test_project_paths_are_repository_root_relative(self):
        # TASK-007: a sidecar's active_plan lives at the repository root, not under genOS/.
        kernel = KERNEL.read_text(encoding="utf-8")
        self.assertIn("- **Project paths** (`active_plan`, `docs/plans/`", kernel)
        self.assertIn("relative to the **repository root** (in a sidecar, never under `<genos>/`)", kernel)
        template = (ROOT / "templates/brain/20_PROGRESS.yaml").read_text(encoding="utf-8")
        self.assertIn("# Repository-root-relative path to the active implementation plan", template)

    def test_active_progress_file_is_defined_once_and_created_by_kickoff(self):
        # DEC-025: the rule lives in AGENTS.md; kickoff creates the branch file before the first checkpoint.
        kernel = KERNEL.read_text(encoding="utf-8")
        self.assertEqual(kernel.count("**Active progress file (DEC-025):**"), 1)
        self.assertIn("3. Read the active progress file", kernel)
        kickoff = (ROOT / "guides/prompts/workflow-kickoff.md").read_text(encoding="utf-8")
        self.assertIn("guides/scripts/team.py start", kickoff)
        self.assertIn("start --move", kickoff)
        self.assertLess(kickoff.index("- **Branch Progress (DEC-025):**"), kickoff.index("- **Check Execute Route First:**"))
        batch = (ROOT / "guides/prompts/workflow-batch.md").read_text(encoding="utf-8")
        self.assertLess(batch.index("Branch Progress"), batch.index("write the contract's `systems_in_scope`"))
        shutdown = (ROOT / "guides/prompts/workflow-shutdown.md").read_text(encoding="utf-8")
        self.assertIn("2. Update the active progress file", shutdown)
        self.assertIn("the default branch's `brain/20_PROGRESS.yaml`", shutdown)

    def test_team_process_is_reached_from_the_kernel_kickoff_and_shutdown(self):
        kernel = KERNEL.read_text(encoding="utf-8")
        self.assertIn("landed history and the roadmap outrank an older `session_summary`", kernel)
        self.assertIn("team.py next-id DEC", kernel)
        kickoff = (ROOT / "guides/prompts/workflow-kickoff.md").read_text(encoding="utf-8")
        order = [kickoff.index(mark) for mark in ("- **Branch Progress (DEC-025):**", "- **Team Check (DEC-025):**", "- **Check Execute Route First:**")]
        self.assertEqual(order, sorted(order))
        shutdown = (ROOT / "guides/prompts/workflow-shutdown.md").read_text(encoding="utf-8")
        self.assertIn("rewrite its `session_summary`", shutdown)
        self.assertIn("recommend `land`", shutdown)
        team = (ROOT / "guides/prompts/workflow-team.md").read_text(encoding="utf-8")
        landing = team[team.index("## Landing (`land`)"):]
        steps = [landing.index(mark) for mark in ("team.py catchup", "**Merge the default branch in.**", "**Verify the merged result:**", "**Delete this branch's progress file**", "team.py land-check")]
        self.assertEqual(steps, sorted(steps))

    def test_shutdown_sanity_gate_delegates_shared_checks_to_doctor(self):
        shutdown = (ROOT / "guides/prompts/workflow-shutdown.md").read_text(encoding="utf-8")
        self.assertIn("guides/prompts/doctor.md", shutdown)
        self.assertNotIn("**Index Synchronization:**", shutdown)
        self.assertNotIn("**Cross-References:**", shutdown)

    def test_commands_section_names_existing_protocol_files(self):
        text = KERNEL.read_text(encoding="utf-8")
        commands = text[text.index("## Commands") : text.index("## BOOT sequence")]
        named = set(re.findall(r"`(guides/[^`]+\.md)`", commands))
        self.assertLessEqual(COMMAND_FILES, named)
        for rel in named:
            self.assertTrue((ROOT / rel).is_file(), rel)

    def test_batch_protocol_enforces_qa_mode_and_diff_handoff(self):
        batch = (ROOT / "guides/prompts/workflow-batch.md").read_text(encoding="utf-8")
        self.assertIn("independent-subagent", batch)
        self.assertIn("self-review", batch)
        self.assertIn("QA Mode", batch)
        self.assertIn("git diff", batch)
        self.assertIn("Batch Scope Contract", batch)
        self.assertIn("| QA Mode | Verification |", batch)
        self.assertIn("never label a same-session persona switch as independent QA", batch)

    def test_batch_commits_code_and_brain_together_and_never_skips_scope(self):
        batch = (ROOT / "guides/prompts/workflow-batch.md").read_text(encoding="utf-8")
        phase3 = batch[batch.index("## Phase 3") : batch.index("## Phase 4")]
        steps = ["**Update Systems:**", "**Update Execution RAM", "**Stage Everything Together:**", "--scope STAGED", "**One Atomic Commit:**", "**Confirm Before Advancing:**", "### Resuming an interrupted batch"]
        positions = [phase3.index(step) for step in steps]
        self.assertEqual(positions, sorted(positions))
        self.assertNotIn("scope: not run", batch)
        self.assertIn("Missing references never count as permission", batch)
        self.assertNotIn("before updating brain handoff state", batch)
        resume = batch[batch.index("### Resuming an interrupted batch") : batch.index("## Phase 4")]
        self.assertIn("A commit that only mentions the ID", resume)  # planning and blocked-task commits are not completion
        self.assertIn("listed under `blocked`", resume)
        self.assertIn("finish Step A first", resume)
        self.assertIn("leave the attempt uncommitted", batch)  # a stash would take the `blocked` record with it


if __name__ == "__main__":
    unittest.main()


class TestUpdateListsEveryPrompt(unittest.TestCase):
    def test_chat_update_copies_every_shipped_prompt(self):
        """update.md names the prompts it copies; a prompt missing there never reaches chat-upgraded installs."""
        text = (ROOT / "guides" / "prompts" / "update.md").read_text(encoding="utf-8")
        for prompt in sorted((ROOT / "guides" / "prompts").glob("*.md")):
            with self.subTest(prompt=prompt.name):
                self.assertIn(f"`{prompt.name}`", text)
