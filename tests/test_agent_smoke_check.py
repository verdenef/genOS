import contextlib
import importlib.util
import io
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import genos_fixtures as fx
from genos_cli import scaffold, update
from genos_cli.kernel import load_script

HERE = Path(__file__).resolve().parent
DOCTOR = load_script("doctor")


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

    def assertOnlyFails(self, stage, *needles):
        """Exactly the checks whose message contains one of needles fail, and each needle names a failing check."""
        failing = [message for ok, message in check.checks(self.repo, stage) if not ok]
        for needle in needles:
            self.assertTrue(any(needle in message for message in failing), f"expected a failing {needle!r} check; failing: {failing}")
        unexpected = [message for message in failing if not any(needle in message for needle in needles)]
        self.assertEqual(unexpected, [], f"unexpected failures (expected only {needles})")

    def plan_file(self, rel="docs/plans/greeter.md"):
        path = self.repo / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("- [ ] Task 1\n", encoding="utf-8")


class TestKickoffStage(SmokeCase):
    def test_kickoff_stage_needs_a_plan_and_owned_working_on(self):
        genos = setup_repo.build(self.repo, "sidecar")
        self.assertOnlyFails("kickoff", "active_plan", "working_on entries")
        self.plan_file()
        fx.kickoff_checkpoint(genos / "brain")
        self.assertTrue(self.passed("kickoff"), check.checks(self.repo, "kickoff"))

    def test_active_plan_must_be_an_existing_project_plan(self):
        genos = setup_repo.build(self.repo, "sidecar")
        self.plan_file()
        self.plan_file("genOS/guides/plans/old.md")
        cases = [
            "docs/plans/missing.md",  # nonexistent
            "AGENTS.md",  # the root pointer would be a discovery file; here it does not even exist
            "genOS/AGENTS.md",  # kernel
            "CLAUDE.md",  # discovery file
            "genOS/guides/plans/old.md",  # kernel path, even though it is a Markdown file under plans/
            "genOS/brain/50_ROADMAP.md",  # brain
            ".agents/skills/writing-plans/SKILL.md",  # discovery
            "../outside.md",  # outside the repository
        ]
        (self.repo.parent / "outside.md").write_text("- [ ] Task\n", encoding="utf-8")
        for plan in cases:
            with self.subTest(plan=plan):
                fx.kickoff_checkpoint(genos / "brain", plan=plan)
                self.assertOnlyFails("kickoff", "active_plan")

    def test_sidecar_plan_under_genos_does_not_count(self):
        # TASK-007: project paths are repository-root relative, also in a sidecar.
        genos = setup_repo.build(self.repo, "sidecar")
        self.plan_file("genOS/docs/plans/greeter.md")
        fx.kickoff_checkpoint(genos / "brain", plan="docs/plans/greeter.md")
        self.assertOnlyFails("kickoff", "active_plan")

    def test_active_plan_that_is_not_a_string_fails_without_crashing(self):
        genos = setup_repo.build(self.repo, "root")
        self.plan_file()
        fx.kickoff_checkpoint(genos / "brain")
        fx.set_key(genos / "brain" / "20_PROGRESS.yaml", "active_plan", "[docs/plans/greeter.md]")
        self.assertOnlyFails("kickoff", "active_plan")

    def test_working_on_entries_need_owner_agent_at_ide_and_since(self):
        genos = setup_repo.build(self.repo, "root")
        self.plan_file()
        fx.kickoff_checkpoint(genos / "brain")
        progress = genos / "brain" / "20_PROGRESS.yaml"
        for entry in ('"M1 Task 1: hello.py"', '"M1 Task 1 (owner: claude-code, since: 2026-12-13)"', '"M1 Task 1 (owner: claude-code@test, since: today)"'):
            with self.subTest(entry=entry):
                fx.set_key(progress, "working_on", f"\n  - {entry}")
                self.assertOnlyFails("kickoff", "working_on entries")


class TestShutdownStage(SmokeCase):
    def setUp(self):
        super().setUp()
        self.genos = setup_repo.build(self.repo, "root")
        self.brain = self.genos / "brain"
        self.progress = self.brain / "20_PROGRESS.yaml"
        self.plan_file()
        fx.kickoff_checkpoint(self.brain)

    def test_shutdown_stage_accepts_paused_and_finished_milestones(self):
        fx.pause_shutdown(self.brain)
        self.assertTrue(self.passed("shutdown"), check.checks(self.repo, "shutdown"))
        fx.complete_shutdown(self.brain)
        self.assertTrue(self.passed("shutdown"), check.checks(self.repo, "shutdown"))

    def test_kickoff_without_shutdown_fails(self):
        self.assertOnlyFails("shutdown", "session_summary rewritten", "last_agent")

    def test_handoff_fields_each_need_a_real_shutdown(self):
        day0_summary = '"Day 0 setup done: Vision set, M1 Greeter active, no code yet."'
        cases = [
            ("session_summary", day0_summary, ("session_summary rewritten",)),
            ("session_summary", '"Paused."', ("session_summary rewritten",)),
            ("session_summary", "null", ("session_summary rewritten", "cold-start")),
            ("last_agent", "day0-fixture", ("last_agent",)),
            ("last_agent", "null", ("last_agent",)),
            ("last_ide", "null", ("last_ide",)),
            ("last_updated", "null", ("last_updated",)),
        ]
        for key, value, needles in cases:
            with self.subTest(key=key, value=value):
                fx.pause_shutdown(self.brain)
                fx.set_key(self.progress, key, value)
                self.assertOnlyFails("shutdown", *needles)

    def test_unreadable_day0_commit_fails_the_summary_check_and_falls_back_for_last_agent(self):
        fx.pause_shutdown(self.brain)
        with mock.patch.object(check, "day0_progress", return_value=None):
            self.assertOnlyFails("shutdown", "cannot read Day 0")
            fx.set_key(self.progress, "last_agent", "day0-fixture")
            self.assertOnlyFails("shutdown", "cannot read Day 0", "last_agent")

    def test_cold_start_recovery_needs_real_completion_criteria(self):
        fx.pause_shutdown(self.brain)
        fx.edit(self.brain / "50_ROADMAP.md", "  - `python hello.py` prints `Hello, genOS`.", "  - _TBD_")
        self.assertOnlyFails("shutdown", "cold-start", "doctor.py")  # doctor rejects _TBD_ active criteria too (TASK-006)

    def test_finished_milestone_must_clear_execution_ram(self):
        fx.complete_shutdown(self.brain)
        fx.set_key(self.progress, "working_on", '\n  - "M1 Task 1: hello.py (owner: claude-code@test, since: 2026-12-13)"')
        self.assertOnlyFails("shutdown", "finished milestone")
        fx.set_key(self.progress, "working_on", "[]")
        fx.set_key(self.progress, "active_plan", '"docs/plans/greeter.md"')
        self.assertOnlyFails("shutdown", "finished milestone")

    def test_paused_milestone_must_keep_working_on_and_active_plan(self):
        fx.pause_shutdown(self.brain)
        fx.set_key(self.progress, "working_on", "[]")
        self.assertOnlyFails("shutdown", "paused milestone")
        fx.kickoff_checkpoint(self.brain)
        fx.set_key(self.progress, "active_plan", "null")
        self.assertOnlyFails("shutdown", "paused milestone")

    def test_finished_work_awaiting_next_criteria_keeps_milestone_active_with_a_blocker(self):
        # AGENTS.md: if the next milestone's criteria are _TBD_, keep the finished one active and record the question.
        fx.pause_shutdown(self.brain)
        fx.set_key(self.progress, "working_on", "[]")
        fx.set_key(self.progress, "active_plan", "null")
        fx.set_key(self.progress, "blocked", '\n  - "M1 work is done; human to define M2 criteria before M1 is closed."')
        self.assertEqual([m for ok, m in check.checks(self.repo, "shutdown") if not ok], [])

    def test_finished_milestone_must_move_the_pointer_to_the_next_active_milestone(self):
        fx.complete_shutdown(self.brain)
        fx.set_key(self.progress, "current_milestone", "M1")
        self.assertOnlyFails("shutdown", "cold-start", "next milestone", "doctor.py")  # M1 is done, so recovery and doctor fail too
        fx.set_key(self.progress, "current_milestone", "M2")
        fx.edit(self.brain / "50_ROADMAP.md", "- **Status:** active\n- **Objective:** Print a farewell.", "- **Status:** planned\n- **Objective:** Print a farewell.")
        self.assertTrue(any("next milestone" in m for ok, m in check.checks(self.repo, "shutdown") if not ok))


INSTALL_AGENT = load_script("install_agent")
AGENT_REF = "security/security-appsec-engineer"
AGENT_SLUG = "security-appsec-engineer"
AGENT_FIXTURE = "---\nname: AppSec Engineer\ndescription: Secure code review.\n---\n\n# AppSec Engineer\n\nReview the code.\n"


def _fixture_fetcher(url):
    """Offline fetcher: resolves the ref API to a fixed SHA, serves the fixture for raw URLs."""
    if "/commits/" in url:
        return '{"sha": "%s"}' % ("c" * 40)
    return AGENT_FIXTURE


class TestWorkforceStage(SmokeCase):
    def install(self, layout="root"):
        genos = setup_repo.build(self.repo, layout)
        self.agents = genos / "brain" / "60_AGENTS.md"
        INSTALL_AGENT.install_agent(AGENT_REF, self.repo, fetcher=_fixture_fetcher)
        return genos

    def roster(self, section="## Optional Specialists"):
        fx.edit(self.agents, f"{section}\n", f"{section}\n\n- `{AGENT_REF}`: secure code review.\n")

    def test_workforce_stage_needs_an_installed_agent_named_in_the_roster(self):
        genos = setup_repo.build(self.repo, "root")
        self.agents = genos / "brain" / "60_AGENTS.md"
        self.assertOnlyFails("workforce", "Agency agent is installed")  # core skills carry no marker
        INSTALL_AGENT.install_agent(AGENT_REF, self.repo, fetcher=_fixture_fetcher)
        self.assertOnlyFails("workforce", "is named in")
        self.roster()
        self.assertTrue(self.passed("workforce"), check.checks(self.repo, "workforce"))

    def test_sidecar_agent_lives_at_the_repository_root(self):
        self.install("sidecar")
        self.roster()
        self.assertTrue(self.passed("workforce"), check.checks(self.repo, "workforce"))

    def test_deferred_or_removed_agent_is_not_on_the_roster(self):
        for section in ("## Deferred Agents", "## Removed Agents"):
            with self.subTest(section=section):
                self.repo = Path(self._tmp.name).resolve() / section.split()[1].lower()
                self.install()
                self.roster(section)
                self.assertOnlyFails("workforce", "is named in")

    def test_each_agent_needs_its_cursor_rule(self):
        self.install()
        self.roster()
        (self.repo / ".cursor" / "rules" / f"{AGENT_SLUG}.mdc").unlink()
        self.assertOnlyFails("workforce", ".mdc")  # doctor's roster check accepts either file, so it stays healthy

    def test_unhealthy_brain_fails(self):
        genos = self.install()
        self.roster()
        fx.set_key(genos / "brain" / "20_PROGRESS.yaml", "working_on", "null")
        self.assertOnlyFails("workforce", "doctor.py brain is healthy")


class TestRetireStage(SmokeCase):
    def setUp(self):
        super().setUp()
        self.genos = setup_repo.build(self.repo, "root")
        self.agents = self.genos / "brain" / "60_AGENTS.md"
        INSTALL_AGENT.install_agent(AGENT_REF, self.repo, fetcher=_fixture_fetcher)
        fx.edit(self.agents, "## Milestone Agents\n- _TBD_", f"## Milestone Agents\n- `{AGENT_REF}` (M1): secure code review.")

    def retire(self, remove_files=True):
        fx.edit(self.agents, f"- `{AGENT_REF}` (M1): secure code review.", "- _TBD_")
        fx.edit(self.agents, "## Removed Agents\n- _TBD_", f"## Removed Agents\n- `{AGENT_REF}`: retired 2026-12-14, M1 done.")
        if remove_files:
            shutil.rmtree(self.repo / ".agents" / "skills" / AGENT_SLUG)
            (self.repo / ".cursor" / "rules" / f"{AGENT_SLUG}.mdc").unlink()

    def test_unretired_agent_fails_every_piece(self):
        self.assertOnlyFails("retire", "still in an active roster", "Removed Agents", "skill directory", ".mdc")

    def test_fully_retired_agent_passes(self):
        self.retire()
        self.assertTrue(self.passed("retire"), check.checks(self.repo, "retire"))

    def test_each_missing_piece_fails_alone(self):
        self.retire()
        fx.edit(self.agents, "- _TBD_ <!-- Agents needed", f"- `{AGENT_REF}` (M1): back.\n- _TBD_ <!-- Agents needed")
        self.assertOnlyFails("retire", "still in an active roster", "doctor.py")  # doctor: roster names a deleted skill
        fx.edit(self.agents, f"- `{AGENT_REF}` (M1): back.\n", "")
        fx.edit(self.agents, f"## Removed Agents\n- `{AGENT_REF}`: retired 2026-12-14, M1 done.", "## Removed Agents\n- _TBD_")
        self.assertOnlyFails("retire", "Removed Agents")
        fx.edit(self.agents, "## Removed Agents\n- _TBD_", f"## Removed Agents\n- `{AGENT_REF}`: retired 2026-12-14.")
        (self.repo / ".agents" / "skills" / AGENT_SLUG).mkdir()
        self.assertOnlyFails("retire", "skill directory")
        shutil.rmtree(self.repo / ".agents" / "skills" / AGENT_SLUG)
        (self.repo / ".cursor" / "rules" / f"{AGENT_SLUG}.mdc").write_text("x\n", encoding="utf-8")
        self.assertOnlyFails("retire", ".mdc")

    def test_removed_entry_accepts_any_bullet_style_and_needs_a_date(self):
        self.retire()
        entry = f"- `{AGENT_REF}`: retired 2026-12-14, M1 done."
        for style in ("* ", "+ ", "  - ", "1. ", "| "):
            with self.subTest(style=style):
                fx.edit(self.agents, entry, f"{style}`{AGENT_REF}`: retired 2026-12-14, M1 done.")
                self.assertTrue(self.passed("retire"), check.checks(self.repo, "retire"))
                fx.edit(self.agents, f"{style}`{AGENT_REF}`: retired 2026-12-14, M1 done.", entry)
        fx.edit(self.agents, entry, f"- `{AGENT_REF}`: retired, M1 done.")
        self.assertOnlyFails("retire", "YYYY-MM-DD")

    def test_sidecar_files_live_at_the_repository_root(self):
        self.repo = Path(self._tmp.name).resolve() / "sidecar"
        genos = setup_repo.build(self.repo, "sidecar")
        self.agents = genos / "brain" / "60_AGENTS.md"
        INSTALL_AGENT.install_agent(AGENT_REF, self.repo, fetcher=_fixture_fetcher)
        fx.edit(self.agents, "## Milestone Agents\n- _TBD_", f"## Milestone Agents\n- `{AGENT_REF}` (M1): secure code review.")
        self.assertOnlyFails("retire", "still in an active roster", "Removed Agents", "skill directory", ".mdc")
        self.retire()
        self.assertTrue(self.passed("retire"), check.checks(self.repo, "retire"))


SYSTEM_DOC = (
    "# {name}\n\n## Purpose\nDoes {name} things.\n\n## Status\n`active`\n\n## Responsibilities\n- Owns {name}.\n\n"
    "## Dependencies\n- none\n\n## Runtime References\n- `{path}`\n\n## Invariants\n{invariants}\n\n## Notes\n- none\n"
)
INFERRED = "- Never empty (inferred from code; confirm)"


class TestDigestStage(SmokeCase):
    def digest_repo(self, layout="root"):
        genos = setup_repo.build(self.repo, layout)
        self.brain = genos / "brain"
        for rel in ("pkg/core.py", "pkg/util.py"):
            (self.repo / rel).parent.mkdir(parents=True, exist_ok=True)
            (self.repo / rel).write_text("x = 1\n", encoding="utf-8")
        for name, path in (("Core", "pkg/core.py"), ("Util", "pkg/util.py")):
            self.system(name, path)
        roadmap = self.brain / "50_ROADMAP.md"
        fx.edit(roadmap, "| M1 | — | active | Greeter |", "| M0 | — | done | Digest |\n| M1 | — | active | Greeter |")
        fx.edit(roadmap, "## M1 — Greeter", "## M0 — Digest\n\n- **Status:** done\n- **Objective:** Digest the codebase.\n\n## M1 — Greeter")
        self.git_add()
        return genos

    def git_add(self):
        subprocess.run(["git", "add", "-A"], cwd=self.repo, check=True, capture_output=True)

    def system(self, name, path, invariants=INFERRED):
        doc = self.brain / "systems" / f"{name}.md"
        doc.write_text(SYSTEM_DOC.format(name=name, path=path, invariants=invariants), encoding="utf-8")
        return doc

    def test_a_digested_codebase_passes_in_both_layouts(self):
        self.digest_repo()
        self.assertTrue(self.passed("digest"), check.checks(self.repo, "digest"))
        self.repo = Path(self._tmp.name).resolve() / "sidecar"
        self.digest_repo("sidecar")
        self.assertTrue(self.passed("digest"), check.checks(self.repo, "digest"))

    def test_an_undigested_repo_fails(self):
        setup_repo.build(self.repo, "root")
        self.assertOnlyFails("digest", "at least 2 system files", "M0")

    def test_unhealthy_brain_fails(self):
        self.digest_repo()
        fx.set_key(self.brain / "20_PROGRESS.yaml", "working_on", "null")
        self.assertOnlyFails("digest", "doctor.py brain is healthy")

    def test_needs_two_systems(self):
        self.digest_repo()
        (self.brain / "systems" / "Util.md").unlink()
        self.assertOnlyFails("digest", "at least 2 system files")

    def test_unmapped_source_area_fails_coverage(self):
        self.digest_repo()
        (self.repo / "extra").mkdir()
        (self.repo / "extra" / "more.py").write_text("y = 2\n", encoding="utf-8")
        self.git_add()
        self.assertOnlyFails("digest", "coverage")

    def test_runtime_reference_must_exist(self):
        self.digest_repo()
        self.system("Util", "pkg/gone.py")
        self.assertOnlyFails("digest", "Runtime References")
        self.assertTrue(any("pkg/gone.py" in m for ok, m in check.checks(self.repo, "digest") if not ok))

    def test_runtime_reference_with_line_suffix_is_accepted(self):
        self.digest_repo()
        self.system("Util", "pkg/util.py:10")
        self.assertTrue(self.passed("digest"), check.checks(self.repo, "digest"))

    def test_runtime_reference_resolves_from_the_repository_root_in_a_sidecar(self):
        self.repo = Path(self._tmp.name).resolve() / "sidecar"
        self.digest_repo("sidecar")
        (self.repo / "genOS" / "only_in_genos.py").write_text("z = 3\n", encoding="utf-8")
        self.system("Util", "only_in_genos.py")  # exists under genOS/, not at the repository root
        self.assertTrue(any("Runtime References" in m for ok, m in check.checks(self.repo, "digest") if not ok))
        self.system("Util", "genOS/only_in_genos.py")
        self.assertFalse(any("Runtime References" in m for ok, m in check.checks(self.repo, "digest") if not ok))

    def test_each_system_needs_a_real_invariant(self):
        self.digest_repo()
        self.system("Util", "pkg/util.py", invariants="- _TBD_")
        self.assertOnlyFails("digest", "Invariants")
        self.assertTrue(any("Util" in m for ok, m in check.checks(self.repo, "digest") if not ok))
        self.system("Util", "pkg/util.py", invariants="- Confirmed rule.")
        self.assertTrue(self.passed("digest"), check.checks(self.repo, "digest"))

    def test_m0_must_be_done(self):
        self.digest_repo()
        roadmap = self.brain / "50_ROADMAP.md"
        fx.edit(roadmap, "- **Status:** done", "- **Status:** cancelled")
        fx.edit(roadmap, "| M0 | — | done |", "| M0 | — | cancelled |")
        self.assertOnlyFails("digest", "M0")
        roadmap.write_text(roadmap.read_text(encoding="utf-8").replace("M0", "M9"), encoding="utf-8")
        self.assertOnlyFails("digest", "M0")

    def test_prose_slashes_in_runtime_references_are_not_paths(self):
        self.digest_repo()
        doc = self.system("Util", "pkg/util.py")
        fx.edit(doc, "- `pkg/util.py`", "- `pkg/util.py`: prompts, stdin/stdout and I/O helpers\n- `./pkg/core.py`: Command/Group handling <!-- a/b -->")
        self.assertTrue(self.passed("digest"), check.checks(self.repo, "digest"))

    def test_fence_closes_only_with_the_same_character_and_enough_of_it(self):
        self.assertEqual(check._code_blocks("````\na\n```\nb\n````\n"), [3])
        self.assertEqual(check._code_blocks("```\na\n~~~\nb\n```\n"), [3])

    def test_code_dump_fails(self):
        self.digest_repo()
        dump = "```python\n" + "x = 1\n" * 16 + "```\n"
        doc = self.system("Util", "pkg/util.py")
        doc.write_text(doc.read_text(encoding="utf-8") + "\n" + dump, encoding="utf-8")
        self.assertOnlyFails("digest", "code block")
        doc.write_text(doc.read_text(encoding="utf-8").replace("x = 1\n" * 16, "x = 1\n" * 15), encoding="utf-8")
        self.assertTrue(self.passed("digest"), check.checks(self.repo, "digest"))


class TestSetupRepoCodebase(SmokeCase):
    def codebase(self):
        src = Path(self._tmp.name).resolve() / "codebase"
        (src / "pkg").mkdir(parents=True)
        (src / "pkg" / "mod.py").write_text("a = 1\n", encoding="utf-8")
        (src / "README.md").write_text("hi\n", encoding="utf-8")
        setup_repo.git(src, "init", "-q")
        setup_repo.git(src, "add", "-A")
        setup_repo.git(src, *setup_repo.IDENTITY, "commit", "-q", "-m", "c")
        (src / "junk.tmp").write_text("untracked\n", encoding="utf-8")
        return src

    def test_copies_only_tracked_files_in_both_layouts(self):
        src = self.codebase()
        for layout in ("root", "sidecar"):
            with self.subTest(layout=layout):
                dest = Path(self._tmp.name).resolve() / layout
                setup_repo.build(dest, layout, codebase=src)
                self.assertEqual((dest / "pkg" / "mod.py").read_text(encoding="utf-8"), "a = 1\n")
                self.assertTrue((dest / "README.md").is_file())
                self.assertFalse((dest / "junk.tmp").exists())
                tracked = setup_repo.git(dest, "ls-files").decode("utf-8").split()
                self.assertIn("pkg/mod.py", tracked)  # in the Day 0 commit
                self.assertEqual(len(setup_repo.git(dest, "rev-list", "--max-parents=0", "HEAD").split()), 1)

    def test_refuses_files_that_collide_with_what_genos_wrote(self):
        src = self.codebase()
        (src / "AGENTS.md").write_text("mine\n", encoding="utf-8")
        setup_repo.git(src, "add", "-A")
        with self.assertRaises(SystemExit) as ctx:
            setup_repo.build(self.repo, "root", codebase=src)
        self.assertIn("AGENTS.md", str(ctx.exception))

    def test_rejects_a_subdirectory_of_a_git_repo(self):
        src = self.codebase()
        with self.assertRaises(SystemExit):
            setup_repo.build(self.repo, "root", codebase=src / "pkg")
        self.assertFalse(self.repo.exists())

    def test_rejects_a_codebase_that_is_not_a_git_repo(self):
        plain = Path(self._tmp.name).resolve() / "plain"
        plain.mkdir()
        with self.assertRaises(SystemExit):
            setup_repo.build(self.repo, "root", codebase=plain)
        self.assertFalse(self.repo.exists())


class TestUnreadableBrain(SmokeCase):
    def test_missing_or_unparseable_progress_is_a_fail_line(self):
        genos = setup_repo.build(self.repo, "root")
        progress = genos / "brain" / "20_PROGRESS.yaml"
        progress.write_bytes(b"current_milestone: M1\nworking_on: [unterminated\n")
        for stage in ("kickoff", "shutdown", "legacy", "workforce", "retire"):
            with self.subTest(stage=stage, state="unparseable"):
                self.assertFalse(self.passed(stage))
        self.assertTrue(any("20_PROGRESS.yaml is readable" in m for ok, m in check.checks(self.repo, "shutdown") if not ok))
        progress.unlink()
        for stage in ("kickoff", "shutdown", "legacy", "workforce", "retire"):
            with self.subTest(stage=stage, state="missing"):
                self.assertFalse(self.passed(stage))
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(check.main([str(self.repo), "--stage", "shutdown"]), 1)
        self.assertIn("FAIL: 20_PROGRESS.yaml is readable", out.getvalue())


class TestSetupRepo(SmokeCase):
    def test_build_refuses_a_destination_inside_the_genos_checkout(self):
        dest = setup_repo.REPO / "tests" / "agent_smoke" / "_must_not_exist"
        with self.assertRaises(SystemExit):
            setup_repo.build(dest, "root")
        self.assertFalse(dest.exists())

    def test_build_refuses_a_non_empty_destination(self):
        self.repo.mkdir()
        (self.repo / "keep.txt").write_text("x\n", encoding="utf-8")
        with self.assertRaises(SystemExit):
            setup_repo.build(self.repo, "root")


def _brain_with_roadmap(root: Path, roadmap: str) -> Path:
    brain = root / "brain"
    brain.mkdir()
    (brain / "50_ROADMAP.md").write_bytes(roadmap.encode("utf-8"))
    return brain


class TestRecoveryParsing(unittest.TestCase):
    """genos_fixtures recovery parsing accepts every roadmap doctor.py accepts, given real content."""

    def test_completion_criteria_tolerant_forms(self):
        cases = {
            "canonical": "- **Completion criteria:**\n  - `python hello.py` prints it.\n- **Dependencies:** none",
            "inline": "- **Completion criteria:** `python hello.py` prints it.\n- **Dependencies:** none",
            "inline last line": "- **Status:** active\n- **Completion criteria:** `python hello.py` prints it.",
            "star bullets, deep indent": "- **Completion criteria:**\n    * `python hello.py` prints it.\n    * exit code 0\n",
            "blank line, column-0 bullets": "- **Completion criteria:**\n\n- `python hello.py` prints it.\n- **Dependencies:** none",
            "trailing spaces": "- **Completion criteria:**   \n  - `python hello.py` prints it.   \n- **Dependencies:** none",
            "indented label": "  - **Completion criteria:**\n      - `python hello.py` prints it.",
            "tab indent": "- **Completion criteria:**\n\t- `python hello.py` prints it.",
        }
        for name, body in cases.items():
            with self.subTest(name):
                criteria = fx.completion_criteria(body)
                self.assertIsNotNone(criteria)
                self.assertIn("python hello.py", criteria)
                self.assertNotIn("Dependencies", criteria)

    def test_completion_criteria_negative_forms(self):
        cases = {
            "missing label": "- **Status:** active\n- **Objective:** Greet.",
            "3.2 label": "- **Success criteria:**\n  - `python hello.py` prints it.",
            "_TBD_ bullet": "- **Completion criteria:**\n  - _TBD_\n- **Dependencies:** none",
            "_TBD_ inline": "- **Completion criteria:** _TBD_\n- **Dependencies:** none",
            "empty, next field follows": "- **Completion criteria:**\n- **Dependencies:** none",
            "empty at end": "- **Completion criteria:**   \n",
        }
        for name, body in cases.items():
            with self.subTest(name):
                self.assertIsNone(fx.completion_criteria(body))

    def test_milestone_status_is_bounded_to_its_section_and_tolerates_indentation(self):
        with tempfile.TemporaryDirectory() as tmp:
            brain = _brain_with_roadmap(
                Path(tmp),
                "# Roadmap\n\n## M1 — Greeter\n\n- **Objective:** Greet.\n\n"
                "## M2 — Farewell\n\n  - **Status:** active\n\n## M3 — Later\n\n- **Status:** `planned`\n",
            )
            self.assertIsNone(fx.milestone_status(brain, "M1"))  # must not borrow M2's Status
            self.assertEqual(fx.milestone_status(brain, "M2"), "active")
            self.assertEqual(fx.milestone_status(brain, "M3"), "planned")
            self.assertIsNone(fx.milestone_status(brain, "M4"))

    def test_recovery_facts_reads_a_tolerant_roadmap_and_rejects_a_borrowed_one(self):
        progress = 'schema_version: 3\ncurrent_milestone: M1\nsession_summary: "Paused mid-M1 after drafting hello.py."\n'
        tolerant = "## M1 — Greeter\n\n  - **Status:** active\n- **Completion criteria:**\n\n    * `python hello.py` prints it.   \n"
        borrowed = "## M1 — Greeter\n\n- **Status:** active\n\n## M2 — Farewell\n\n- **Status:** planned\n- **Completion criteria:**\n  - `python bye.py` prints it.\n"
        for name, roadmap, ok in (("tolerant", tolerant, True), ("borrowed", borrowed, False)):
            with self.subTest(name), tempfile.TemporaryDirectory() as tmp:
                brain = _brain_with_roadmap(Path(tmp), roadmap)
                (brain / "20_PROGRESS.yaml").write_bytes(progress.encode("utf-8"))
                if ok:
                    self.assertEqual(fx.recovery_facts(brain)["criteria"], "* `python hello.py` prints it.")
                else:
                    with self.assertRaises(AssertionError):
                        fx.recovery_facts(brain)


@unittest.skipUnless(setup_repo.legacy_available(), "needs genOS history (commit b11122f); CI uses a shallow checkout")
class TestLegacy(SmokeCase):
    def test_legacy_3_2_is_a_faithful_3_2_sidecar(self):
        genos = setup_repo.build(self.repo, "legacy-3.2")
        brain = genos / "brain"
        self.assertEqual(setup_repo.git(setup_repo.REPO, "show", "b11122f:templates/brain/60_AGENTS.md"), (brain / "60_AGENTS.md").read_bytes())
        progress = DOCTOR.parse_progress((brain / "20_PROGRESS.yaml").read_text(encoding="utf-8"))
        self.assertEqual(progress["schema_version"], "2")
        self.assertIn("current_scene", progress)  # a 3.2 key, kept
        self.assertNotIn("active_plan", progress)
        self.assertEqual((progress["current_milestone"], progress["last_agent"]), ("M1", "day0-fixture"))
        roadmap = (brain / "50_ROADMAP.md").read_text(encoding="utf-8")
        self.assertIn(setup_repo.LEGACY_M1_SECTION, roadmap)
        self.assertNotIn("_TBD_", fx.roadmap_sections(brain)["M1"])
        self.assertIn("`genOS/AGENTS.md`", (self.repo / "CLAUDE.md").read_text(encoding="utf-8"))
        self.assertFalse((self.repo / "AGENTS.md").exists())  # 3.2 setup created no root AGENTS.md pointer
        self.assertTrue((self.repo / ".agents" / "skills" / "genos-kickoff" / "SKILL.md").is_file())
        self.assertTrue((self.repo / ".cursor" / "rules" / "genos.mdc").is_file())
        tracked = setup_repo.git(self.repo, "ls-files").decode("utf-8").split()
        self.assertNotIn("genOS/AGENTS.md", tracked)  # the pre-DEC-014 .gitignore kept the kernel out of git
        self.assertIn("genOS/brain/50_ROADMAP.md", tracked)

    def test_legacy_stage_fails_on_3_2_and_passes_once_finished(self):
        genos = setup_repo.build(self.repo, "legacy-3.2")
        brain = genos / "brain"
        self.assertIn("hello.py", fx.completion_criteria(setup_repo.LEGACY_M1_SECTION.replace("Success criteria", "Completion criteria")))
        self.assertOnlyFails("legacy", "doctor.py brain is healthy", "kernel upgraded", "upgrade notices", "carried-over", "root AGENTS.md pointer", "tracked by git")
        # The agent's migration, per guides/prompts/update.md Phase 4-5 and guides/prompts/doctor.md:
        # 1. sync the kernel (CLI equivalent of the approved file sync).
        update.apply_update(update.plan_update(self.repo))
        # 2. doctor --fix: the mechanical repairs.
        changes = DOCTOR.fix(brain)
        self.assertIn("20_PROGRESS.yaml: added missing key 'active_plan'", changes)
        self.assertTrue(any(".gitignore: allowlisted" in change for change in changes), changes)
        # 3. what doctor still reports is the agent's manual migration.
        self.assertEqual(
            sorted(DOCTOR.run(brain)),
            [
                "20_PROGRESS.yaml: schema_version is '2', expected 3",
                "50_ROADMAP.md: active milestone M1 lacks '- **Completion criteria:**'",
            ],
        )
        fx.edit(brain / "50_ROADMAP.md", setup_repo.LEGACY_M1_SECTION, fx.M1_SECTION)  # 3.2 fields -> 4.x fields
        fx.set_key(brain / "20_PROGRESS.yaml", "schema_version", str(DOCTOR.SCHEMA_VERSION))  # last, per doctor.md
        self.assertEqual(DOCTOR.run(brain), [])
        self.assertOnlyFails("legacy", "root AGENTS.md pointer", "tracked by git")
        # 4. repo-root discovery (update.md: root CLAUDE.md "+ root AGENTS.md pointer if nested"), as genos init --sidecar writes it.
        (self.repo / "AGENTS.md").write_bytes(scaffold.SIDECAR_POINTER.encode("utf-8"))
        # 5. git add genOS/ (doctor --fix's hint) so fresh clones get the kernel.
        subprocess.run(["git", "add", "genOS/"], cwd=self.repo, check=True, capture_output=True)
        self.assertTrue(self.passed("legacy"), check.checks(self.repo, "legacy"))

        roadmap, pointer = brain / "50_ROADMAP.md", self.repo / "AGENTS.md"
        criterion = "  - `python hello.py` prints `Hello, genOS`."
        mutations = [
            ("_TBD_ criteria", lambda: fx.edit(roadmap, criterion, "  - _TBD_"), lambda: fx.edit(roadmap, "  - _TBD_", criterion), ("carried-over", "doctor.py")),
            ("criteria lost hello.py", lambda: fx.edit(roadmap, criterion, "  - The greeter works."), lambda: fx.edit(roadmap, "  - The greeter works.", criterion), ("carried-over",)),
            ("no root pointer", pointer.unlink, lambda: pointer.write_bytes(scaffold.SIDECAR_POINTER.encode("utf-8")), ("root AGENTS.md pointer",)),
            ("pointer names no kernel", lambda: pointer.write_bytes(b"# Project\n"), lambda: pointer.write_bytes(scaffold.SIDECAR_POINTER.encode("utf-8")), ("root AGENTS.md pointer",)),
            ("Vision lost", lambda: fx.edit(brain / "00_PROJECT.md", fx.VISION, "A different project."), lambda: fx.edit(brain / "00_PROJECT.md", "A different project.", fx.VISION), ("Vision",)),
        ]
        for name, break_it, restore, needles in mutations:
            with self.subTest(name):
                break_it()
                self.assertOnlyFails("legacy", *needles)
                restore()
                self.assertTrue(self.passed("legacy"), check.checks(self.repo, "legacy"))
