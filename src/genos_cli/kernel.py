"""Locate the genOS kernel bundled with this package and the install it manages."""

from __future__ import annotations

import contextlib
import errno
import importlib.util
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path
from types import ModuleType

_HERE = Path(__file__).resolve().parent
# Wheels carry the kernel under genos_cli/kernel/ (pyproject force-include);
# a source checkout uses the repository root (src/genos_cli/ -> ../..).
KERNEL = _HERE / "kernel" if (_HERE / "kernel").is_dir() else _HERE.parents[1]
SIDECAR_DIR = "genOS"
# Runtime kernel, copied into <genos>/ (the repository root for root installs).
KERNEL_PATHS = ("AGENTS.md", "CHANGELOG.md", "LICENSE", "THIRD_PARTY_NOTICES.md", "guides", "integrations", "profiles", "templates")
# IDE discovery files, always copied to the repository root.
DISCOVERY_PATHS = (".agents", ".cursor/rules")
VERSION_RE = re.compile(r"^> \*\*Framework Version:\*\*\s*([0-9]+(?:\.[0-9]+)*)", re.MULTILINE)
LEGACY = "3.1 or older"  # genOS 3.0/3.1 kernels predate the Framework Version line (added in 3.2)
KERNEL_HEADING = "# genOS Kernel"
TMP_SUFFIX = ".genos-tmp"


class GenosError(Exception):
    """A user-facing failure. Install/update operations raise it before writing, or from inside a FileTransaction (which then rolls back)."""


class RollbackError(GenosError):
    """Raised when an operation fails and rollback also encounters filesystem errors."""

    def __init__(self, message: str, backup_dir: Path | None = None) -> None:
        super().__init__(message)
        self.backup_dir = backup_dir


def _write_atomic(dst: Path, data: bytes) -> None:
    """Write beside dst, then swap it in, so a killed process never leaves dst half-written.

    The temp name is fixed, so re-running after a kill replaces a leftover instead of adding another.
    """
    if dst.exists() and not os.access(dst, os.W_OK):  # POSIX would swap a read-only file without complaint
        raise PermissionError(errno.EACCES, "file is read-only", str(dst))
    tmp = dst.with_name(f".{dst.name}{TMP_SUFFIX}")
    tmp.unlink(missing_ok=True)
    try:
        with open(tmp, "xb") as handle:  # exclusive create never follows a link planted at tmp
            handle.write(data)
        if dst.exists() and os.name != "nt":  # Windows has only a read-only bit, which would make tmp undeletable
            shutil.copymode(dst, tmp)
        os.replace(tmp, dst)
    except BaseException:
        with contextlib.suppress(OSError):
            tmp.unlink()
        raise


class FileTransaction:
    """File writes and deletes that are undone together if the with-block raises.

    Before a file is first overwritten or deleted, its bytes are copied to a private backup
    directory. On failure, files the transaction created are removed, overwritten or deleted
    files are restored byte-for-byte, and directories it created are removed again; the
    triggering exception then propagates unchanged. If rollback itself hits an OSError, a
    RollbackError (chained to the trigger) names what failed and keeps the backups.

    Every path is resolved and must stay under root: a symlink, junction, or '..' that leaves root
    raises GenosError. A link that stays under root is followed, so its target is what changes.
    Limits: rollback runs on exceptions, not after a killed process (re-run the command instead),
    and paths are checked just before use, which does not stop another process racing this one.
    """

    def __init__(self, root: Path) -> None:
        self.root = root.resolve()
        self.backup_dir = Path(tempfile.mkdtemp(prefix="genos-txn-")).resolve()
        self._backups: dict[Path, Path] = {}
        self._links: dict[Path, str] = {}  # unlinked symlinks -> their targets, recreated on rollback
        self._created_files: list[Path] = []
        self._created_dirs: list[Path] = []
        self._removed_dirs: list[Path] = []

    def __enter__(self) -> FileTransaction:
        return self

    def _record_missing_parents(self, dst: Path) -> None:
        missing = []
        cur = dst.parent
        while cur != self.root and self.root in cur.parents and not cur.exists():
            missing.append(cur)
            cur = cur.parent
        for directory in reversed(missing):
            if directory not in self._created_dirs:
                self._created_dirs.append(directory)

    def _backup_existing(self, dst: Path) -> None:
        if dst in self._backups or dst in self._created_files:
            return
        if dst.is_file():
            backup = self.backup_dir / f"{len(self._backups) + 1}.bak"
            shutil.copyfile(dst, backup)
            self._backups[dst] = backup
        else:
            self._record_missing_parents(dst)
            self._created_files.append(dst)

    def _contained(self, requested: Path, resolved: Path) -> Path:
        if self.root not in resolved.parents:
            raise GenosError(
                f"refusing to change {requested}: it resolves to {resolved}, outside {self.root} "
                "(a symlink, junction, or '..'). Replace the link with a real directory or file, then re-run."
            )
        return resolved

    def write_bytes(self, dst: Path, data: bytes) -> None:
        dst = self._contained(dst, dst.resolve())
        self._backup_existing(dst)
        dst.parent.mkdir(parents=True, exist_ok=True)
        _write_atomic(dst, data)

    def copy(self, src: Path, dst: Path) -> None:
        self.write_bytes(dst, src.read_bytes())

    def unlink(self, dst: Path) -> None:
        # Resolve only the parent: a symlink is removed as itself, never its target.
        dst = self._contained(dst, dst.parent.resolve() / dst.name)
        if dst.is_symlink():
            if dst not in self._links:
                self._links[dst] = os.readlink(dst)
            dst.unlink()
        elif dst.is_file():
            self._backup_existing(dst)
            dst.unlink()

    def rmdir_if_empty(self, directory: Path) -> None:
        directory = self._contained(directory, directory.resolve())
        if directory.is_dir() and not any(directory.iterdir()):
            directory.rmdir()
            self._removed_dirs.append(directory)

    def _restore_file(self, dst: Path, backup: Path) -> None:
        original = backup.read_bytes()
        if dst.is_file() and dst.read_bytes() == original:
            return  # never modified (e.g. the write that failed was this file); also spares read-only files
        dst.parent.mkdir(parents=True, exist_ok=True)
        _write_atomic(dst, original)

    def rollback(self, cause: BaseException) -> None:
        failures: list[str] = []
        for dst in reversed(self._created_files):
            try:
                if dst.is_file() or dst.is_symlink():
                    dst.unlink()
            except OSError as exc:
                failures.append(f"{dst}: {exc}")
        for directory in self._removed_dirs:
            try:
                directory.mkdir(parents=True, exist_ok=True)
            except OSError as exc:
                failures.append(f"{directory}: {exc}")
        for dst, target in self._links.items():
            try:
                if not dst.is_symlink() and not dst.exists():
                    os.symlink(target, dst)
            except OSError as exc:
                failures.append(f"{dst}: {exc}")
        for dst, backup in reversed(list(self._backups.items())):
            try:
                self._restore_file(dst, backup)
            except OSError as exc:
                failures.append(f"{dst}: {exc}")
        for directory in reversed(self._created_dirs):
            try:
                if directory.is_dir() and not any(directory.iterdir()):
                    directory.rmdir()
            except OSError as exc:
                failures.append(f"{directory}: {exc}")
        if failures:
            raise RollbackError(
                f"operation failed ({cause}); rollback failed for {'; '.join(failures)} "
                f"(backups preserved at {self.backup_dir})",
                self.backup_dir,
            ) from cause
        shutil.rmtree(self.backup_dir, ignore_errors=True)

    def __exit__(self, exc_type, exc, _tb) -> bool:
        if exc is None:
            shutil.rmtree(self.backup_dir, ignore_errors=True)
            return False
        self.rollback(exc)
        return False  # re-raise the triggering exception


def framework_version(agents_md: Path) -> str | None:
    """The Framework Version of a kernel AGENTS.md; None for pointer files and missing files."""
    if not agents_md.is_file():
        return None
    match = VERSION_RE.search(agents_md.read_text(encoding="utf-8", errors="replace"))
    return match.group(1) if match else None


def install_version(agents_md: Path) -> str | None:
    """framework_version, else LEGACY for a 3.0/3.1 kernel (no version line), else None (pointer or other file)."""
    version = framework_version(agents_md)
    if version or not agents_md.is_file():
        return version
    text = agents_md.read_text(encoding="utf-8", errors="replace").lstrip("\ufeff")
    return LEGACY if text.startswith(KERNEL_HEADING) else None


def version_key(version: str) -> tuple[int, ...]:
    return (0,) if version == LEGACY else tuple(int(part) for part in version.split("."))


def kernel_files(roots: tuple[str, ...]) -> list[str]:
    """Sorted POSIX paths, relative to KERNEL, of every file under roots (bytecode skipped)."""
    found = []
    for rel in roots:
        top = KERNEL / rel
        paths = [top] if top.is_file() else [p for p in top.rglob("*") if p.is_file()]
        for path in paths:
            rel_path = path.relative_to(KERNEL)
            if "__pycache__" not in rel_path.parts and path.suffix != ".pyc":
                found.append(rel_path.as_posix())
    return sorted(found)


def find_install(root: Path) -> Path | None:
    """The genOS directory managed from root: root itself, else root/genOS, else None."""
    for candidate in (root, root / SIDECAR_DIR):
        if install_version(candidate / "AGENTS.md"):
            return candidate
    return None


def load_script(name: str) -> ModuleType:
    """Import bundled guides/scripts/<name>.py (doctor, install_agent) without touching sys.path."""
    path = KERNEL / "guides" / "scripts" / f"{name}.py"
    spec = importlib.util.spec_from_file_location(f"_genos_{name}", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module
