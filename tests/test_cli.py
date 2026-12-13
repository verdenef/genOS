import contextlib
import io
import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from genos_cli import cli
from genos_cli.kernel import KERNEL, framework_version


class CliCase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name).resolve()
        self._cwd = os.getcwd()
        os.chdir(self.root)

    def tearDown(self):
        os.chdir(self._cwd)
        self._tmp.cleanup()

    def run_cli(self, *argv):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out), mock.patch("sys.stdin", io.StringIO()):
            code = cli.main(list(argv))
        return code, out.getvalue()


class TestCli(CliCase):
    def test_version_flag_prints_framework_version(self):
        with self.assertRaises(SystemExit) as ctx, contextlib.redirect_stdout(io.StringIO()) as out:
            cli.main(["--version"])
        self.assertEqual(ctx.exception.code, 0)
        self.assertIn(framework_version(KERNEL / "AGENTS.md"), out.getvalue())

    def test_init_sidecar_then_doctor(self):
        code, out = self.run_cli("init", "--sidecar")
        self.assertEqual(code, 0, out)
        self.assertIn("setup-init.md", out)
        self.assertIn("hook.py install", out)
        self.assertTrue((self.root / "genOS" / "AGENTS.md").is_file())
        code, out = self.run_cli("doctor")
        self.assertEqual(code, 0, out)
        self.assertIn("OK:", out)
        self.assertEqual(self.run_cli("doctor", "--template")[0], 0)

    def test_doctor_coverage_passes_through(self):
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True, capture_output=True)
        self.run_cli("init", "--sidecar")
        code, out = self.run_cli("doctor", "--coverage")
        self.assertEqual(code, 0, out)
        self.assertIn("OK: coverage: 0 source areas mapped", out)

    def test_second_init_is_refused(self):
        self.run_cli("init")
        code, out = self.run_cli("init")
        self.assertEqual(code, 1)
        self.assertIn("already exist", out)

    def test_doctor_without_install_points_to_init(self):
        code, out = self.run_cli("doctor")
        self.assertEqual(code, 1)
        self.assertIn("genos init", out)

    def test_update_up_to_date(self):
        self.run_cli("init", "--sidecar")
        code, out = self.run_cli("update")
        self.assertEqual(code, 0, out)
        self.assertIn("Already up to date", out)

    def test_update_removes_obsolete_files(self):
        self.run_cli("init", "--sidecar")
        old = self.root / "genOS" / "guides" / "plans" / "2026-11-10-self-hosting-genos-plan.md"
        old.parent.mkdir(parents=True)
        old.write_text("old", encoding="utf-8")
        code, out = self.run_cli("update", "--yes")
        self.assertEqual(code, 0, out)
        self.assertNotIn("Already up to date", out)
        self.assertIn("  remove    genOS/guides/plans/2026-11-10-self-hosting-genos-plan.md", out)
        self.assertFalse(old.exists())

    def test_update_without_terminal_needs_yes(self):
        self.run_cli("init", "--sidecar")
        doctor_md = self.root / "genOS" / "guides" / "prompts" / "doctor.md"
        doctor_md.write_text("old\n", encoding="utf-8")
        code, out = self.run_cli("update")
        self.assertEqual(code, 1)
        self.assertIn("--yes", out)
        self.assertEqual(doctor_md.read_text(encoding="utf-8"), "old\n")

    def test_update_yes_applies_and_validates(self):
        self.run_cli("init", "--sidecar")
        agents = self.root / "genOS" / "AGENTS.md"
        agents.write_text(re.sub(r"(Framework Version:\*\*\s*)[0-9.]+", r"\g<1>3.3", agents.read_text(encoding="utf-8"), count=1), encoding="utf-8")
        code, out = self.run_cli("update", "--yes")
        self.assertEqual(code, 0, out)
        self.assertIn("changed", out)
        self.assertEqual(agents.read_bytes(), (KERNEL / "AGENTS.md").read_bytes())

    def test_update_reports_file_errors_without_traceback(self):
        self.run_cli("init", "--sidecar")
        (self.root / "genOS" / "guides" / "prompts" / "doctor.md").write_text("old\n", encoding="utf-8")
        with mock.patch.object(cli.update, "apply_update", side_effect=PermissionError(13, "denied", "x")):
            code, out = self.run_cli("update", "--yes")
        self.assertEqual(code, 1)
        self.assertIn("genos: error:", out)

    def test_update_end_of_input_at_prompt_makes_no_changes(self):
        class Tty(io.StringIO):
            def isatty(self):
                return True

        self.run_cli("init", "--sidecar")
        doctor_md = self.root / "genOS" / "guides" / "prompts" / "doctor.md"
        doctor_md.write_text("old\n", encoding="utf-8")
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out), mock.patch("sys.stdin", Tty()):
            code = cli.main(["update"])
        self.assertEqual(code, 1)
        self.assertIn("No changes made.", out.getvalue())
        self.assertEqual(doctor_md.read_text(encoding="utf-8"), "old\n")

    def test_install_agent_targets_current_directory(self):
        calls = []
        stub = SimpleNamespace(main=lambda argv: calls.append(argv) or 0)
        with mock.patch.object(cli, "load_script", return_value=stub):
            code, _ = self.run_cli("install-agent", "engineering/engineering-devops-automator.md")
        self.assertEqual(code, 0)
        self.assertEqual(calls, [["engineering/engineering-devops-automator.md", "--root", str(self.root)]])

    def test_init_rejects_unknown_options(self):
        with self.assertRaises(SystemExit) as ctx, contextlib.redirect_stderr(io.StringIO()):
            cli.main(["init", "--bogus"])
        self.assertEqual(ctx.exception.code, 2)

    def test_update_upgrades_a_legacy_install(self):
        self.run_cli("init", "--sidecar")
        agents = self.root / "genOS" / "AGENTS.md"
        agents.write_text("# genOS Kernel\n\nold 3.1 kernel\n", encoding="utf-8")
        code, out = self.run_cli("update", "--yes")
        self.assertEqual(code, 0, out)
        self.assertIn("genOS 3.1 or older is installed", out)
        self.assertEqual(framework_version(agents), framework_version(KERNEL / "AGENTS.md"))
