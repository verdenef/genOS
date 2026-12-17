"""`genos init`: scaffold a fresh genOS install from the bundled kernel."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

from .kernel import (
    DISCOVERY_PATHS,
    KERNEL,
    KERNEL_PATHS,
    SIDECAR_DIR,
    TMP_SUFFIX,
    FileTransaction,
    GenosError,
    find_install,
    framework_version,
    install_version,
    kernel_files,
    load_script,
)

SIDECAR_POINTER = (
    "# genOS\n\n"
    "Read and follow `genOS/AGENTS.md`. It is this repository's genOS kernel: commands "
    "(`kickoff`, `shutdown`, `doctor`, `status`, `batch`, `update`), BOOT/SHUTDOWN, and project memory rules.\n"
)


def _link(txn: FileTransaction, path: Path, text: str, target: str) -> str:
    """Create path with text, or append text when the existing file never mentions target."""
    if not path.exists():
        txn.write_bytes(path, text.encode("utf-8"))
        return f"created {path.name}"
    raw = path.read_bytes()
    try:
        existing = raw.decode("utf-8")
    except UnicodeDecodeError:
        return f"left {path.name} unchanged (not UTF-8); add this line yourself: Read and follow `{target}`."
    if target in existing:
        return f"kept {path.name} (it already points to {target})"
    nl = "\r\n" if b"\r\n" in raw else "\n"
    addition = ((nl if existing.endswith("\n") else nl * 2) + text.replace("\n", nl)).encode("utf-8")
    txn.write_bytes(path, raw + addition)
    return f"appended a {target} pointer to {path.name}"


def init(root: Path, sidecar: bool) -> list[str]:
    """Scaffold genOS into root (or root/genOS). Writes nothing if a genOS-owned path holds other content.

    Files identical to the bundled ones are not conflicts, and AGENTS.md (what marks an install) is
    written last, so running init again finishes one that was killed partway.
    """
    existing = find_install(root)
    if existing is not None:
        raise GenosError(f"genOS {install_version(existing / 'AGENTS.md')} already exists in {existing}, so nothing was written. Upgrade it with `genos update`.")
    genos = root / SIDECAR_DIR if sidecar else root
    brain = genos / "brain"
    template_brain = KERNEL / "templates" / "brain"
    owned = [(KERNEL / rel, genos / rel) for rel in kernel_files(KERNEL_PATHS)]
    owned += [(src, brain / src.relative_to(template_brain)) for src in sorted(template_brain.rglob("*")) if src.is_file()]
    if sidecar:
        owned.append((KERNEL / "templates" / "sidecar.gitignore", genos / ".gitignore"))
    ours = {dst for _, dst in owned}
    conflicts = {dst for src, dst in owned if dst.exists() and not (dst.is_file() and src.is_file() and dst.read_bytes() == src.read_bytes())}
    if brain.exists() and not any(path in ours for path in brain.rglob("*")):
        conflicts.add(brain)
    conflicts |= {p for p in brain.rglob("*") if p.is_file() and p not in ours and not p.name.endswith(TMP_SUFFIX)}
    if conflicts:
        listing = "\n".join(f"  {path}" for path in sorted(conflicts))
        hint = "Upgrade an existing install with `genos update`."
        if not sidecar:
            hint += " To keep genOS out of your project root, use `genos init --sidecar`."
        raise GenosError(f"these paths already exist, so nothing was written:\n{listing}\n{hint}")
    missing = [src for src, _ in owned if not src.is_file()]
    if missing:
        raise GenosError("the bundled kernel is incomplete, so nothing was written:\n" + "\n".join(f"  {src}" for src in missing))
    # All-or-nothing: any failure below (including post-init validation) undoes every write.
    with FileTransaction(root) as txn:
        for src, dst in owned:
            if dst != genos / "AGENTS.md":
                txn.copy(src, dst)
        report = [f"installed genOS {framework_version(KERNEL / 'AGENTS.md')} into {genos}"]
        for rel in kernel_files(DISCOVERY_PATHS):
            src, dst = KERNEL / rel, root / rel
            if not dst.exists():
                txn.copy(src, dst)
            elif dst.read_bytes() != src.read_bytes():
                report.append(f"kept your {rel} (it differs from the genOS copy)")
        report.append(_link(txn, root / "CLAUDE.md", (KERNEL / "CLAUDE.md").read_text(encoding="utf-8"), "AGENTS.md"))
        if sidecar:
            report.append(_link(txn, root / "AGENTS.md", SIDECAR_POINTER, "genOS/AGENTS.md"))
        issues = load_script("doctor").run(brain, template=True)
        if issues:
            raise GenosError(f"post-init validation failed: {'; '.join(issues)}")
        txn.copy(KERNEL / "AGENTS.md", genos / "AGENTS.md")
    return report


def system_python() -> str | None:
    """A Python on PATH outside this process's environment.

    uvx runs genos from a disposable cached environment, and the hook shim records the
    interpreter path, so the hook must not be installed with this process's Python.
    The environment's own bin directory is usually first on PATH and holds python3 and
    python, so every PATH entry is searched, not just the first match for each name.
    """
    own = Path(sys.prefix).resolve()
    seen = set()
    for name in ("python3", "python", "py"):
        for directory in os.environ.get("PATH", "").split(os.pathsep):
            if not directory:
                continue
            exe = shutil.which(name, path=directory)
            if not exe or exe in seen:
                continue
            seen.add(exe)
            try:
                probe = subprocess.run([exe, "-c", "import sys; print(sys.executable); print(sys.prefix)"], capture_output=True, text=True, timeout=30)
            except (OSError, subprocess.TimeoutExpired):
                continue
            lines = probe.stdout.splitlines()
            if probe.returncode == 0 and len(lines) == 2 and Path(lines[1]).resolve() != own:
                return lines[0]
    return None


def _hook_failure(detail: object, manual: str) -> str:
    return f"hook installation failed: {detail}\ngenOS was installed; fix the problem above, then run: {manual}"


def install_hook(root: Path, genos: Path, python: str | None) -> str:
    """Run the installed copy of hook.py so the shim points into this repository."""
    script = genos / "guides" / "scripts" / "hook.py"
    manual = f"python {script.relative_to(root).as_posix()} install"
    if not (root / ".git").exists():
        return f"hook skipped: {root} is not a git repository root. After `git init`, run: {manual}"
    if python is None:
        return f"hook skipped: no Python found outside the uvx environment. Run: {manual}"
    try:
        result = subprocess.run([python, str(script), "install"], cwd=root, capture_output=True, text=True)
    except OSError as exc:
        raise GenosError(_hook_failure(exc, manual)) from exc
    detail = (result.stdout + result.stderr).strip() or f"hook install exited {result.returncode}"
    if result.returncode != 0:
        raise GenosError(_hook_failure(detail, manual))
    return detail
