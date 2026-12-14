import contextlib
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import time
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

    def test_update_blocks_on_modified_shipped_profile_until_resolved(self):
        self.run_cli("init", "--sidecar")
        gamedev = self.root / "genOS" / "profiles" / "gamedev" / "profile.yaml"
        gamedev.write_text("# Custom edit\n", encoding="utf-8")

        # Even --yes refuses silent overwrite when conflict resolution is unspecified
        code, out = self.run_cli("update", "--yes")
        self.assertEqual(code, 1, out)
        self.assertIn("conflict", out)
        self.assertIn("genOS/profiles/gamedev/profile.yaml", out)
        self.assertIn("--keep-profiles", out)
        self.assertIn("--overwrite-profiles", out)
        self.assertEqual(gamedev.read_text(encoding="utf-8"), "# Custom edit\n")

        # Non-TTY without --yes also names the conflict flags (not just --yes)
        code, out = self.run_cli("update")
        self.assertEqual(code, 1, out)
        self.assertIn("--keep-profiles", out)
        self.assertEqual(gamedev.read_text(encoding="utf-8"), "# Custom edit\n")

        # --keep-profiles preserves user edit and exits 0
        code_keep, out_keep = self.run_cli("update", "--yes", "--keep-profiles")
        self.assertEqual(code_keep, 0, out_keep)
        self.assertEqual(gamedev.read_text(encoding="utf-8"), "# Custom edit\n")

        # --overwrite-profiles resets to bundled default and exits 0
        code_over, out_over = self.run_cli("update", "--yes", "--overwrite-profiles")
        self.assertEqual(code_over, 0, out_over)
        self.assertEqual(gamedev.read_bytes(), (KERNEL / "profiles" / "gamedev" / "profile.yaml").read_bytes())

    def test_update_keep_profiles_still_applies_other_changes(self):
        self.run_cli("init", "--sidecar")
        gamedev = self.root / "genOS" / "profiles" / "gamedev" / "profile.yaml"
        gamedev.write_text("# Custom edit\n", encoding="utf-8")
        doctor_md = self.root / "genOS" / "guides" / "prompts" / "doctor.md"
        doctor_md.write_text("old\n", encoding="utf-8")
        code, out = self.run_cli("update", "--yes", "--keep-profiles")
        self.assertEqual(code, 0, out)
        self.assertEqual(doctor_md.read_bytes(), (KERNEL / "guides" / "prompts" / "doctor.md").read_bytes())
        self.assertEqual(gamedev.read_text(encoding="utf-8"), "# Custom edit\n")

    def test_update_profile_flags_are_mutually_exclusive(self):
        self.run_cli("init", "--sidecar")
        with self.assertRaises(SystemExit) as ctx:
            self.run_cli("update", "--yes", "--keep-profiles", "--overwrite-profiles")
        self.assertEqual(ctx.exception.code, 2)

    def test_update_interactive_profile_conflict_choice(self):
        class Tty(io.StringIO):
            def isatty(self):
                return True

        self.run_cli("init", "--sidecar")
        gamedev = self.root / "genOS" / "profiles" / "gamedev" / "profile.yaml"
        bundled = (KERNEL / "profiles" / "gamedev" / "profile.yaml").read_bytes()

        def run(stdin_text):
            out = io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out), mock.patch("sys.stdin", Tty(stdin_text)):
                code = cli.main(["update"])
            return code, out.getvalue()

        for answer in ("", "x\n", "a\n"):  # EOF, invalid input, explicit abort
            gamedev.write_text("# Custom edit\n", encoding="utf-8")
            code, out = run(answer)
            self.assertEqual(code, 1, out)
            self.assertIn("[k]eep", out)
            self.assertIn("No changes made.", out)
            self.assertEqual(gamedev.read_text(encoding="utf-8"), "# Custom edit\n")

        code, out = run("k\n")
        self.assertEqual(code, 0, out)
        self.assertEqual(gamedev.read_text(encoding="utf-8"), "# Custom edit\n")

        code, out = run("o\ny\n")
        self.assertEqual(code, 0, out)
        self.assertEqual(gamedev.read_bytes(), bundled)

    def test_init_hook_failure_returns_nonzero_exit_code_while_skip_returns_zero(self):
        # Intentional skip outside git returns 0
        code_skip, out_skip = self.run_cli("init", "--sidecar", "--hook")
        self.assertEqual(code_skip, 0, out_skip)
        self.assertIn("hook skipped:", out_skip)

        # Requested hook failure inside git returns 1
        other = self.root / "gitrepo"
        other.mkdir()
        os.chdir(other)
        subprocess.run(["git", "init", "-q"], cwd=other, check=True, capture_output=True)
        subprocess.run(["git", "config", "core.hooksPath", "shared-hooks"], cwd=other, check=True, capture_output=True)
        with mock.patch.object(cli.scaffold, "system_python", return_value=sys.executable):
            code_fail, out_fail = self.run_cli("init", "--sidecar", "--hook")
        self.assertEqual(code_fail, 1, out_fail)
        self.assertIn("genos: error:", out_fail)
        self.assertIn("core.hooksPath", out_fail)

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

    def test_doctor_tty_auto_checks_update_and_flag_suppresses(self):
        class Tty(io.StringIO):
            def isatty(self):
                return True

        self.run_cli("init", "--sidecar")
        cache_dir = self.root / "cache"
        cache_dir.mkdir()
        (cache_dir / "update_check.json").write_text(
            json.dumps({"checked_at": time.time(), "latest": "99.0"}),
            encoding="utf-8",
        )
        env = {"GENOS_CACHE_DIR": str(cache_dir), "CI": "", "GENOS_NO_UPDATE_CHECK": ""}
        with mock.patch.dict(os.environ, env):
            # Non-TTY stays silent unless --check-update is passed.
            code, out_non_tty = self.run_cli("doctor")
            self.assertEqual(code, 0, out_non_tty)
            self.assertNotIn("genOS 99.0 is available", out_non_tty)

            # Interactive TTY auto-enables --check-update.
            out_tty = Tty()
            with contextlib.redirect_stdout(out_tty), contextlib.redirect_stderr(out_tty):
                code = cli.main(["doctor"])
            self.assertEqual(code, 0, out_tty.getvalue())
            self.assertIn("NOTICE: genOS 99.0 is available", out_tty.getvalue())

            # --no-check-update suppresses the TTY check.
            out_suppressed = Tty()
            with contextlib.redirect_stdout(out_suppressed), contextlib.redirect_stderr(out_suppressed):
                code = cli.main(["doctor", "--no-check-update"])
            self.assertEqual(code, 0, out_suppressed.getvalue())
            self.assertNotIn("genOS 99.0 is available", out_suppressed.getvalue())

    def test_update_warns_when_pypi_is_newer_than_bundled_package(self):
        class Tty(io.StringIO):
            def isatty(self):
                return True

        self.run_cli("init", "--sidecar")
        cache_dir = self.root / "cache"
        cache_dir.mkdir()
        (cache_dir / "update_check.json").write_text(
            json.dumps({"checked_at": time.time(), "latest": "99.0"}),
            encoding="utf-8",
        )
        env = {"GENOS_CACHE_DIR": str(cache_dir), "CI": "", "GENOS_NO_UPDATE_CHECK": ""}
        with mock.patch.dict(os.environ, env):
            # Non-TTY stays silent without --check-update.
            code, out_non_tty = self.run_cli("update")
            self.assertEqual(code, 0, out_non_tty)
            self.assertNotIn("genOS 99.0 is on PyPI", out_non_tty)

            # Interactive TTY warns even when local files match this older bundled CLI.
            out_tty = Tty()
            with contextlib.redirect_stdout(out_tty), contextlib.redirect_stderr(out_tty):
                code = cli.main(["update"])
            self.assertEqual(code, 0, out_tty.getvalue())
            self.assertIn("Already up to date.", out_tty.getvalue())
            self.assertIn("NOTICE: genOS 99.0 is on PyPI (this CLI package bundles", out_tty.getvalue())

            # --check-update works in non-TTY too; --no-check-update suppresses on TTY.
            code, out_explicit = self.run_cli("update", "--check-update")
            self.assertEqual(code, 0, out_explicit)
            self.assertIn("NOTICE: genOS 99.0 is on PyPI", out_explicit)
            out_suppressed = Tty()
            with contextlib.redirect_stdout(out_suppressed), contextlib.redirect_stderr(out_suppressed):
                code = cli.main(["update", "--no-check-update"])
            self.assertEqual(code, 0, out_suppressed.getvalue())
            self.assertNotIn("NOTICE: genOS 99.0 is on PyPI", out_suppressed.getvalue())
