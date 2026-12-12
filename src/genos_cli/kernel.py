"""Locate the genOS kernel bundled with this package and the install it manages."""

from __future__ import annotations

import importlib.util
import re
import sys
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


class GenosError(Exception):
    """A user-facing failure, raised before anything is written."""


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
