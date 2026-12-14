"""Allowlist of every profile file genOS ever shipped, so `genos update` can tell pristine from edited.

An installed profiles/<dir>/... file whose content matches ANY shipped version of that path is pristine
(an untouched copy from an older release) and is updated silently; only content matching no shipped
version is a user edit (a profile conflict). Hashes are sha256 of LF-normalised bytes (CRLF -> LF), so
Windows autocrlf checkouts still match.

The data lives in shipped_profiles.json beside this module: inside the genos_cli package (bundled in the
wheel), outside the kernel (never synced into projects).

Regenerate after changing anything under profiles/ (a test fails until you do), from a full git checkout:
    python src/genos_cli/profile_hashes.py
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

ALLOWLIST = Path(__file__).with_name("shipped_profiles.json")


def digest(data: bytes) -> str:
    return hashlib.sha256(data.replace(b"\r\n", b"\n")).hexdigest()


def is_profile_file(rel: str) -> bool:
    """profiles/<dir>/... (not profiles/README.md, not project-owned profiles/local/)."""
    parts = rel.split("/")
    return parts[0] == "profiles" and len(parts) > 2 and parts[1] != "local"


@lru_cache(maxsize=None)
def load() -> dict[str, frozenset[str]]:
    """{profiles/<path>: shipped digests}. A missing file means nothing is known pristine (all edits conflict)."""
    try:
        data = json.loads(ALLOWLIST.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}
    return {rel: frozenset(hashes) for rel, hashes in data.items()}


def is_shipped(rel: str, data: bytes) -> bool:
    return digest(data) in load().get(rel, ())


def render(mapping: dict[str, set[str]]) -> str:
    return json.dumps({rel: sorted(mapping[rel]) for rel in sorted(mapping)}, indent=2) + "\n"


def _git(repo: Path, *args: str) -> bytes:
    return subprocess.run(["git", *args], cwd=repo, capture_output=True, check=True).stdout


def generate(repo: Path) -> dict[str, set[str]]:
    """Every version of every profile file in the history of HEAD (renamed/deleted paths included),
    plus the working-tree files, so a profile edit and its regenerated allowlist land in one commit."""
    blobs: dict[str, set[str]] = {}
    for commit in _git(repo, "rev-list", "HEAD", "--", "profiles").split():
        for entry in _git(repo, "ls-tree", "-r", "-z", commit.decode(), "--", "profiles").split(b"\0"):
            if not entry:
                continue
            meta, path = entry.split(b"\t", 1)
            rel = path.decode("utf-8")
            if meta.split()[1] == b"blob" and is_profile_file(rel):
                blobs.setdefault(rel, set()).add(meta.split()[2].decode())
    found: dict[str, set[str]] = {}
    for rel, shas in blobs.items():
        for sha in shas:
            found.setdefault(rel, set()).add(digest(_git(repo, "cat-file", "blob", sha)))
    for path in (repo / "profiles").rglob("*"):
        rel = path.relative_to(repo).as_posix()
        if path.is_file() and is_profile_file(rel) and "__pycache__" not in path.parts:
            found.setdefault(rel, set()).add(digest(path.read_bytes()))
    return found


def main(argv: list[str] | None = None) -> int:
    repo = Path(argv[0] if argv else ".").resolve()
    try:
        text = render(generate(repo))
    except (OSError, subprocess.CalledProcessError) as exc:
        print(f"error: needs a full genOS git checkout at {repo}: {exc}", file=sys.stderr)
        return 1
    ALLOWLIST.write_bytes(text.encode("utf-8"))
    print(f"wrote {ALLOWLIST} ({sum(len(v) for v in json.loads(text).values())} hashes)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
