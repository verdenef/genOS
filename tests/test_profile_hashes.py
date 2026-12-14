import subprocess
import unittest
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


if __name__ == "__main__":
    unittest.main()
