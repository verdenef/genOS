"""`genos update`: refresh an install from the kernel bundled in this package."""

from __future__ import annotations

import re
import shutil
from dataclasses import dataclass
from pathlib import Path
from typing import NamedTuple

from .kernel import DISCOVERY_PATHS, KERNEL, KERNEL_PATHS, GenosError, find_install, framework_version, kernel_files, version_key

AGENCY_MARKER = "<!-- genos:agency-agent"
# In a root install the project owns its LICENSE (a sidecar's genOS/LICENSE is genOS's own).
ROOT_OWNED = frozenset({"LICENSE"})
CHANGELOG_HEADING_RE = re.compile(r"^## ([0-9]+(?:\.[0-9]+)*)\b", re.MULTILINE)


class Change(NamedTuple):
    kind: str  # "new" or "changed"
    src: Path
    dst: Path


@dataclass
class UpdatePlan:
    genos: Path
    installed: str
    bundled: str
    changes: list[Change]
    shielded: list[Path]


def _pruned_profile(genos: Path, rel: str) -> bool:
    """profiles/<name>/... whose folder the project deleted (Day 0 prunes unused profiles)."""
    parts = rel.split("/")
    return parts[0] == "profiles" and len(parts) > 2 and not (genos / "profiles" / parts[1]).is_dir()


def _same(a: bytes, b: bytes) -> bool:
    return a == b or a.replace(b"\r\n", b"\n") == b.replace(b"\r\n", b"\n")


def plan_update(root: Path) -> UpdatePlan:
    """Compare the install under root with the bundled kernel. Shipped files only; brain/ is never shipped."""
    genos = find_install(root)
    if genos is None:
        raise GenosError(
            f"no genOS install in {root} (looked for a Framework Version line in AGENTS.md and genOS/AGENTS.md). "
            "Run this from the repository root. New repository: `genos init`. "
            "genOS 3.1 or older has no Framework Version line: type `update` in your AI chat (guides/prompts/update.md) to migrate first."
        )
    installed = framework_version(genos / "AGENTS.md")
    bundled = framework_version(KERNEL / "AGENTS.md")
    if version_key(installed) > version_key(bundled):
        raise GenosError(f"installed genOS {installed} is newer than this package ({bundled}). Run `uvx genos-cli@latest update`.")
    pairs = [(rel, genos / rel) for rel in kernel_files(KERNEL_PATHS) if not _pruned_profile(genos, rel)]
    pairs += [(rel, root / rel) for rel in kernel_files(DISCOVERY_PATHS)]
    changes, shielded = [], []
    for rel, dst in pairs:
        src = KERNEL / rel
        if rel in ROOT_OWNED and genos == root and dst.exists():
            continue
        if not dst.exists():
            changes.append(Change("new", src, dst))
        elif _same(dst.read_bytes(), src.read_bytes()):
            continue
        elif AGENCY_MARKER in dst.read_text(encoding="utf-8", errors="replace"):
            shielded.append(dst)
        else:
            changes.append(Change("changed", src, dst))
    return UpdatePlan(genos, installed, bundled, changes, shielded)


def apply_update(plan: UpdatePlan) -> None:
    for change in sorted(plan.changes, key=lambda c: c.dst == plan.genos / "AGENTS.md"):
        change.dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(change.src, change.dst)


def changelog_since(text: str, installed: str) -> str:
    """CHANGELOG.md sections for versions newer than installed, in file order."""
    heads = list(CHANGELOG_HEADING_RE.finditer(text))
    sections = []
    for i, head in enumerate(heads):
        if version_key(head.group(1)) > version_key(installed):
            end = heads[i + 1].start() if i + 1 < len(heads) else len(text)
            sections.append(text[head.start():end].rstrip())
    return "\n\n".join(sections)
