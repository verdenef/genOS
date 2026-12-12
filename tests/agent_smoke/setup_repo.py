"""Build a scratch repository for the M4.4 agent smoke test.

Usage: python tests/agent_smoke/setup_repo.py DIR --layout root|sidecar|legacy-3.2
legacy-3.2 rebuilds a genOS 3.2 sidecar from git history (commit b11122f) with the pre-DEC-014
.gitignore (dae46a9) and a 3.2-schema brain (no schema_version or active_plan keys).
"""

from __future__ import annotations

import argparse
import io
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(REPO / "src"), str(REPO / "tests")]

import genos_fixtures as fx  # noqa: E402
from genos_cli import scaffold  # noqa: E402
from genos_cli.kernel import KERNEL  # noqa: E402

LEGACY_COMMIT = "b11122f"
LEGACY_GITIGNORE = "dae46a9:templates/sidecar.gitignore"
IDENTITY = ["-c", "user.name=genOS Smoke", "-c", "user.email=smoke@example.invalid"]


def git(cwd: Path, *args: str) -> bytes:
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True).stdout


def legacy_available() -> bool:
    return subprocess.run(["git", "cat-file", "-e", f"{LEGACY_COMMIT}^{{commit}}"], cwd=REPO, capture_output=True).returncode == 0


def _legacy(dest: Path) -> Path:
    genos = dest / "genOS"
    with tarfile.open(fileobj=io.BytesIO(git(REPO, "archive", "--format=tar", LEGACY_COMMIT))) as archive:
        if sys.version_info >= (3, 12):
            archive.extractall(genos, filter="data")
        else:
            archive.extractall(genos)
    for rel in ("brain", "docs", ".github"):
        shutil.rmtree(genos / rel, ignore_errors=True)
    for rel in (".agents", ".cursor", "CLAUDE.md"):  # 3.2 sidecars kept discovery files at the repository root
        if (genos / rel).exists():
            shutil.move(str(genos / rel), str(dest / rel))
    (genos / ".gitignore").write_bytes(git(REPO, "show", LEGACY_GITIGNORE))
    shutil.copytree(KERNEL / "templates" / "brain", genos / "brain")
    fx.day0(genos / "brain")
    progress = genos / "brain" / "20_PROGRESS.yaml"
    text = progress.read_bytes().decode("utf-8").replace("\r\n", "\n")
    text = "".join(line for line in text.splitlines(keepends=True) if not line.startswith(("schema_version:", "active_plan:")))
    progress.write_bytes(text.encode("utf-8"))
    return genos


def build(dest: Path, layout: str) -> Path:
    if dest.exists() and any(dest.iterdir()):
        raise SystemExit(f"{dest} is not empty")
    dest.mkdir(parents=True, exist_ok=True)
    git(dest, "init", "-q")
    if layout == "legacy-3.2":
        genos = _legacy(dest)
    else:
        scaffold.init(dest, sidecar=layout == "sidecar")
        genos = dest / "genOS" if layout == "sidecar" else dest
        fx.day0(genos / "brain")
    git(dest, "add", "-A")
    git(dest, *IDENTITY, "commit", "-q", "-m", f"Day 0 ({layout})")
    return genos


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("dest", type=Path)
    parser.add_argument("--layout", choices=("root", "sidecar", "legacy-3.2"), required=True)
    args = parser.parse_args(argv)
    print(f"genOS directory: {build(args.dest.resolve(), args.layout)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
