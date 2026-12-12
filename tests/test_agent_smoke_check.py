import importlib.util
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import genos_fixtures as fx
from genos_cli import update
from genos_cli.kernel import load_script

HERE = Path(__file__).resolve().parent


def _load(name):
    spec = importlib.util.spec_from_file_location(f"_smoke_{name}", HERE / "agent_smoke" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


setup_repo = _load("setup_repo")
check = _load("check")


class SmokeCase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self._tmp.name).resolve() / "scratch"
        gitconfig = Path(self._tmp.name) / "gitconfig"
        gitconfig.write_text("", encoding="utf-8")
        patcher = mock.patch.dict(os.environ, {"GIT_CONFIG_GLOBAL": str(gitconfig), "GIT_CONFIG_NOSYSTEM": "1"})
        patcher.start()
        self.addCleanup(patcher.stop)

    def tearDown(self):
        self._tmp.cleanup()

    def passed(self, stage):
        return all(ok for ok, _ in check.checks(self.repo, stage))


class TestChecker(SmokeCase):
    def test_kickoff_stage_needs_a_plan_and_owned_working_on(self):
        genos = setup_repo.build(self.repo, "sidecar")
        self.assertFalse(self.passed("kickoff"))
        (self.repo / "docs" / "plans").mkdir(parents=True)
        (self.repo / "docs" / "plans" / "greeter.md").write_text("- [ ] Task 1\n", encoding="utf-8")
        fx.kickoff_checkpoint(genos / "brain")
        self.assertTrue(self.passed("kickoff"), check.checks(self.repo, "kickoff"))

    def test_shutdown_stage_accepts_paused_and_finished_milestones(self):
        genos = setup_repo.build(self.repo, "root")
        fx.kickoff_checkpoint(genos / "brain")
        fx.pause_shutdown(genos / "brain")
        self.assertTrue(self.passed("shutdown"), check.checks(self.repo, "shutdown"))
        fx.complete_shutdown(genos / "brain")
        self.assertTrue(self.passed("shutdown"), check.checks(self.repo, "shutdown"))
        fx.set_key(genos / "brain" / "20_PROGRESS.yaml", "session_summary", "null")
        self.assertFalse(self.passed("shutdown"))

    @unittest.skipUnless(setup_repo.legacy_available(), "needs genOS history (commit b11122f); CI uses a shallow checkout")
    def test_legacy_stage_fails_on_3_2_and_passes_once_finished(self):
        genos = setup_repo.build(self.repo, "legacy-3.2")
        self.assertFalse(self.passed("legacy"))
        update.apply_update(update.plan_update(self.repo))
        doctor = load_script("doctor")
        doctor.main([str(genos / "brain"), "--fix"])
        progress = genos / "brain" / "20_PROGRESS.yaml"  # schema_version is deliberately not auto-fixed (doctor.md): the agent sets it
        with progress.open("a", encoding="utf-8", newline="") as handle:
            handle.write(f"schema_version: {doctor.SCHEMA_VERSION}\n")
        subprocess.run(["git", "add", "genOS/"], cwd=self.repo, check=True, capture_output=True)
        self.assertTrue(self.passed("legacy"), check.checks(self.repo, "legacy"))
