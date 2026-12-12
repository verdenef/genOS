import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS_DIR))

import hook  # noqa: E402
from test_doctor import make_brain  # noqa: E402

GIT_ENV = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}


def git(repo: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=repo, env=GIT_ENV, capture_output=True, text=True)


class TestHook(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self._tmp.name)
        git(self.repo, "init", "-q")
        git(self.repo, "config", "commit.gpgsign", "false")
        self.brain = make_brain(self.repo)
        scripts = self.repo / "genOS" / "guides" / "scripts"
        scripts.mkdir(parents=True)
        for name in ("doctor.py", "hook.py"):
            shutil.copy(SCRIPTS_DIR / name, scripts / name)
        (self.repo / "app.py").write_text("print('hi')\n", encoding="utf-8")
        self.hooks = self.repo / ".git" / "hooks"

    def tearDown(self):
        self._tmp.cleanup()

    def install(self) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, "genOS/guides/scripts/hook.py", "install"], cwd=self.repo, capture_output=True, text=True)

    def commit(self, *paths: str) -> subprocess.CompletedProcess:
        git(self.repo, "add", *paths)
        return git(self.repo, "commit", "-q", "-m", "test")

    def break_brain(self):
        path = self.brain / "20_PROGRESS.yaml"
        path.write_text(path.read_text(encoding="utf-8").replace("current_milestone: M1", "current_milestone: M9"), encoding="utf-8")

    def test_valid_brain_commits(self):
        self.assertEqual(self.install().returncode, 0)
        result = self.commit(".")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_invalid_staged_brain_is_blocked(self):
        self.install()
        self.break_brain()
        result = self.commit(".")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("FAIL:", result.stdout + result.stderr)

    def test_code_only_commit_is_not_blocked(self):
        self.install()
        self.assertEqual(self.commit(".").returncode, 0)
        self.break_brain()  # invalid, but not staged
        (self.repo / "app.py").write_text("print('bye')\n", encoding="utf-8")
        result = self.commit("app.py")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_existing_hook_is_chained_and_still_runs(self):
        self.hooks.mkdir(parents=True, exist_ok=True)
        original = self.hooks / "pre-commit"
        original.write_bytes(b"#!/bin/sh\necho ran > chained-ran.txt\nexit 0\n")
        original.chmod(0o755)
        self.assertEqual(self.install().returncode, 0)
        self.assertTrue((self.hooks / hook.CHAINED).exists())
        self.assertEqual(self.commit("app.py").returncode, 0)
        self.assertTrue((self.repo / "chained-ran.txt").exists())

    def test_failing_chained_hook_still_blocks(self):
        self.hooks.mkdir(parents=True, exist_ok=True)
        original = self.hooks / "pre-commit"
        original.write_bytes(b"#!/bin/sh\nexit 3\n")
        original.chmod(0o755)
        self.install()
        self.assertNotEqual(self.commit("app.py").returncode, 0)

    def test_install_is_idempotent(self):
        self.hooks.mkdir(parents=True, exist_ok=True)
        (self.hooks / "pre-commit").write_bytes(b"#!/bin/sh\nexit 0\n")
        first, second = self.install(), self.install()
        self.assertEqual((first.returncode, second.returncode), (0, 0))
        self.assertIn("already installed", second.stdout)
        self.assertEqual(sorted(p.name for p in self.hooks.glob("pre-commit*") if not p.name.endswith(".sample")), ["pre-commit", hook.CHAINED])

    def test_staged_brain_files_matches_prefix_only(self):
        (self.repo / "brainstorm.md").write_text("x\n", encoding="utf-8")
        git(self.repo, "add", "brainstorm.md", "genOS/brain/00_PROJECT.md")
        self.assertEqual(hook.staged_brain_files(self.repo, self.brain), ["genOS/brain/00_PROJECT.md"])


if __name__ == "__main__":
    unittest.main()
