import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from genos_cli import scaffold
from genos_cli.kernel import KERNEL, GenosError, load_script

DOCTOR = load_script("doctor")


class ScaffoldCase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name).resolve()

    def tearDown(self):
        self._tmp.cleanup()


class TestInit(ScaffoldCase):
    def test_root_install_brain_passes_doctor(self):
        scaffold.init(self.root, sidecar=False)
        self.assertEqual(DOCTOR.run(self.root / "brain", template=True), [])
        self.assertEqual(DOCTOR.run(self.root / "brain"), [])

    def test_brain_comes_from_templates_not_self_hosted_brain(self):
        scaffold.init(self.root, sidecar=False)
        for name in ("00_PROJECT.md", "20_PROGRESS.yaml", "50_ROADMAP.md"):
            self.assertEqual((self.root / "brain" / name).read_bytes(), (KERNEL / "templates" / "brain" / name).read_bytes())

    def test_root_install_wires_discovery_files(self):
        scaffold.init(self.root, sidecar=False)
        for rel in ("AGENTS.md", "CLAUDE.md", ".cursor/rules/genos.mdc", ".agents/skills/ponytail/SKILL.md", "guides/scripts/doctor.py"):
            self.assertTrue((self.root / rel).is_file(), rel)
        self.assertFalse((self.root / ".gitignore").exists())

    def test_sidecar_install_wires_root_pointers(self):
        scaffold.init(self.root, sidecar=True)
        genos = self.root / "genOS"
        self.assertEqual(DOCTOR.run(genos / "brain", template=True), [])
        self.assertEqual((genos / ".gitignore").read_bytes(), (KERNEL / "templates" / "sidecar.gitignore").read_bytes())
        self.assertIn("genOS/AGENTS.md", (self.root / "AGENTS.md").read_text(encoding="utf-8"))
        for rel in ("CLAUDE.md", ".cursor/rules/genos.mdc", ".agents/skills/ponytail/SKILL.md"):
            self.assertTrue((self.root / rel).is_file(), rel)
        self.assertFalse((genos / ".agents").exists())

    def test_conflict_aborts_before_writing(self):
        (self.root / "CHANGELOG.md").write_text("mine\n", encoding="utf-8")
        with self.assertRaisesRegex(GenosError, "CHANGELOG.md"):
            scaffold.init(self.root, sidecar=False)
        self.assertEqual([p.name for p in self.root.iterdir()], ["CHANGELOG.md"])

    def test_existing_brain_aborts(self):
        (self.root / "genOS" / "brain").mkdir(parents=True)
        with self.assertRaises(GenosError):
            scaffold.init(self.root, sidecar=True)
        self.assertFalse((self.root / "genOS" / "AGENTS.md").exists())

    def test_existing_claude_md_keeps_content_and_gains_pointer(self):
        (self.root / "CLAUDE.md").write_text("# My rules\n", encoding="utf-8")
        scaffold.init(self.root, sidecar=True)
        text = (self.root / "CLAUDE.md").read_text(encoding="utf-8")
        self.assertTrue(text.startswith("# My rules\n"))
        self.assertIn("AGENTS.md", text)

    def test_existing_root_agents_md_keeps_content_and_gains_pointer(self):
        (self.root / "AGENTS.md").write_text("# Codex notes\n", encoding="utf-8")
        scaffold.init(self.root, sidecar=True)
        text = (self.root / "AGENTS.md").read_text(encoding="utf-8")
        self.assertTrue(text.startswith("# Codex notes\n"))
        self.assertIn("genOS/AGENTS.md", text)

    def test_differing_discovery_file_is_kept_and_reported(self):
        rule = self.root / ".cursor" / "rules" / "genos.mdc"
        rule.parent.mkdir(parents=True)
        rule.write_text("custom\n", encoding="utf-8")
        report = scaffold.init(self.root, sidecar=True)
        self.assertEqual(rule.read_text(encoding="utf-8"), "custom\n")
        self.assertTrue(any(".cursor/rules/genos.mdc" in line for line in report))


class TestHook(ScaffoldCase):
    def setUp(self):
        super().setUp()
        empty = self.root.parent / f"{self.root.name}-gitconfig"
        empty.write_text("", encoding="utf-8")
        self.addCleanup(empty.unlink)
        # Isolate from the developer's global git config (e.g. a shared core.hooksPath).
        patcher = mock.patch.dict(os.environ, {"GIT_CONFIG_GLOBAL": str(empty), "GIT_CONFIG_NOSYSTEM": "1"})
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_hook_installs_in_git_repo(self):
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        scaffold.init(self.root, sidecar=True)
        message = scaffold.install_hook(self.root, self.root / "genOS", sys.executable)
        self.assertIn("installed", message)
        self.assertIn("# genos-pre-commit", (self.root / ".git" / "hooks" / "pre-commit").read_text(encoding="utf-8"))

    def test_hook_skipped_outside_git(self):
        scaffold.init(self.root, sidecar=False)
        self.assertIn("not a git repository", scaffold.install_hook(self.root, self.root, sys.executable))

    def test_hook_skipped_without_python(self):
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        scaffold.init(self.root, sidecar=False)
        self.assertIn("hook.py install", scaffold.install_hook(self.root, self.root, None))
        self.assertFalse((self.root / ".git" / "hooks" / "pre-commit").exists())

    def test_system_python_is_outside_running_environment(self):
        found = scaffold.system_python()
        if found:
            self.assertNotIn(Path(sys.prefix).resolve(), Path(found).resolve().parents)
