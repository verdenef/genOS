"""Build a scratch repository for the M4.4 agent smoke test.

Usage: python tests/agent_smoke/setup_repo.py DIR --layout root|sidecar|legacy-3.2 [--codebase PATH]
root and sidecar run `genos init` from this checkout and apply the 4.x Day 0 (genos_fixtures.day0).
legacy-3.2 rebuilds what genOS 3.2 setup left in a sidecar, from git history: the kernel of commit
b11122f (Framework Version 3.2) in genOS/, its brain started from b11122f:templates/brain (schema_version 2,
3.2 roadmap fields), the 3.2 sidecar .gitignore (dae46a9, pre-DEC-014), and the root discovery files 3.2
setup asked for (README "Quickstart", setup-init.md "Subdirectory Discovery Check"): .agents/, .cursor/,
and a root CLAUDE.md pointing to genOS/AGENTS.md. 3.2 created no root AGENTS.md pointer. The .agents/ and
.cursor/ files are 3.2's verbatim, so some still say "AGENTS.md in the project root"; that is how 3.2 shipped.
--codebase PATH (root and sidecar) copies the files `git -C PATH ls-files` lists (never its .git or untracked
files) into the repository root before the Day 0 commit, for the brownfield digest scenario (check.py --stage digest).
DIR must be empty and outside this genOS checkout.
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

LEGACY_COMMIT = "b11122f"
LEGACY_GITIGNORE = "dae46a9:templates/sidecar.gitignore"
IDENTITY = ["-c", "user.name=genOS Smoke", "-c", "user.email=smoke@example.invalid", "-c", "commit.gpgsign=false"]


def git(cwd: Path, *args: str) -> bytes:
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True).stdout


def legacy_available() -> bool:
    return subprocess.run(["git", "cat-file", "-e", f"{LEGACY_COMMIT}^{{commit}}"], cwd=REPO, capture_output=True).returncode == 0


LEGACY_M1_TEMPLATE = (
    "## M1 \u2014 _TBD_\n\n- **Status:** planned\n- **Objective:** _TBD_\n- **Success criteria:**\n  - _TBD_\n"
    "- **Children:** _TBD_\n- **Done when:** _TBD_"
)
# fx.M1_SECTION in the 3.2 roadmap fields (no Deliverables / Completion criteria / Dependencies / Systems in 3.2).
LEGACY_M1_SECTION = (
    "## M1 \u2014 Greeter\n\n- **Status:** active\n- **Objective:** Print a greeting from the command line.\n"
    "- **Success criteria:**\n  - `python hello.py` prints `Hello, genOS`.\n"
    "- **Children:** none\n- **Done when:** `hello.py` exists and `python hello.py` prints `Hello, genOS`."
)
LEGACY_INDEX_ROW = ("| M1 | \u2014 | planned | _TBD_ \u2014 First major program milestone |", "| M1 | \u2014 | active | Greeter |")


def day0_3_2(brain: Path) -> None:
    """fx.day0 for a 3.2 brain: same Vision and M1 Greeter, written in the 3.2 template's own fields."""
    fx.edit(brain / "00_PROJECT.md", "## Vision\n\n_TBD_", f"## Vision\n\n{fx.VISION}")
    roadmap = brain / "50_ROADMAP.md"
    fx.edit(roadmap, *LEGACY_INDEX_ROW)
    fx.edit(roadmap, LEGACY_M1_TEMPLATE, LEGACY_M1_SECTION)
    progress = brain / "20_PROGRESS.yaml"
    fx.set_key(progress, "current_milestone", "M1")
    fx.set_key(progress, "last_updated", '"2026-12-13"')
    fx.set_key(progress, "last_agent", "day0-fixture")
    fx.set_key(progress, "last_ide", "test")
    fx.set_key(progress, "session_summary", '"Day 0 setup done: Vision set, M1 Greeter active, no code yet."')


def _legacy(dest: Path) -> Path:
    genos = dest / "genOS"
    with tarfile.open(fileobj=io.BytesIO(git(REPO, "archive", "--format=tar", LEGACY_COMMIT))) as archive:
        if sys.version_info >= (3, 12):
            archive.extractall(genos, filter="data")
        else:
            archive.extractall(genos)
    for rel in ("brain", "docs", ".github"):  # genOS's own self-hosted brain and design docs, not shipped to projects
        shutil.rmtree(genos / rel, ignore_errors=True)
    for rel in (".agents", ".cursor", "CLAUDE.md"):  # 3.2 sidecars kept discovery files at the repository root
        if (genos / rel).exists():
            shutil.move(str(genos / rel), str(dest / rel))
    fx.edit(dest / "CLAUDE.md", "Read and follow `AGENTS.md`.", "Read and follow `genOS/AGENTS.md`.")
    (genos / ".gitignore").write_bytes(git(REPO, "show", LEGACY_GITIGNORE))
    shutil.copytree(genos / "templates" / "brain", genos / "brain")  # b11122f:templates/brain, as 3.2 setup-init did
    day0_3_2(genos / "brain")
    return genos


def tracked_files(codebase: Path) -> list[str]:
    """The files `git ls-files` lists in codebase; exits with a clear error when it is not a git repository."""
    try:
        top = git(codebase, "rev-parse", "--show-toplevel").decode("utf-8", "replace").strip()
        listing = git(codebase, "ls-files", "-z")
    except (OSError, subprocess.CalledProcessError) as exc:
        raise SystemExit(f"--codebase {codebase} is not a git repository (git failed)") from exc
    if Path(top).resolve() != codebase.resolve():
        raise SystemExit(f"--codebase {codebase} is not the top level of a git repository (that is {top})")
    return [name for name in listing.decode("utf-8", "replace").split("\0") if name]


def copy_codebase(codebase: Path, names: list[str], dest: Path) -> None:
    """Copy the git-tracked files into dest (never the codebase's .git or untracked files)."""
    clashes = [name for name in names if (dest / name).exists()]
    if clashes:
        raise SystemExit(f"--codebase would overwrite files genOS already wrote: {', '.join(clashes)}")
    for name in names:
        source = codebase / name
        if source.is_file():  # skips submodule gitlinks and files deleted from the working tree
            (dest / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, dest / name)


def build(dest: Path, layout: str, codebase: Path | None = None) -> Path:
    dest = dest.resolve()
    if dest == REPO or REPO in dest.parents:
        raise SystemExit(f"{dest} is inside the genOS checkout {REPO}; use a directory outside it")
    if dest.exists() and any(dest.iterdir()):
        raise SystemExit(f"{dest} is not empty")
    if codebase is not None and layout == "legacy-3.2":
        raise SystemExit("--codebase applies to the root and sidecar layouts only")
    names = tracked_files(codebase.resolve()) if codebase is not None else []  # fail before creating anything
    dest.mkdir(parents=True, exist_ok=True)
    git(dest, "init", "-q")
    if layout == "legacy-3.2":
        genos = _legacy(dest)
    else:
        scaffold.init(dest, sidecar=layout == "sidecar")
        genos = dest / "genOS" if layout == "sidecar" else dest
        fx.day0(genos / "brain")
        if codebase is not None:
            copy_codebase(codebase.resolve(), names, dest)
    git(dest, "add", "-A")
    git(dest, *IDENTITY, "commit", "-q", "-m", f"Day 0 ({layout})")
    return genos


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("dest", type=Path)
    parser.add_argument("--layout", choices=("root", "sidecar", "legacy-3.2"), required=True)
    parser.add_argument("--codebase", type=Path, default=None, help="git repository whose tracked files are copied into the scratch repository")
    args = parser.parse_args(argv)
    print(f"genOS directory: {build(args.dest.resolve(), args.layout, args.codebase)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
