import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SCRIPTS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS_DIR))

import doctor  # noqa: E402
import team  # noqa: E402
from test_doctor import PROGRESS, make_brain  # noqa: E402
from test_hook import GIT_ENV  # noqa: E402

IN_FLIGHT = PROGRESS.replace("working_on: []", 'working_on:  # sole list\n  - "Login form (owner: a@b, since: 2026-12-17)"\n  - "Second"').replace(
    "active_plan: null", "active_plan: docs/plans/login.md"
)


class TeamRepo(unittest.TestCase):
    """A repository with genOS in a sidecar, on main, with one commit."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.base = Path(self._tmp.name).resolve()
        self.repo = self.base / "origin"
        self.repo.mkdir()
        self.brain = make_brain(self.repo)
        scripts = self.repo / "genOS" / "guides" / "scripts"
        scripts.mkdir(parents=True)
        for name in ("doctor.py", "hook.py", "team.py"):
            shutil.copy(SCRIPTS_DIR / name, scripts / name)
        self.git("init", "-q")
        self.git("symbolic-ref", "HEAD", "refs/heads/main")
        self.commit("baseline")

    def tearDown(self):
        self._tmp.cleanup()

    def git(self, *args, repo: Path = None, ok: bool = True) -> str:
        env = {k: v for k, v in GIT_ENV.items() if k not in ("GIT_EDITOR", "VISUAL", "EDITOR")}
        done = subprocess.run(["git", "-c", "commit.gpgsign=false", "-c", "core.editor=false", *args], cwd=repo or self.repo, env=env, capture_output=True, text=True)
        if ok:
            self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        return done.stdout

    def commit(self, message: str):
        self.git("add", "-A")
        self.git("commit", "-q", "-m", message)

    def script(self, name: str, *args, repo: Path = None) -> tuple[int, str]:
        done = subprocess.run([sys.executable, "-B", f"genOS/guides/scripts/{name}", *args], cwd=repo or self.repo, env=GIT_ENV, capture_output=True, text=True)
        return done.returncode, done.stdout + done.stderr

    def read(self, rel: str, repo: Path = None) -> dict:
        return doctor.parse_progress(((repo or self.repo) / "genOS" / "brain" / rel).read_text(encoding="utf-8"))


class TestStart(TeamRepo):
    def test_start_copies_the_pointer_and_scope_and_starts_empty(self):
        (self.brain / "20_PROGRESS.yaml").write_text(IN_FLIGHT, encoding="utf-8")
        self.git("checkout", "-q", "-b", "feat/login")
        code, out = self.script("team.py", "start")
        self.assertEqual(code, 0, out)
        data = self.read("progress/feat/login.yaml")
        self.assertEqual((data["schema_version"], data["current_milestone"], data["systems_in_scope"]), ("3", "M1", ["Core"]))
        for key in ("working_on", "blocked", "known_issues"):
            self.assertEqual(data[key], [], key)
        for key in ("active_plan", "session_summary", "last_agent", "last_ide", "last_updated"):
            self.assertIsNone(data[key], key)
        self.assertEqual((self.brain / "20_PROGRESS.yaml").read_text(encoding="utf-8"), IN_FLIGHT)
        code, out = self.script("doctor.py")
        self.assertEqual(code, 0, out)

    def test_move_takes_the_work_and_leaves_the_pointer(self):
        shared = self.brain / "20_PROGRESS.yaml"
        crlf = IN_FLIGHT.replace("\n", "\r\n").encode("utf-8")
        shared.write_bytes(crlf)
        self.git("checkout", "-q", "-b", "feat/login")
        code, out = self.script("team.py", "start", "--move")
        self.assertEqual(code, 0, out)
        self.assertEqual((self.brain / "progress/feat/login.yaml").read_bytes(), crlf)
        left = self.read("20_PROGRESS.yaml")
        self.assertEqual((left["working_on"], left["active_plan"], left["current_milestone"], left["systems_in_scope"]), ([], None, "M1", ["Core"]))
        self.assertIn("moved to a branch progress file", left["session_summary"])
        self.assertNotIn(b"\n", shared.read_bytes().replace(b"\r\n", b""))
        self.assertIn(b"# comment line", shared.read_bytes())
        code, out = self.script("doctor.py")
        self.assertEqual(code, 0, out)

    def test_start_refuses_without_changing_anything(self):
        def refuses(text, *args):
            code, out = self.script("team.py", "start", *args)
            self.assertNotEqual(code, 0)
            self.assertIn(text, out)
            self.assertNotIn("Traceback", out)

        refuses("main is the default branch")
        self.assertFalse((self.brain / "progress").exists())
        self.git("checkout", "-q", "-b", "feat/login")
        self.assertEqual(self.script("team.py", "start")[0], 0)
        before = (self.brain / "progress/feat/login.yaml").read_bytes()
        refuses("already exists", "--move")
        self.assertEqual((self.brain / "progress/feat/login.yaml").read_bytes(), before)
        self.assertEqual((self.brain / "20_PROGRESS.yaml").read_text(encoding="utf-8"), PROGRESS)
        self.git("checkout", "-q", "--detach")
        refuses("no branch is checked out")

    def test_start_undoes_itself_when_the_folder_differs_in_case(self):
        if not (self.repo / "GENOS").exists():
            self.skipTest("needs a case-insensitive file system")
        self.git("checkout", "-q", "-b", "feat/login")
        self.assertEqual(self.script("team.py", "start")[0], 0)
        self.commit("start")
        (self.brain / "20_PROGRESS.yaml").write_text(IN_FLIGHT, encoding="utf-8")
        self.git("checkout", "-q", "--detach")
        self.git("symbolic-ref", "HEAD", "refs/heads/Feat/other")
        code, out = self.script("team.py", "start", "--move")
        self.assertNotEqual(code, 0, out)
        self.assertIn("letter case", out)
        self.assertNotIn("Traceback", out)
        self.assertEqual((self.brain / "20_PROGRESS.yaml").read_text(encoding="utf-8"), IN_FLIGHT)
        self.assertEqual(list(doctor.progress_files(self.brain)), ["feat/login"])

    def test_start_reports_success_for_a_name_the_output_encoding_lacks(self):
        self.git("checkout", "-q", "-b", "feat/\u3042")
        with mock.patch.dict(GIT_ENV, {"PYTHONIOENCODING": "ascii"}):
            code, out = self.script("team.py", "start", "--move")
        self.assertEqual(code, 0, out)
        self.assertIn("active progress file on feat/\\u3042", out)

    def test_default_branch_comes_from_origin_then_main_then_the_caller(self):
        self.git("branch", "-m", "main", "trunk")
        self.git("checkout", "-q", "-b", "feat/login")
        code, out = self.script("team.py", "start")
        self.assertNotEqual(code, 0)
        self.assertIn("pass --default NAME", out)
        self.assertEqual(self.script("team.py", "start", "--default", "trunk")[0], 0)
        self.git("checkout", "-q", "trunk")
        self.git("clone", "-q", str(self.repo), str(self.base / "clone"))
        code, out = self.script("team.py", "start", repo=self.base / "clone")
        self.assertNotEqual(code, 0)
        self.assertIn("trunk is the default branch", out)

    def test_two_branches_shut_down_and_merge_without_a_progress_conflict(self):
        for branch in ("feat/login", "feat/export"):
            self.git("checkout", "-q", "-b", branch, "main")
            self.assertEqual(self.script("team.py", "start")[0], 0)
            path = self.brain / "progress" / f"{branch}.yaml"
            path.write_text(path.read_text(encoding="utf-8").replace("session_summary: null", f'session_summary: "Handoff of {branch}"'), encoding="utf-8")
            self.commit(f"shutdown {branch}")
        clone = self.base / "clone"
        self.git("clone", "-q", "-b", "feat/login", str(self.repo), str(clone))
        self.assertEqual(doctor.active_progress(clone / "genOS" / "brain", doctor.current_branch(clone)).name, "login.yaml")
        self.assertEqual(self.read("progress/feat/login.yaml", clone)["session_summary"], "Handoff of feat/login")
        self.git("checkout", "-q", "main")
        self.git("merge", "-q", "--no-edit", "feat/login")
        self.git("merge", "-q", "--no-edit", "feat/export")  # fails the test on a conflict
        self.assertEqual((self.brain / "20_PROGRESS.yaml").read_text(encoding="utf-8"), PROGRESS)
        for branch in ("feat/login", "feat/export"):
            self.assertEqual(self.read(f"progress/{branch}.yaml")["session_summary"], f"Handoff of {branch}")
        code, out = self.script("doctor.py")
        self.assertEqual(code, 0, out)
        self.assertEqual(out.count("NOTICE: progress/"), 2)


class TestCoordination(TeamRepo):
    """Two developers with separate clones of one shared repository (DEC-025)."""

    def setUp(self):
        super().setUp()
        self.git("config", "receive.denyCurrentBranch", "ignore")
        self.git("checkout", "-q", "--detach")  # the shared repository has no work of its own
        self.alice, self.bob = (self.base / name for name in ("alice", "bob"))
        for clone in (self.alice, self.bob):
            self.git("clone", "-q", "-b", "main", str(self.repo), str(clone))

    def save(self, repo: Path, message: str, *, author: str = "t", when: str = "", push: bool = True):
        env = {"GIT_AUTHOR_NAME": author, **({"GIT_COMMITTER_DATE": when} if when else {})}
        with mock.patch.dict(GIT_ENV, env):
            self.git("add", "-A", repo=repo)
            self.git("commit", "-q", "-m", message, repo=repo)
        if push:
            self.git("push", "-q", "origin", "HEAD", repo=repo)

    def branch(self, repo: Path, name: str, **progress):
        """Start a work branch and set the given keys (raw YAML) in its progress file."""
        self.git("checkout", "-q", "-b", name, repo=repo)
        code, out = self.script("team.py", "start", repo=repo)
        self.assertEqual(code, 0, out)
        path = repo / "genOS/brain/progress" / f"{name}.yaml"
        path.write_text(team.reset_keys(path.read_text(encoding="utf-8"), progress), encoding="utf-8")

    def decide(self, repo: Path, number: str, title: str, status: str = "accepted"):
        path = repo / "genOS/brain/30_DECISIONS.md"
        text = path.read_text(encoding="utf-8")
        row = "| DEC-001 | accepted | 2026-12-12 | First |\n"
        text = text.replace(row, row + f"| {number} | {status} | 2026-12-17 | {title} |\n")
        path.write_text(text + f"\n### {number}: {title}\n- **Status:** {status}\n- **Reason:** {number} is new.\n", encoding="utf-8")

    def task(self, repo: Path, number: str, title: str):
        path = repo / "genOS/brain/40_BACKLOG.md"
        path.write_text(path.read_text(encoding="utf-8").replace("## Todo\n", f"## Todo\n\n- [{number}] {title}\n", 1), encoding="utf-8")

    def team(self, repo: Path, *args, code: int = 0) -> str:
        got, out = self.script("team.py", *args, repo=repo)
        self.assertEqual(got, code, out)
        self.assertNotIn("Traceback", out)
        return out

    def merge_to_main(self, repo: Path, how: str, branch: str):
        self.git("checkout", "-q", "main", repo=repo)
        self.git("pull", "-q", "--ff-only", "origin", "main", repo=repo)
        if how == "merge":
            self.git("merge", "-q", "--no-ff", "--no-edit", branch, repo=repo)
        elif how == "squash":
            self.git("merge", "-q", "--squash", branch, repo=repo)
            self.git("commit", "-q", "-m", f"Land {branch}", repo=repo)
        else:
            self.git("merge", "-q", "--ff-only", branch, repo=repo)  # already rebased onto main
        self.git("push", "-q", "origin", "main", repo=repo)

    # next-id and renumber

    def test_next_id_sees_unmerged_branches_and_uncommitted_entries(self):
        self.assertEqual(self.team(self.bob, "next-id", "DEC").strip(), "DEC-002")
        self.assertEqual(self.team(self.bob, "next-id", "TASK").strip(), "TASK-001")
        self.branch(self.alice, "feat/login")
        self.decide(self.alice, "DEC-002", "Login uses sessions")
        self.task(self.alice, "TASK-023", "Login form")
        self.assertEqual(self.team(self.alice, "next-id", "DEC").strip(), "DEC-003")  # not committed yet
        self.save(self.alice, "login")
        self.git("fetch", "-q", repo=self.bob)
        self.assertEqual(self.team(self.bob, "next-id", "DEC").strip(), "DEC-003")
        self.assertEqual(self.team(self.bob, "next-id", "TASK").strip(), "TASK-024")

    def test_next_id_works_without_git(self):
        for item in sorted((self.repo / ".git").rglob("*"), reverse=True):
            item.chmod(0o700)
        shutil.rmtree(self.repo / ".git")
        out = self.team(self.repo, "next-id", "DEC")
        self.assertIn("DEC-002", out.splitlines())
        self.assertIn("NOTE:", out)

    def test_renumber_changes_only_this_branchs_own_mentions(self):
        (self.alice / "old.txt").write_text("An example that says DEC-002.\n", encoding="utf-8")
        self.save(self.alice, "a mention that predates both branches")
        self.git("pull", "-q", repo=self.bob)
        self.branch(self.bob, "feat/export")
        self.decide(self.bob, "DEC-002", "Export as CSV")
        (self.bob / "export.py").write_bytes(b"# DEC-002, not DEC-0021 or XDEC-002\r\n# caf\xe9 DEC-002\r\n")
        self.save(self.bob, "export")
        with open(self.bob / "old.txt", "a", encoding="utf-8") as handle:
            handle.write("Ours is DEC-002.\n")
        (self.bob / "new.txt").write_text("untracked DEC-002\n", encoding="utf-8")
        out = self.team(self.bob, "renumber", "DEC-002", "DEC-005")
        self.assertIn("old.txt", out)
        self.assertEqual((self.bob / "export.py").read_bytes(), b"# DEC-005, not DEC-0021 or XDEC-002\r\n# caf\xe9 DEC-005\r\n")
        self.assertEqual((self.bob / "new.txt").read_text(encoding="utf-8"), "untracked DEC-005\n")
        self.assertEqual((self.bob / "old.txt").read_text(encoding="utf-8"), "An example that says DEC-002.\nOurs is DEC-005.\n")
        decisions = (self.bob / "genOS/brain/30_DECISIONS.md").read_text(encoding="utf-8")
        self.assertNotIn("DEC-002", decisions)
        self.assertIn("### DEC-005: Export as CSV", decisions)
        self.assertEqual(self.script("doctor.py", repo=self.bob)[0], 0)

    def test_renumber_refuses_without_changing_anything(self):
        self.branch(self.alice, "feat/login")
        self.decide(self.alice, "DEC-002", "Login uses sessions")
        self.save(self.alice, "login")
        self.branch(self.bob, "feat/export")
        self.decide(self.bob, "DEC-003", "Export as CSV")
        self.save(self.bob, "export")
        self.git("fetch", "-q", repo=self.bob)
        path = self.bob / "genOS/brain/30_DECISIONS.md"
        before = path.read_bytes()
        for old, new, why in (
            ("DEC-003", "DEC-002", "already used"),
            ("DEC-001", "DEC-009", "already on main"),
            ("DEC-008", "DEC-009", "no DEC-008"),
            ("DEC-003", "TASK-009", "same kind"),
            ("DEC-003", "nonsense", "same kind"),
        ):
            with self.subTest(old=old, new=new):
                self.assertIn(why, self.team(self.bob, "renumber", old, new, code=1))
                self.assertEqual(path.read_bytes(), before)

    # board

    def test_board_shows_each_branch_overlap_blocked_age_and_decisions_not_landed(self):
        self.assertIn("No branch", self.team(self.bob, "board"))
        self.branch(self.alice, "feat/login", working_on='["TASK-023 login form"]')
        self.decide(self.alice, "DEC-002", "Login uses sessions")
        self.save(self.alice, "login", author="alice")
        self.branch(self.bob, "feat/export", working_on='["TASK-023 export"]', blocked='["needs the export format from alice"]')
        self.save(self.bob, "export", author="bob", when="2020-01-01T00:00:00")
        self.git("checkout", "-q", "main", repo=self.bob)
        self.git("fetch", "-q", repo=self.bob)
        out = self.team(self.bob, "board")
        lines = out.splitlines()
        login = next(line for line in lines if line.startswith("feat/login"))
        export = next(line for line in lines if line.startswith("feat/export"))
        for part in ("alice", "M1", "Core", "TASK-023 login form"):
            self.assertIn(part, login)
        self.assertRegex(export, r"bob, \d+ years")
        self.assertIn("OVERLAP: Core is in scope on feat/export, feat/login", lines)
        self.assertIn("OVERLAP: TASK-023 is in progress on feat/export, feat/login", lines)
        self.assertIn("BLOCKED: feat/export: needs the export format from alice", lines)
        self.assertIn("DECISION NOT LANDED: DEC-002 Login uses sessions (accepted, on feat/login)", lines)
        self.assertEqual(out.count("feat/export "), 1 + out.count("on feat/export "))  # its local and remote copies are one row

    def test_board_survives_text_it_cannot_trust(self):
        self.branch(self.alice, "feat/login", blocked='["\x1b[2Jcleared"]')
        self.save(self.alice, "login")
        self.branch(self.bob, "feat/export")
        (self.bob / "genOS/brain/progress/feat/export.yaml").write_text("not yaml\n", encoding="utf-8")
        self.save(self.bob, "export")
        self.git("fetch", "-q", repo=self.alice)
        out = self.team(self.alice, "board")
        self.assertNotIn("\x1b", out)
        self.assertIn("UNREADABLE: feat/export", out)

    def test_board_drops_landed_work(self):
        for how in ("merge", "squash"):
            with self.subTest(how=how):
                name = f"feat/{how}"
                number = {"merge": "DEC-002", "squash": "DEC-003"}[how]
                self.branch(self.alice, name)
                self.decide(self.alice, number, f"By {how}")
                self.save(self.alice, "work")
                (self.alice / f"genOS/brain/progress/{name}.yaml").unlink()
                self.save(self.alice, "land")
                self.assertIn(f"DECISION NOT LANDED: {number}", self.team(self.alice, "board"))  # reviewed, not merged
                self.merge_to_main(self.alice, how, name)
                out = self.team(self.alice, "board")
                self.assertNotIn(name, out)
        self.branch(self.alice, "feat/unlanded")
        self.save(self.alice, "merged with its progress file")
        self.merge_to_main(self.alice, "merge", "feat/unlanded")
        self.assertNotIn("feat/unlanded", self.team(self.alice, "board"))
        self.git("checkout", "-q", "-b", "feat/old", repo=self.bob)
        (self.bob / "b.txt").write_text("b\n", encoding="utf-8")
        self.save(self.bob, "old branch")
        path = self.alice / "genOS/brain/30_DECISIONS.md"
        path.write_text(path.read_text(encoding="utf-8").replace("| First |", "| Renamed |"), encoding="utf-8")
        self.save(self.alice, "rename DEC-001")
        self.git("fetch", "-q", repo=self.alice)
        self.assertNotIn("DEC-001", self.team(self.alice, "board"))  # the old title on feat/old is not a new decision

    # catchup

    def test_catchup_on_main_lists_what_an_old_summary_misses(self):
        self.assertIn("Nothing landed", self.team(self.bob, "catchup"))
        self.branch(self.alice, "feat/login")
        self.decide(self.alice, "DEC-002", "Login uses sessions")
        (self.alice / "genOS/brain/systems/Core.md").write_text("# Core\n\nChanged.\n", encoding="utf-8")
        self.save(self.alice, "work")
        (self.alice / "genOS/brain/progress/feat/login.yaml").unlink()
        self.save(self.alice, "ready")
        self.merge_to_main(self.alice, "squash", "feat/login")
        self.git("fetch", "-q", repo=self.bob)
        out = self.team(self.bob, "catchup")
        self.assertIn("1 commit behind origin/main", out)
        self.git("pull", "-q", repo=self.bob)
        out = self.team(self.bob, "catchup")
        self.assertNotIn("behind", out)
        self.assertRegex(out, r"LANDED: \w+ t, .*: Land feat/login")
        self.assertIn("DECISION: DEC-002 Login uses sessions (accepted)", out)
        self.assertIn("CHANGED: genOS/brain/systems/Core.md", out)

    def test_catchup_on_a_branch_lists_new_and_changed_decisions_and_collisions(self):
        self.branch(self.bob, "feat/export")
        self.decide(self.bob, "DEC-002", "Export as CSV")
        self.task(self.bob, "TASK-001", "Export")
        self.decide(self.alice, "DEC-002", "Login uses sessions")
        path = self.alice / "genOS/brain/30_DECISIONS.md"
        path.write_text(path.read_text(encoding="utf-8").replace("DEC-001 | accepted", "DEC-001 | superseded").replace("First\n- **Status:** accepted", "First\n- **Status:** superseded"), encoding="utf-8")
        self.task(self.alice, "TASK-001", "Export")  # the same entry on both sides is not a collision
        self.save(self.alice, "login")
        self.git("fetch", "-q", repo=self.bob)
        out = self.team(self.bob, "catchup")
        self.assertIn("1 commit behind origin/main", out)
        self.assertIn("DECISION: DEC-001 First (accepted -> superseded)", out)
        self.assertIn("DECISION: DEC-002 Login uses sessions (accepted)", out)
        self.assertIn("COLLISION: DEC-002", out)
        self.assertNotIn("COLLISION: TASK", out)

    # landing

    def test_land_check_names_each_thing_left_to_do(self):
        self.assertIn("default branch", self.team(self.bob, "land-check", code=1))
        self.branch(self.bob, "feat/export")
        shared = self.bob / "genOS/brain/20_PROGRESS.yaml"
        shared.write_text(shared.read_text(encoding="utf-8").replace("Did things: all of them.", "Mine."), encoding="utf-8")
        self.save(self.bob, "export")
        (self.alice / "a.txt").write_text("a\n", encoding="utf-8")
        self.save(self.alice, "moves main")
        self.git("fetch", "-q", repo=self.bob)
        out = self.team(self.bob, "land-check", code=1)
        self.assertEqual(out.count("FAIL:"), 3, out)
        for part in ("origin/main", "progress/feat/export.yaml", "20_PROGRESS.yaml"):
            self.assertIn(part, out)
        self.git("push", "-q", "origin", "HEAD:main", "--force", repo=self.bob)  # someone merged without landing
        self.git("fetch", "-q", repo=self.alice)
        self.git("checkout", "-q", "-b", "feat/later", "origin/main", repo=self.alice)
        (self.alice / "b.txt").write_text("b\n", encoding="utf-8")
        self.save(self.alice, "later")
        self.assertIn("OK:", self.team(self.alice, "land-check"))  # that leftover is not this branch's doing

    def test_land_check_allows_a_milestone_move_with_a_fresh_summary_and_start_move(self):
        self.git("checkout", "-q", "-b", "feat/done", repo=self.bob)
        brain = self.bob / "genOS/brain"
        roadmap, shared = brain / "50_ROADMAP.md", brain / "20_PROGRESS.yaml"
        text = roadmap.read_text(encoding="utf-8")
        for old, new in (("| M1 | \u2014 | active", "| M1 | \u2014 | done"), ("| M2 | \u2014 | planned", "| M2 | \u2014 | active"), ("- **Status:** active", "- **Status:** done"), ("- **Status:** planned", "- **Status:** active")):
            self.assertIn(old, text)
            text = text.replace(old, new)
        roadmap.write_text(text, encoding="utf-8")
        shared.write_text(PROGRESS.replace("current_milestone: M1", "current_milestone: M2"), encoding="utf-8")
        self.save(self.bob, "finish M1")
        self.assertIn("session_summary", self.team(self.bob, "land-check", code=1))
        shared.write_text(shared.read_text(encoding="utf-8").replace("Did things: all of them.", "M1 is done."), encoding="utf-8")
        self.save(self.bob, "fresh summary")
        self.assertIn("OK:", self.team(self.bob, "land-check"))
        self.git("checkout", "-q", "-b", "feat/moved", "main", repo=self.alice)
        self.team(self.alice, "start", "--move")
        (self.alice / "genOS/brain/progress/feat/moved.yaml").unlink()
        self.save(self.alice, "moved")
        self.assertIn("OK:", self.team(self.alice, "land-check"))
        self.merge_to_main(self.alice, "merge", "feat/moved")
        self.git("checkout", "-q", "-b", "feat/after-move", "main", repo=self.alice)
        alice_shared = self.alice / "genOS/brain/20_PROGRESS.yaml"
        alice_shared.write_text(alice_shared.read_text(encoding="utf-8").replace("working_on: []", 'working_on:\n  - "Hijacked"'), encoding="utf-8")
        self.save(self.alice, "touch 20_PROGRESS after move")
        self.assertIn("20_PROGRESS.yaml", self.team(self.alice, "land-check", code=1))

    def test_two_branches_with_the_same_id_land_by_merge_squash_and_rebase(self):
        for how in ("merge", "squash", "rebase"):
            with self.subTest(how=how):
                self.git("fetch", "-q", repo=self.alice)
                number = self.team(self.alice, "next-id", "DEC").strip()
                for repo, name in ((self.alice, f"a/{how}"), (self.bob, f"b/{how}")):  # both pick it before either pushes
                    self.git("fetch", "-q", repo=repo)
                    self.git("checkout", "-q", "--detach", "origin/main", repo=repo)
                    self.branch(repo, name)
                    self.decide(repo, number, f"From {name}")
                    self.save(repo, name, push=False)
                for repo, name in ((self.alice, f"a/{how}"), (self.bob, f"b/{how}")):
                    self.git("fetch", "-q", repo=repo)
                    if "COLLISION" in self.team(repo, "catchup"):
                        self.team(repo, "renumber", number, self.team(repo, "next-id", "DEC").strip())
                        self.save(repo, "renumber", push=False)
                    if how == "rebase":  # one commit first, so the renumbered entry is replayed once
                        self.git("reset", "-q", "--soft", self.git("merge-base", "HEAD", "origin/main", repo=repo).strip(), repo=repo)
                        self.save(repo, name, push=False)
                    self.git("rebase" if how == "rebase" else "merge", "origin/main", repo=repo, ok=False)
                    path = repo / "genOS/brain/30_DECISIONS.md"
                    text = path.read_text(encoding="utf-8")
                    if "<<<<<<<" in text:  # the decision log conflicts by design: keep both entries
                        path.write_text("".join(line for line in text.splitlines(keepends=True) if line[:7] not in ("<<<<<<<", "=======", ">>>>>>>")), encoding="utf-8")
                        self.git("add", "-A", repo=repo)
                        self.git("-c", "core.editor=true", "rebase" if how == "rebase" else "merge", "--continue", repo=repo)
                    (repo / f"genOS/brain/progress/{name}.yaml").unlink()
                    self.save(repo, "land")
                    self.assertIn("OK:", self.team(repo, "land-check"))
                    self.merge_to_main(repo, how, name)
                code, out = self.script("doctor.py", repo=self.bob)
                self.assertEqual(code, 0, out)
                text = (self.bob / "genOS/brain/30_DECISIONS.md").read_text(encoding="utf-8")
                for name in (f"a/{how}", f"b/{how}"):
                    self.assertEqual(text.count(f": From {name}\n"), 1, text)
                self.assertEqual(doctor.progress_files(self.bob / "genOS/brain"), {})


if __name__ == "__main__":
    unittest.main()
