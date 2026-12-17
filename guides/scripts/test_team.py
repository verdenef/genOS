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
from test_doctor import PROGRESS, make_brain  # noqa: E402
from test_hook import GIT_ENV  # noqa: E402

IN_FLIGHT = PROGRESS.replace("working_on: []", 'working_on:  # sole list\n  - "Login form (owner: a@b, since: 2026-12-17)"\n  - "Second"').replace(
    "active_plan: null", "active_plan: docs/plans/login.md"
)


class TestStart(unittest.TestCase):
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
        done = subprocess.run(["git", "-c", "commit.gpgsign=false", *args], cwd=repo or self.repo, env=GIT_ENV, capture_output=True, text=True)
        if ok:
            self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        return done.stdout

    def commit(self, message: str):
        self.git("add", "-A")
        self.git("commit", "-q", "-m", message)

    def script(self, name: str, *args, repo: Path = None) -> tuple[int, str]:
        done = subprocess.run([sys.executable, f"genOS/guides/scripts/{name}", *args], cwd=repo or self.repo, env=GIT_ENV, capture_output=True, text=True)
        return done.returncode, done.stdout + done.stderr

    def read(self, rel: str, repo: Path = None) -> dict:
        return doctor.parse_progress(((repo or self.repo) / "genOS" / "brain" / rel).read_text(encoding="utf-8"))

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


if __name__ == "__main__":
    unittest.main()
