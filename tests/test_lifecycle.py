"""M4.4 Workflow Proof, deterministic part: a new user's journey through genOS, offline."""

import hashlib
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import genos_fixtures as fx
from genos_cli import scaffold, update
from genos_cli.kernel import KERNEL, load_script

DOCTOR = load_script("doctor")
INSTALL_AGENT = load_script("install_agent")
PROFILES = sorted(p.name for p in (KERNEL / "profiles").iterdir() if (p / "profile.yaml").is_file())
AGENT_REF = "engineering/engineering-devops-automator.md"
AGENT_SLUG = "engineering-devops-automator"
# Adjust to the format install_agent.parse_upstream_agent expects (read it first).
AGENT_FIXTURE = "---\nname: DevOps Automator\ndescription: Automates build and release pipelines.\n---\n\n# DevOps Automator\n\nKeep pipelines green.\n"


def _fixture_fetcher(url):
    """Offline fetcher: resolves the ref API to a fixed SHA, serves the fixture for raw URLs."""
    if "/commits/" in url:
        return '{"sha": "%s"}' % ("c" * 40)
    return AGENT_FIXTURE


def brain_digest(brain: Path) -> str:
    digest = hashlib.sha256()
    for path in sorted(brain.rglob("*")):
        if path.is_file():
            digest.update(path.relative_to(brain).as_posix().encode("utf-8") + b"\0" + path.read_bytes())
    return digest.hexdigest()


def set_version(agents: Path, version: str) -> None:
    text = agents.read_text(encoding="utf-8")
    agents.write_text(re.sub(r"(Framework Version:\*\*\s*)[0-9.]+", rf"\g<1>{version}", text, count=1), encoding="utf-8")


class LifecycleCase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name).resolve()
        gitconfig = self.root.parent / f"{self.root.name}-gitconfig"
        gitconfig.write_text("[user]\n\tname = genOS Test\n\temail = test@example.invalid\n", encoding="utf-8")
        self.addCleanup(gitconfig.unlink)
        patcher = mock.patch.dict(os.environ, {"GIT_CONFIG_GLOBAL": str(gitconfig), "GIT_CONFIG_NOSYSTEM": "1"})
        patcher.start()
        self.addCleanup(patcher.stop)

    def tearDown(self):
        self._tmp.cleanup()

    def install(self, sidecar: bool, name: str = "repo") -> Path:
        """Fresh install in self.root/<name>; sets self.repo. Use a new name per sub-test."""
        self.repo = self.root / name
        self.repo.mkdir()
        scaffold.init(self.repo, sidecar=sidecar)
        return (self.repo / "genOS" if sidecar else self.repo) / "brain"

    def assertHealthy(self, brain: Path):
        self.assertEqual(DOCTOR.run(brain), [])

    def git(self, *args) -> subprocess.CompletedProcess:
        return subprocess.run(["git", *args], cwd=self.repo, capture_output=True, text=True)


class TestJourney(LifecycleCase):
    def test_root_and_sidecar_session_lifecycle(self):
        for sidecar in (False, True):
            with self.subTest(sidecar=sidecar):
                brain = self.install(sidecar, name=f"journey-{sidecar}")
                self.assertEqual(DOCTOR.run(brain, template=True), [])
                fx.day0(brain)
                self.assertHealthy(brain)
                self.assertEqual(fx.recovery_facts(brain)["milestone"], "M1")
                fx.kickoff_checkpoint(brain)
                self.assertHealthy(brain)
                fx.pause_shutdown(brain)
                self.assertHealthy(brain)
                self.assertIn("Paused mid-M1", fx.recovery_facts(brain)["summary"])
                fx.complete_shutdown(brain)
                self.assertHealthy(brain)
                self.assertEqual(fx.recovery_facts(brain)["milestone"], "M2")
                fx.set_key(brain / "20_PROGRESS.yaml", "current_milestone", "M1")
                self.assertTrue(any("expected 'active'" in issue for issue in DOCTOR.run(brain)))

    def test_every_profile_survives_day0_pruning_and_update(self):
        self.assertTrue(PROFILES)
        for keep in PROFILES:
            with self.subTest(profile=keep):
                brain = self.install(sidecar=False, name=f"profile-{keep}")
                for other in PROFILES:
                    if other != keep:
                        shutil.rmtree(self.repo / "profiles" / other)
                fx.day0(brain)
                self.assertHealthy(brain)
                self.assertTrue((self.repo / "profiles" / keep / "profile.yaml").is_file())
                self.assertEqual(update.plan_update(self.repo).changes, [])


class TestIntegrations(LifecycleCase):
    def test_hook_blocks_an_invalid_brain_commit_and_doctor_fix_recovers(self):
        brain = self.install(sidecar=True)
        self.git("init", "-q")
        fx.day0(brain)
        self.assertIn("installed", scaffold.install_hook(self.repo, self.repo / "genOS", sys.executable))
        self.git("add", "-A")
        self.assertEqual(self.git("commit", "-q", "-m", "day 0").returncode, 0)
        fx.set_key(brain / "20_PROGRESS.yaml", "working_on", "null")
        fx.set_key(brain / "20_PROGRESS.yaml", "session_summary", '"Edited with a broken working_on."')
        self.git("add", "-A")
        blocked = self.git("commit", "-q", "-m", "broken brain")
        self.assertNotEqual(blocked.returncode, 0, blocked.stdout + blocked.stderr)
        self.assertEqual(DOCTOR.main([str(brain), "--fix"]), 0)
        self.git("add", "-A")
        self.assertEqual(self.git("commit", "-q", "-m", "repaired").returncode, 0)

    def test_agency_agent_install_passes_roster_and_survives_update(self):
        brain = self.install(sidecar=True)
        fx.day0(brain)
        result = INSTALL_AGENT.install_agent(AGENT_REF, self.repo, fetcher=_fixture_fetcher)
        self.assertEqual(result["status"], "installed")
        skill = self.repo / ".agents" / "skills" / AGENT_SLUG / "SKILL.md"
        self.assertIn("<!-- genos:agency-agent", skill.read_text(encoding="utf-8"))
        fx.edit(brain / "60_AGENTS.md", "## Optional Specialists\n", f"## Optional Specialists\n\n- `{AGENT_SLUG}`: release pipelines.\n")
        self.assertHealthy(brain)
        before = skill.read_bytes()
        set_version(self.repo / "genOS" / "AGENTS.md", "4.0")
        update.apply_update(update.plan_update(self.repo))
        self.assertEqual(skill.read_bytes(), before)
        skill.unlink()
        (self.repo / ".cursor" / "rules" / f"{AGENT_SLUG}.mdc").unlink()
        self.assertTrue(any(AGENT_SLUG in issue for issue in DOCTOR.run(brain)))

    def test_update_leaves_the_brain_byte_identical(self):
        brain = self.install(sidecar=True)
        fx.day0(brain)
        fx.kickoff_checkpoint(brain)
        before = brain_digest(brain)
        set_version(self.repo / "genOS" / "AGENTS.md", "4.0")
        (self.repo / "genOS" / "guides" / "prompts" / "doctor.md").write_text("old\n", encoding="utf-8")
        plan = update.plan_update(self.repo)
        self.assertTrue(plan.changes)
        update.apply_update(plan)
        self.assertEqual(brain_digest(brain), before)
        self.assertHealthy(brain)

    def test_ci_template_command_passes_for_both_layouts(self):
        workflow = (KERNEL / "templates" / "ci" / "genos-brain.yml").read_text(encoding="utf-8")
        command = re.search(r"^\s*- run: (python .*)$", workflow, re.MULTILINE).group(1)
        for sidecar, genos_dir in ((False, "."), (True, "genOS")):
            with self.subTest(sidecar=sidecar):
                fx.day0(self.install(sidecar, name=f"ci-{sidecar}"))
                argv = shlex.split(command.replace("$GENOS_DIR", genos_dir))
                result = subprocess.run([sys.executable, *argv[1:]], cwd=self.repo, capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
