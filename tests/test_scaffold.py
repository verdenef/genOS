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
        project = self.root / "genOS" / "brain" / "00_PROJECT.md"
        project.parent.mkdir(parents=True)
        project.write_text("# My project\n", encoding="utf-8")
        with self.assertRaisesRegex(GenosError, "already exist"):
            scaffold.init(self.root, sidecar=True)
        self.assertEqual(project.read_text(encoding="utf-8"), "# My project\n")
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

    def test_sidecar_init_over_root_install_is_refused(self):
        scaffold.init(self.root, sidecar=False)
        before = (self.root / "AGENTS.md").read_bytes()
        with self.assertRaisesRegex(GenosError, "already exist"):
            scaffold.init(self.root, sidecar=True)
        self.assertEqual((self.root / "AGENTS.md").read_bytes(), before)
        self.assertFalse((self.root / "genOS").exists())

    def test_non_utf8_pointer_file_is_left_unchanged(self):
        original = "# Mine\n".encode("utf-16")
        (self.root / "CLAUDE.md").write_bytes(original)
        report = scaffold.init(self.root, sidecar=True)
        self.assertEqual((self.root / "CLAUDE.md").read_bytes(), original)
        self.assertTrue(any("not UTF-8" in line for line in report))

    def test_crlf_pointer_file_stays_crlf(self):
        (self.root / "CLAUDE.md").write_bytes(b"# Mine\r\n")
        scaffold.init(self.root, sidecar=True)
        data = (self.root / "CLAUDE.md").read_bytes()
        self.assertIn(b"AGENTS.md", data)
        self.assertNotIn(b"\n", data.replace(b"\r\n", b""))

    def test_differing_discovery_file_is_kept_and_reported(self):
        rule = self.root / ".cursor" / "rules" / "genos.mdc"
        rule.parent.mkdir(parents=True)
        rule.write_text("custom\n", encoding="utf-8")
        report = scaffold.init(self.root, sidecar=True)
        self.assertEqual(rule.read_text(encoding="utf-8"), "custom\n")
        self.assertTrue(any(".cursor/rules/genos.mdc" in line for line in report))

    def test_init_over_legacy_install_is_refused(self):
        (self.root / "genOS").mkdir()
        (self.root / "genOS" / "AGENTS.md").write_text("# genOS Kernel\n", encoding="utf-8")
        with self.assertRaisesRegex(GenosError, "3.1 or older already exist"):
            scaffold.init(self.root, sidecar=True)


    def test_injected_mid_init_failure_rolls_back_created_and_appended_files(self):
        (self.root / "CLAUDE.md").write_text("# Existing rules\n", encoding="utf-8")
        real_write = scaffold.FileTransaction.write_bytes
        calls = 0

        def fail_late(txn, dst, data):
            nonlocal calls
            calls += 1
            if dst == self.root / "AGENTS.md":
                raise OSError("disk full while writing sidecar pointer")
            return real_write(txn, dst, data)

        with mock.patch.object(scaffold.FileTransaction, "write_bytes", fail_late):
            with self.assertRaises(OSError):
                scaffold.init(self.root, sidecar=True)

        self.assertGreater(calls, 5)
        self.assertEqual((self.root / "CLAUDE.md").read_text(encoding="utf-8"), "# Existing rules\n")
        self.assertEqual([p.name for p in self.root.iterdir()], ["CLAUDE.md"])


class TestInterruptedInit(ScaffoldCase):
    def test_killed_init_is_finished_by_running_init_again(self):
        for stop_after in (1, 30, 70):
            for sidecar in (True, False):
                with self.subTest(stop_after=stop_after, sidecar=sidecar), tempfile.TemporaryDirectory() as tmp:
                    root = Path(tmp).resolve()
                    real_write, count = scaffold.FileTransaction.write_bytes, [0]

                    def die(txn, dst, data):
                        if count[0] == stop_after:
                            raise KeyboardInterrupt
                        count[0] += 1
                        real_write(txn, dst, data)

                    # A killed process never reaches rollback.
                    with mock.patch.object(scaffold.FileTransaction, "write_bytes", die), \
                            mock.patch.object(scaffold.FileTransaction, "rollback", lambda *_: None):
                        with self.assertRaises(KeyboardInterrupt):
                            scaffold.init(root, sidecar=sidecar)
                    self.assertIsNone(scaffold.find_install(root))
                    scaffold.init(root, sidecar=sidecar)
                    self.assertIsNotNone(scaffold.find_install(root))

    def test_init_killed_before_its_first_brain_file_can_be_rerun(self):
        for leftover in (None, ".00_PROJECT.md.genos-tmp"):
            with self.subTest(leftover=leftover), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp).resolve()
                brain = root / "genOS" / "brain"
                brain.mkdir(parents=True)
                if leftover:
                    (brain / leftover).write_bytes(b"half")
                scaffold.init(root, sidecar=True)
                self.assertIsNotNone(scaffold.find_install(root))
                self.assertEqual(list(brain.rglob("*.genos-tmp")), [])

    def test_a_file_named_brain_blocks_init(self):
        (self.root / "brain").write_text("mine\n", encoding="utf-8")
        with self.assertRaisesRegex(GenosError, "already exist"):
            scaffold.init(self.root, sidecar=False)
        self.assertEqual([p.name for p in self.root.iterdir()], ["brain"])

    def test_existing_brain_content_still_blocks_init(self):
        note = self.root / "genOS" / "brain" / "systems" / "Mine.md"
        note.parent.mkdir(parents=True)
        note.write_text("# Mine\n", encoding="utf-8")
        with self.assertRaisesRegex(GenosError, "already exist"):
            scaffold.init(self.root, sidecar=True)
        self.assertEqual(note.read_text(encoding="utf-8"), "# Mine\n")
        self.assertFalse((self.root / "genOS" / "AGENTS.md").exists())


class TestInitValidation(ScaffoldCase):
    def test_post_init_doctor_issues_roll_back_init(self):
        fake = mock.Mock()
        fake.run.return_value = ["brain is broken"]
        with mock.patch.object(scaffold, "load_script", return_value=fake):
            with self.assertRaisesRegex(GenosError, "post-init validation failed"):
                scaffold.init(self.root, sidecar=True)
        self.assertEqual(list(self.root.iterdir()), [])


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

    def test_hook_failure_raises_genos_error(self):
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        subprocess.run(["git", "config", "core.hooksPath", "shared-hooks"], cwd=self.root, check=True)
        scaffold.init(self.root, sidecar=True)
        with self.assertRaisesRegex(GenosError, "core.hooksPath"):
            scaffold.install_hook(self.root, self.root / "genOS", sys.executable)

    def test_hook_failure_message_says_genos_installed_and_gives_retry_command(self):
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        subprocess.run(["git", "config", "core.hooksPath", "shared-hooks"], cwd=self.root, check=True)
        scaffold.init(self.root, sidecar=True)
        with self.assertRaises(GenosError) as ctx:
            scaffold.install_hook(self.root, self.root / "genOS", sys.executable)
        msg = str(ctx.exception)
        self.assertIn("genOS was installed", msg)
        self.assertIn("python genOS/guides/scripts/hook.py install", msg)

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
            probe = subprocess.run([found, "-c", "import sys; print(sys.prefix)"], capture_output=True, text=True, timeout=30)
            self.assertNotEqual(Path(probe.stdout.strip()).resolve(), Path(sys.prefix).resolve())

    def test_system_python_rejects_symlinked_env_interpreter(self):
        own = str(Path(sys.prefix).resolve())
        fake = subprocess.CompletedProcess([], 0, stdout=f"/cache/env/bin/python3\n{own}\n", stderr="")
        which = lambda name, path=None: "/fake/python3" if name == "python3" else None  # noqa: E731
        with mock.patch.object(scaffold.shutil, "which", side_effect=which), mock.patch.object(scaffold.subprocess, "run", return_value=fake):
            self.assertIsNone(scaffold.system_python())

    def test_system_python_searches_past_the_env_interpreter_on_path(self):
        own = str(Path(sys.prefix).resolve())
        other = str(Path(sys.prefix).resolve().parent / "elsewhere")
        dir_a, dir_b = "/uvx/env/bin", "/usr/bin"
        exe_a, exe_b = f"{dir_a}/python3", f"{dir_b}/python3"
        which = lambda name, path=None: f"{path}/python3" if name == "python3" and path else None  # noqa: E731

        def run(cmd, **kwargs):
            if cmd[0] == exe_a:
                return subprocess.CompletedProcess([], 0, stdout=f"{exe_a}\n{own}\n", stderr="")
            return subprocess.CompletedProcess([], 0, stdout=f"{exe_b}\n{other}\n", stderr="")

        with mock.patch.dict(os.environ, {"PATH": os.pathsep.join([dir_a, dir_b])}), \
                mock.patch.object(scaffold.shutil, "which", side_effect=which), \
                mock.patch.object(scaffold.subprocess, "run", side_effect=run):
            self.assertEqual(scaffold.system_python(), exe_b)
