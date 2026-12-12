"""Kernel layout checks (DEC-015): a lean AGENTS.md and exactly one home per on-demand protocol."""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
KERNEL = ROOT / "AGENTS.md"

# Marker text -> the only file (relative to ROOT) allowed to contain it.
HOMES = {
    "### Auto-Repair Actions": "guides/prompts/doctor.md",
    "Phase 0: Pre-flight Workforce Gate": "guides/prompts/workflow-batch.md",
    "Post-Upgrade Doctor & Proof": "guides/prompts/update.md",
    "### Kickoff Smart Routing": "guides/prompts/workflow-kickoff.md",
    "### Platform Mapping": "guides/prompts/workflow-kickoff.md",
    "Tier 1: Auto-Load": "guides/guide.md",
}
MOVED_HEADINGS = (
    "## Doctor Protocol",
    "## Autonomous Batch Protocol",
    "## Framework Update Protocol",
    "## Model & Session Guidance",
    "## Bootstrapping",
)
COMMAND_FILES = {
    "guides/prompts/workflow-kickoff.md",
    "guides/prompts/doctor.md",
    "guides/prompts/workflow-batch.md",
    "guides/prompts/update.md",
}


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

    def test_commands_section_names_existing_protocol_files(self):
        text = KERNEL.read_text(encoding="utf-8")
        commands = text[text.index("## Commands") : text.index("## BOOT sequence")]
        named = set(re.findall(r"`(guides/[^`]+\.md)`", commands))
        self.assertLessEqual(COMMAND_FILES, named)
        for rel in named:
            self.assertTrue((ROOT / rel).is_file(), rel)


if __name__ == "__main__":
    unittest.main()
