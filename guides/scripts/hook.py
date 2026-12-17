"""genOS pre-commit hook (Python 3 stdlib only).

Usage (from the repository root):
    python <genos>/guides/scripts/hook.py install   # install, chaining any existing pre-commit hook
    python <genos>/guides/scripts/hook.py run       # called by the installed hook

The hook validates <genos>/brain with doctor.py only when brain files are staged,
so code-only commits are never blocked. Bypass once with `git commit --no-verify`.
"""

from __future__ import annotations

import contextlib
import io
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
BRAIN = SCRIPTS_DIR.parents[1] / "brain"
MARKER = "# genos-pre-commit"
CHAINED = "pre-commit.genos-chained"
SHIM = """#!/bin/sh
{marker}
# Installed by genOS hook.py. Runs the chained original hook first, then validates staged brain files.
hook_dir=$(dirname "$0")
if [ -x "$hook_dir/{chained}" ]; then
  "$hook_dir/{chained}" "$@" || exit $?
fi
exec "{python}" "{script}" run
"""


def _git(repo: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True, encoding="utf-8", errors="replace").stdout


def repo_root(start: Path) -> Path:
    return Path(_git(start, "rev-parse", "--show-toplevel").strip())


def staged_brain_files(repo: Path, brain: Path) -> list[str]:
    prefix = brain.resolve().relative_to(repo.resolve()).as_posix() + "/"
    names = _git(repo, "diff", "--cached", "--name-only", "-z").split("\0")
    return [name for name in names if name.startswith(prefix)]


def materialize_staged_brain(repo: Path, brain: Path, dest_root: Path) -> Path:
    """Reconstruct the exact staged Git index snapshot of brain/ under dest_root."""
    rel_brain = brain.resolve().relative_to(repo.resolve()).as_posix()
    prefix = rel_brain + "/"
    raw = subprocess.run(
        ["git", "ls-files", "--cached", "-s", "-z", "--", prefix],
        cwd=repo,
        check=True,
        capture_output=True,
    ).stdout.decode("utf-8", errors="replace")
    snap_brain = dest_root / rel_brain
    snap_brain.mkdir(parents=True, exist_ok=True)
    for entry in raw.split("\0"):
        if not entry:
            continue
        meta, rel_path = entry.split("\t", 1)
        mode, sha, stage = meta.split()
        if stage != "0" or not mode.startswith("100"):
            continue
        blob = subprocess.run(
            ["git", "cat-file", "blob", sha],
            cwd=repo,
            check=True,
            capture_output=True,
        ).stdout
        target = dest_root / rel_path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(blob)
    return snap_brain


def run_hook(repo: Path, brain: Path = BRAIN) -> int:
    if not staged_brain_files(repo, brain):
        return 0
    sys.path.insert(0, str(SCRIPTS_DIR))
    import doctor

    doctor.tolerate_any_branch_name()
    with tempfile.TemporaryDirectory(prefix="genos-staged-") as tmp:
        snap_brain = materialize_staged_brain(repo, brain, Path(tmp).resolve())
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            code = doctor.main([str(snap_brain), "--repo-root", str(repo.resolve()), f"--branch={doctor.current_branch(repo)}"])  # the snapshot is outside Git
        try:
            real_brain = brain.resolve().relative_to(repo.resolve()).as_posix()
        except ValueError:
            real_brain = str(brain)
        print(buffer.getvalue().replace(str(snap_brain), real_brain), end="")
    if code:
        doctor_path = (SCRIPTS_DIR / "doctor.py").relative_to(repo.resolve()).as_posix()
        print("genOS: commit blocked because the staged Project Brain is invalid.")
        print(f"Fix it (try: python {doctor_path} --fix), or bypass once with --no-verify.")
    return code


def _install_shim(hook: Path, shim: str, chained: Path | None) -> None:
    """Swap the shim in as the last step; on any failure the previous hook is still the active one."""
    tmp = hook.with_name("pre-commit.genos-tmp")
    tmp.unlink(missing_ok=True)
    try:
        tmp.write_bytes(shim.encode("utf-8"))
        tmp.chmod(0o755)
        if chained:
            shutil.copy2(hook, chained, follow_symlinks=False)
        os.replace(tmp, hook)
    except BaseException:
        if tmp.exists():  # not swapped yet; after the swap, chained is the only copy of the original
            for leftover in (chained, tmp):
                if leftover:
                    with contextlib.suppress(OSError):
                        leftover.unlink()
        raise


def install(repo: Path) -> str:
    # Validate everything before touching any hook file.
    try:
        script = Path(__file__).resolve().relative_to(repo.resolve()).as_posix()
    except ValueError:
        raise SystemExit(f"FAIL: genOS ({SCRIPTS_DIR.parents[1]}) must live inside this repository ({repo}).")
    hooks_path = subprocess.run(["git", "config", "--get", "core.hooksPath"], cwd=repo, capture_output=True, text=True).stdout.strip()
    if hooks_path:
        raise SystemExit(
            f"FAIL: core.hooksPath is set ({hooks_path}); another tool or a shared directory owns the hooks. "
            f"Add `python {script} run` to that hook manager's pre-commit step instead."
        )
    hooks = (repo / _git(repo, "rev-parse", "--git-path", "hooks").strip()).resolve()
    git_dir = (repo / _git(repo, "rev-parse", "--git-common-dir").strip()).resolve()
    allowed = [repo.resolve(), git_dir, *([git_dir.parent] if git_dir.name == ".git" else [])]  # the last is a worktree's main checkout
    if not any(folder in hooks.parents for folder in allowed):
        raise SystemExit(f"FAIL: the hooks folder is a link to {hooks}, outside this repository; other projects may share it. Replace the link with a real folder, then re-run install.")
    hooks.mkdir(parents=True, exist_ok=True)
    hook = hooks / "pre-commit"
    shim = SHIM.format(marker=MARKER, chained=CHAINED, python=Path(sys.executable).as_posix(), script=script)
    if hook.exists():
        if MARKER in hook.read_text(encoding="utf-8", errors="replace"):
            _install_shim(hook, shim, None)  # refresh the recorded Python path
            return f"already installed (shim refreshed): {hook}"
        chained = hooks / CHAINED
        if chained.exists() and chained.read_bytes() != hook.read_bytes():  # identical: an install killed before the swap
            raise SystemExit(f"FAIL: {chained} already exists; merge it by hand, then re-run install.")
        _install_shim(hook, shim, chained)
        message = f"installed {hook} (existing hook chained as {CHAINED})"
    else:
        _install_shim(hook, shim, None)
        message = f"installed {hook}"
    return message


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if args not in (["install"], ["run"]):
        print(__doc__)
        return 2
    repo = repo_root(Path.cwd())
    if args == ["run"]:
        return run_hook(repo)
    print(install(repo))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
