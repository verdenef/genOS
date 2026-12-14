import contextlib
import io
import os
import subprocess
import tempfile
import unittest
import unittest.mock
from pathlib import Path

from genos_cli import profile_hashes
from genos_cli.kernel import KERNEL, kernel_files

REPO = Path(__file__).resolve().parents[1]


def _git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=REPO, capture_output=True, text=True, check=True).stdout.strip()


def _full_history() -> bool:
    try:
        return _git("rev-parse", "--is-shallow-repository") == "false"
    except (OSError, subprocess.CalledProcessError):
        return False


class TestShippedProfileAllowlist(unittest.TestCase):
    def test_digest_ignores_crlf(self):
        self.assertEqual(profile_hashes.digest(b"a\r\nb\r\n"), profile_hashes.digest(b"a\nb\n"))
        self.assertNotEqual(profile_hashes.digest(b"a\nb\n"), profile_hashes.digest(b"a\nc\n"))

    def test_allowlist_has_every_current_bundled_profile_file(self):
        allow = profile_hashes.load()
        missing = [
            rel
            for rel in kernel_files(("profiles",))
            if profile_hashes.is_profile_file(rel)
            and profile_hashes.digest((KERNEL / rel).read_bytes()) not in allow.get(rel, ())
        ]
        self.assertEqual(missing, [], f"regenerate {profile_hashes.ALLOWLIST.name}: python src/genos_cli/profile_hashes.py")

    def test_allowlist_is_json_of_sorted_digest_lists(self):
        text = profile_hashes.ALLOWLIST.read_text(encoding="utf-8")
        self.assertEqual(text, profile_hashes.render({k: set(v) for k, v in profile_hashes.load().items()}))

    @unittest.skipUnless(_full_history(), "needs full git history (CI uses a shallow checkout)")
    def test_regenerating_from_git_history_is_identical(self):
        self.assertEqual(
            profile_hashes.render(profile_hashes.generate(REPO)),
            profile_hashes.ALLOWLIST.read_text(encoding="utf-8").replace("\r\n", "\n"),
        )


class TestAllowlistLoadFailsSafe(unittest.TestCase):
    def _load_with(self, content):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "shipped_profiles.json"
            if content is not None:
                path.write_bytes(content)
            profile_hashes.load.cache_clear()
            err = io.StringIO()
            try:
                with unittest.mock.patch.object(profile_hashes, "ALLOWLIST", path), contextlib.redirect_stderr(err):
                    return profile_hashes.load(), err.getvalue()
            finally:
                profile_hashes.load.cache_clear()

    def test_missing_file_means_nothing_is_pristine(self):
        data, err = self._load_with(None)
        self.assertEqual(data, {})
        self.assertEqual(err.count("NOTICE"), 1)

    def test_corrupt_json_bad_encoding_and_wrong_shapes_return_empty_with_one_notice(self):
        for bad in (b"{not json", b"\xff\xfe\x00bad", b'["a"]', b'{"profiles/x/y": "abc"}', b'{"profiles/x/y": [1]}', b'{"profiles/x/y": null}'):
            with self.subTest(bad=bad):
                data, err = self._load_with(bad)
                self.assertEqual(data, {})
                self.assertEqual(err.count("NOTICE"), 1)

    def test_valid_file_loads_without_notice(self):
        data, err = self._load_with(b'{"profiles/x/y": ["abc"]}')
        self.assertEqual(data, {"profiles/x/y": frozenset({"abc"})})
        self.assertEqual(err, "")


def _git_ok(cwd, *args):
    subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false", *args],
        cwd=cwd, capture_output=True, check=True,
    )


class TestGeneratorCli(unittest.TestCase):
    def _repo(self, tmp, files):
        repo = Path(tmp) / "repo"
        (repo / "src" / "genos_cli").mkdir(parents=True)
        (repo / "profiles").mkdir()
        _git_ok(repo, "init", "-q")
        for rel, data in files.items():
            (repo / rel).parent.mkdir(parents=True, exist_ok=True)
            (repo / rel).write_bytes(data)
        _git_ok(repo, "add", "-A")
        _git_ok(repo, "commit", "-q", "--allow-empty", "-m", "x")
        return repo

    def _run(self, argv, cwd):
        old, err = os.getcwd(), io.StringIO()
        os.chdir(cwd)
        try:
            with contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
                return profile_hashes.main(argv), err.getvalue()
        finally:
            os.chdir(old)

    def test_generates_into_repo_from_any_cwd_and_ignores_untracked_junk(self):
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as elsewhere:
            repo = self._repo(tmp, {"profiles/a/profile.yaml": b"id: a\n"})
            (repo / "profiles" / "a" / "junk.txt").write_bytes(b"junk")
            code, _ = self._run([str(repo)], elsewhere)
            self.assertEqual(code, 0)
            out = repo / "src" / "genos_cli" / "shipped_profiles.json"
            self.assertEqual(
                out.read_text(encoding="utf-8"),
                profile_hashes.render({"profiles/a/profile.yaml": {profile_hashes.digest(b"id: a\n")}}),
            )

    def test_empty_result_refuses_and_writes_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = self._repo(tmp, {"profiles/README.md": b"x"})
            code, err = self._run([str(repo)], tmp)
            self.assertNotEqual(code, 0)
            self.assertIn("error", err)
            self.assertFalse((repo / "src" / "genos_cli" / "shipped_profiles.json").exists())

    def test_missing_profiles_dir_refuses(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "repo"
            repo.mkdir()
            _git_ok(repo, "init", "-q")
            code, err = self._run([str(repo)], tmp)
            self.assertNotEqual(code, 0)
            self.assertIn("profiles", err)

    def test_subdirectory_of_a_repo_refuses(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = self._repo(tmp, {"profiles/a/profile.yaml": b"id: a\n", "sub/profiles/a/p.yaml": b"x"})
            code, err = self._run([str(repo / "sub")], tmp)
            self.assertNotEqual(code, 0)
            self.assertIn("top level", err)


if __name__ == "__main__":
    unittest.main()
