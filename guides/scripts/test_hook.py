import atexit
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SCRIPTS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS_DIR))

import hook  # noqa: E402
from test_doctor import make_brain  # noqa: E402

_EMPTY_CONFIG = tempfile.NamedTemporaryFile(prefix="genos-gitconfig-", delete=False)
_EMPTY_CONFIG.close()
atexit.register(os.unlink, _EMPTY_CONFIG.name)
# Isolate from the developer's global/system git config (e.g. a shared core.hooksPath).
GIT_ENV = {
    **os.environ,
    "GIT_CONFIG_GLOBAL": _EMPTY_CONFIG.name,
    "GIT_CONFIG_NOSYSTEM": "1",
    "GIT_AUTHOR_NAME": "t",
    "GIT_AUTHOR_EMAIL": "t@t",
    "GIT_COMMITTER_NAME": "t",
    "GIT_COMMITTER_EMAIL": "t@t",
}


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
        return self.install_from("genOS/guides/scripts/hook.py")

    def install_from(self, script: str) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, script, "install"], cwd=self.repo, env=GIT_ENV, capture_output=True, text=True)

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

    def test_staged_branch_progress_is_judged_as_the_active_file(self):
        self.install()
        git(self.repo, "checkout", "-q", "-b", "feat/login")
        own = self.brain / "progress" / "feat" / "login.yaml"
        own.parent.mkdir(parents=True)
        good = (self.brain / "20_PROGRESS.yaml").read_text(encoding="utf-8")
        own.write_text(good.replace("current_milestone: M1", "current_milestone: M9"), encoding="utf-8")
        result = self.commit(".")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("progress/feat/login.yaml current_milestone 'M9' not found", result.stdout + result.stderr)
        own.write_text(good, encoding="utf-8")
        result = self.commit(".")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_branch_name_outside_the_code_page_does_not_break_the_hook(self):
        self.install()
        git(self.repo, "checkout", "-q", "-b", "feat/\u3042")
        own = self.brain / "progress" / "feat" / "\u3042.yaml"
        own.parent.mkdir(parents=True)
        own.write_text((self.brain / "20_PROGRESS.yaml").read_text(encoding="utf-8"), encoding="utf-8")
        (own.parent / "\u3044.yaml").write_text(own.read_text(encoding="utf-8"), encoding="utf-8")  # makes doctor print a notice
        with mock.patch.dict(GIT_ENV, {"PYTHONIOENCODING": "ascii"}):
            result = self.commit(".")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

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

    def test_failed_shim_write_keeps_the_original_hook_active(self):
        self.hooks.mkdir(parents=True, exist_ok=True)
        original = self.hooks / "pre-commit"
        script = self.repo / "genOS" / "guides" / "scripts" / "hook.py"
        real_write, real_replace = Path.write_bytes, os.replace

        def fail_write(path, data):
            if path.name.startswith("pre-commit"):
                raise OSError("disk full")
            return real_write(path, data)

        def fail_replace(src, dst):
            if Path(dst).name == "pre-commit":
                raise OSError("denied")
            return real_replace(src, dst)

        for patch in (mock.patch.object(Path, "write_bytes", fail_write), mock.patch.object(hook.os, "replace", fail_replace)):
            with self.subTest(patch=patch.attribute):
                real_write(original, b"#!/bin/sh\nexit 0\n")
                with mock.patch.object(hook, "__file__", str(script)), patch, self.assertRaises(OSError):
                    hook.install(self.repo)
                names = sorted(p.name for p in self.hooks.iterdir() if not p.name.endswith(".sample"))
                self.assertEqual(names, ["pre-commit"])
                self.assertEqual(original.read_bytes(), b"#!/bin/sh\nexit 0\n")

    def test_interrupt_after_the_swap_keeps_the_chained_original(self):
        self.hooks.mkdir(parents=True, exist_ok=True)
        (self.hooks / "pre-commit").write_bytes(b"#!/bin/sh\nexit 0\n")
        script = self.repo / "genOS" / "guides" / "scripts" / "hook.py"
        real_replace = os.replace

        def swap_then_interrupt(src, dst):
            real_replace(src, dst)
            raise KeyboardInterrupt

        with mock.patch.object(hook, "__file__", str(script)), mock.patch.object(hook.os, "replace", swap_then_interrupt):
            with self.assertRaises(KeyboardInterrupt):
                hook.install(self.repo)
        self.assertEqual((self.hooks / hook.CHAINED).read_bytes(), b"#!/bin/sh\nexit 0\n")

    def test_install_killed_after_the_chain_copy_can_be_rerun(self):
        self.hooks.mkdir(parents=True, exist_ok=True)
        for name in ("pre-commit", hook.CHAINED):
            (self.hooks / name).write_bytes(b"#!/bin/sh\nexit 0\n")
        done = self.install()
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn(hook.MARKER, (self.hooks / "pre-commit").read_text(encoding="utf-8"))
        self.assertEqual((self.hooks / hook.CHAINED).read_bytes(), b"#!/bin/sh\nexit 0\n")

    def test_hooks_folder_linked_outside_the_repository_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            shared = Path(tmp).resolve()
            (shared / "pre-commit").write_bytes(b"#!/bin/sh\nexit 0\n")
            shutil.rmtree(self.hooks, ignore_errors=True)
            try:
                os.symlink(shared, self.hooks, target_is_directory=True)
            except OSError:
                if os.name != "nt":
                    raise
                subprocess.run(["cmd", "/c", "mklink", "/J", str(self.hooks), str(shared)], check=True, capture_output=True)
            done = self.install()
            self.assertNotEqual(done.returncode, 0)
            self.assertIn("outside this repository", done.stdout + done.stderr)
            self.assertEqual([p.name for p in shared.iterdir()], ["pre-commit"])
            self.assertEqual((shared / "pre-commit").read_bytes(), b"#!/bin/sh\nexit 0\n")
            os.unlink(self.hooks) if self.hooks.is_symlink() else os.rmdir(self.hooks)

    def test_install_works_from_a_linked_worktree(self):
        # Also when the main checkout links .git/hooks to a folder it tracks.
        tracked = self.repo.resolve() / "githooks"
        tracked.mkdir()
        shutil.rmtree(self.hooks, ignore_errors=True)
        try:
            os.symlink(tracked, self.hooks, target_is_directory=True)
        except OSError:
            if os.name != "nt":
                raise
            subprocess.run(["cmd", "/c", "mklink", "/J", str(self.hooks), str(tracked)], check=True, capture_output=True)
        git(self.repo, "add", "-A")
        git(self.repo, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "base")
        with tempfile.TemporaryDirectory() as tmp:
            tree = Path(tmp).resolve() / "tree"
            git(self.repo, "worktree", "add", "-q", str(tree))
            done = subprocess.run([sys.executable, "genOS/guides/scripts/hook.py", "install"], cwd=tree, env=GIT_ENV, capture_output=True, text=True)
            self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertTrue((self.hooks / "pre-commit").is_file())

    def test_core_hooks_path_is_refused(self):
        shared = self.repo / "shared-hooks"
        shared.mkdir()
        (shared / "pre-commit").write_bytes(b"#!/bin/sh\nexit 0\n")
        git(self.repo, "config", "core.hooksPath", "shared-hooks")
        result = self.install()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("core.hooksPath", result.stdout + result.stderr)
        self.assertEqual(sorted(p.name for p in shared.iterdir()), ["pre-commit"])
        self.assertEqual((shared / "pre-commit").read_bytes(), b"#!/bin/sh\nexit 0\n")

    def test_genos_outside_repo_fails_without_touching_hooks(self):
        self.hooks.mkdir(parents=True, exist_ok=True)
        original = self.hooks / "pre-commit"
        original.write_bytes(b"#!/bin/sh\nexit 0\n")
        with tempfile.TemporaryDirectory() as outside:
            shutil.copy(SCRIPTS_DIR / "hook.py", Path(outside) / "hook.py")
            result = self.install_from(str(Path(outside) / "hook.py"))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("FAIL:", result.stdout + result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        self.assertEqual(original.read_bytes(), b"#!/bin/sh\nexit 0\n")
        self.assertFalse((self.hooks / hook.CHAINED).exists())

    def test_reinstall_refreshes_stale_shim_and_keeps_chain(self):
        self.hooks.mkdir(parents=True, exist_ok=True)
        (self.hooks / "pre-commit").write_bytes(b"#!/bin/sh\nexit 0\n")
        self.install()
        shim = self.hooks / "pre-commit"
        shim.write_text(shim.read_text(encoding="utf-8").replace(Path(sys.executable).as_posix(), "/gone/python"), encoding="utf-8")
        self.assertEqual(self.install().returncode, 0)
        self.assertIn(Path(sys.executable).as_posix(), shim.read_text(encoding="utf-8"))
        self.assertEqual((self.hooks / hook.CHAINED).read_bytes(), b"#!/bin/sh\nexit 0\n")
        self.assertEqual(self.commit("app.py").returncode, 0)

    @unittest.skipIf(os.name == "nt", "executable bit is POSIX-only")
    def test_non_executable_chained_hook_is_skipped(self):
        self.hooks.mkdir(parents=True, exist_ok=True)
        original = self.hooks / "pre-commit"
        original.write_bytes(b"#!/bin/sh\nexit 3\n")
        original.chmod(0o644)
        self.install()
        self.assertEqual(self.commit("app.py").returncode, 0)

    def test_staged_brain_files_matches_prefix_only(self):
        (self.repo / "brainstorm.md").write_text("x\n", encoding="utf-8")
        git(self.repo, "add", "brainstorm.md", "genOS/brain/00_PROJECT.md")
        self.assertEqual(hook.staged_brain_files(self.repo, self.brain), ["genOS/brain/00_PROJECT.md"])

    def test_valid_staged_brain_with_invalid_unstaged_edits_commits(self):
        self.install()
        git(self.repo, "add", ".")
        # Corrupt working-tree 20_PROGRESS.yaml AFTER staging valid brain
        self.break_brain()
        result = git(self.repo, "commit", "-q", "-m", "valid staged snapshot")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_invalid_staged_brain_with_valid_unstaged_fix_is_blocked(self):
        self.install()
        valid_text = (self.brain / "20_PROGRESS.yaml").read_text(encoding="utf-8")
        self.break_brain()
        git(self.repo, "add", ".")
        # Fix working tree WITHOUT staging the fix
        (self.brain / "20_PROGRESS.yaml").write_text(valid_text, encoding="utf-8")
        result = git(self.repo, "commit", "-q", "-m", "invalid staged snapshot")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("FAIL:", result.stdout + result.stderr)

    def test_staged_deletion_and_rename_are_evaluated_from_index(self):
        self.install()
        self.assertEqual(self.commit(".").returncode, 0)

        # Stage deletion of required brain file while recreating it unstaged on disk
        backlog = self.brain / "40_BACKLOG.md"
        saved = backlog.read_text(encoding="utf-8")
        git(self.repo, "rm", "-q", "genOS/brain/40_BACKLOG.md")
        backlog.write_text(saved, encoding="utf-8")
        deleted_commit = git(self.repo, "commit", "-q", "-m", "staged deletion")
        self.assertNotEqual(deleted_commit.returncode, 0)
        self.assertIn("40_BACKLOG.md: file missing", deleted_commit.stdout + deleted_commit.stderr)

        # Restore index, then stage rename of in-scope system Core.md -> Other.md while leaving Core.md on disk
        git(self.repo, "add", "genOS/brain/40_BACKLOG.md")
        core = self.brain / "systems" / "Core.md"
        core_text = core.read_text(encoding="utf-8")
        git(self.repo, "mv", "genOS/brain/systems/Core.md", "genOS/brain/systems/Other.md")
        core.write_text(core_text, encoding="utf-8")
        renamed_commit = git(self.repo, "commit", "-q", "-m", "staged rename breaks scope")
        self.assertNotEqual(renamed_commit.returncode, 0)
        self.assertIn("systems_in_scope", renamed_commit.stdout + renamed_commit.stderr)

    def test_output_reports_real_brain_path_not_temp_snapshot(self):
        self.install()
        valid = self.commit(".")
        self.assertEqual(valid.returncode, 0, valid.stdout + valid.stderr)
        valid_out = valid.stdout + valid.stderr
        self.assertNotIn("genos-staged-", valid_out)
        self.assertIn("genOS/brain", valid_out)

        self.break_brain()
        blocked = self.commit(".")
        self.assertNotEqual(blocked.returncode, 0)
        blocked_out = blocked.stdout + blocked.stderr
        self.assertNotIn("genos-staged-", blocked_out)
        self.assertIn("FAIL:", blocked_out)
        self.assertIn("commit blocked", blocked_out)

    def test_paths_with_spaces_and_temp_cleanup(self):
        self.install()
        spaced = self.brain / "systems" / "Core Engine" / "Move System.md"
        spaced.parent.mkdir(parents=True, exist_ok=True)
        spaced.write_text("# Move System\n\nSee [[30_DECISIONS|DEC-001]].\n", encoding="utf-8")
        before_tmp = set(Path(tempfile.gettempdir()).glob("genos-staged-*"))
        result = self.commit(".")
        after_tmp = set(Path(tempfile.gettempdir()).glob("genos-staged-*"))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(after_tmp - before_tmp, set())

        # Also verify temp cleanup on failure
        self.break_brain()
        failed = self.commit(".")
        self.assertNotEqual(failed.returncode, 0)
        self.assertEqual(set(Path(tempfile.gettempdir()).glob("genos-staged-*")) - before_tmp, set())


if __name__ == "__main__":
    unittest.main()
