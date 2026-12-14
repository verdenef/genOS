"""Allowlist of every profile file genOS ever shipped, so `genos update` can tell pristine from edited.

An installed profiles/<dir>/... file whose content matches ANY shipped version of that path is pristine
(an untouched copy from an older release) and is updated silently; only content matching no shipped
version is a user edit (a profile conflict). Hashes are sha256 of LF-normalised bytes (CRLF -> LF), so
Windows autocrlf checkouts still match.

The data lives in shipped_profiles.json beside this module: inside the genos_cli package (bundled in the
wheel), outside the kernel (never synced into projects).

Regenerate after changing anything under profiles/ (a test fails until you do), from a full git checkout:
    python src/genos_cli/profile_hashes.py   (optionally pass the repo root; default: this checkout)
"""

from __future__ import annotations

import hashlib
import json
import os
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
    """{profiles/<path>: shipped digests}. A missing, unreadable, or malformed file means nothing is known
    pristine (every differing file conflicts: the safe direction), with one stderr NOTICE."""
    try:
        data = json.loads(ALLOWLIST.read_text(encoding="utf-8"))
        if not isinstance(data, dict) or not all(
            isinstance(hashes, list) and all(isinstance(h, str) for h in hashes) for hashes in data.values()
        ):
            raise ValueError("expected an object of {path: [sha256, ...]}")
    except (OSError, ValueError) as exc:
        print(
            f"NOTICE: shipped-profile allowlist unavailable ({ALLOWLIST.name}: {exc}); "
            "treating every locally differing profile file as a conflict.",
            file=sys.stderr,
        )
        return {}
    return {rel: frozenset(hashes) for rel, hashes in data.items()}


def is_shipped(rel: str, data: bytes) -> bool:
    return digest(data) in load().get(rel, ())


def render(mapping: dict[str, set[str]]) -> str:
    return json.dumps({rel: sorted(mapping[rel]) for rel in sorted(mapping)}, indent=2) + "\n"


def _git(repo: Path, *args: str) -> bytes:
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, check=True).stdout


def generate(repo: Path) -> dict[str, set[str]]:
    """Every version of every profile file in the full history of HEAD (renamed/deleted paths included),
    plus the tracked working-tree files, so a profile edit and its regenerated allowlist land in one commit."""
    top = _git(repo, "rev-parse", "--show-toplevel").decode("utf-8").strip()
    if not os.path.samefile(top, repo):
        raise ValueError(f"{repo} is not the top level of its git repository ({top})")
    if not (repo / "profiles").is_dir():
        raise ValueError(f"{repo / 'profiles'} is not a directory")
    blobs: dict[str, set[str]] = {}
    for commit in _git(repo, "rev-list", "--full-history", "HEAD", "--", "profiles").split():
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
    for raw in _git(repo, "ls-files", "-z", "--cached", "--", "profiles").split(b"\0"):
        rel = raw.decode("utf-8")
        if rel and is_profile_file(rel) and (repo / rel).is_file():
            found.setdefault(rel, set()).add(digest((repo / rel).read_bytes()))
    return found


def main(argv: list[str] | None = None) -> int:
    repo = Path(argv[0] if argv else Path(__file__).resolve().parents[2]).resolve()
    out = repo / "src" / "genos_cli" / ALLOWLIST.name
    try:
        mapping = generate(repo)
        if not mapping:
            raise ValueError("no shipped profile files found (refusing to write an empty allowlist)")
        text = render(mapping)
        out.write_bytes(text.encode("utf-8"))
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        print(f"error: needs a full genOS git checkout at {repo}: {exc}", file=sys.stderr)
        return 1
    print(f"wrote {out} ({sum(len(v) for v in mapping.values())} hashes)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
