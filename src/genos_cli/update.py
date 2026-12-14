"""`genos update`: refresh an install from the kernel bundled in this package."""

from __future__ import annotations

import os
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import NamedTuple

from . import profile_hashes
from .kernel import (
    DISCOVERY_PATHS,
    KERNEL,
    KERNEL_PATHS,
    FileTransaction,
    GenosError,
    find_install,
    framework_version,
    install_version,
    kernel_files,
    version_key,
)

AGENCY_MARKER = "<!-- genos:agency-agent"
# In a root install the project owns its LICENSE (a sidecar's genOS/LICENSE is genOS's own).
ROOT_OWNED = frozenset({"LICENSE"})
# Files earlier genOS versions shipped and this one does not. update.md lists the same obsolete prompts; for 3.x it offers to delete the whole guides/plans/ folder, while the CLI removes only the genOS plans listed here.
OBSOLETE = (
    *(f"guides/prompts/{name}" for name in (
        "setup-04-framework-upgrade.md", "setup-tooling.md", "setup-workforce.md", "setup-obsidian-migration.md",
        "workflow-01-kickoff.md", "workflow-02-shutdown.md", "workflow-03-resume-session.md",
        "workflow-doctor.md", "workflow-autonomous-batch.md")),
    *(f"guides/plans/{name}" for name in (
        "2026-11-10-agency-agents-auto-installer-plan.md", "2026-11-10-graphify-code-topology-plan.md",
        "2026-11-10-self-hosting-genos-plan.md", "2026-11-10-verify-plan-update-plan.md",
        "2026-11-12-workforce-gap-and-lifecycle-routing-plan.md")),
)
CHANGELOG_HEADING_RE = re.compile(r"^## ([0-9]+(?:\.[0-9]+)*)\b", re.MULTILINE)


class Change(NamedTuple):
    kind: str  # "new", "changed", or "conflict" (locally modified shipped profile file)
    src: Path
    dst: Path


@dataclass
class UpdatePlan:
    genos: Path
    installed: str
    bundled: str
    changes: list[Change]
    shielded: list[Path]
    obsolete: list[Path]
    profile_conflicts: list[Change] = field(default_factory=list)


def _pruned_profile(genos: Path, rel: str) -> bool:
    """profiles/<name>/... whose folder the project deleted (Day 0 prunes unused profiles)."""
    parts = rel.split("/")
    return parts[0] == "profiles" and len(parts) > 2 and not (genos / "profiles" / parts[1]).is_dir()


def _is_shipped_profile_file(rel: str) -> bool:
    """Shipped profile/template files under profiles/<dir>/... (excludes profiles/README.md)."""
    parts = rel.split("/")
    return parts[0] == "profiles" and len(parts) > 2


def _project_owned_profile(rel: str) -> bool:
    """profiles/local/ is the project's own profile namespace: update never reads, writes, or deletes it."""
    return rel.split("/")[:2] == ["profiles", "local"]


def _same(a: bytes, b: bytes) -> bool:
    return a == b or a.replace(b"\r\n", b"\n") == b.replace(b"\r\n", b"\n")


def plan_update(root: Path) -> UpdatePlan:
    """Compare the install under root with the bundled kernel. Shipped files only; brain/ is never shipped."""
    genos = find_install(root)
    if genos is None:
        raise GenosError(
            f"no genOS install in {root} (looked for a genOS kernel AGENTS.md here and in genOS/). "
            "Run this from the repository root. New repository: `genos init`."
        )
    installed = install_version(genos / "AGENTS.md")
    bundled = framework_version(KERNEL / "AGENTS.md")
    if version_key(installed) > version_key(bundled):
        raise GenosError(f"installed genOS {installed} is newer than this package ({bundled}). Run `uvx genos-cli@latest update`.")
    pairs = [
        (rel, genos / rel)
        for rel in kernel_files(KERNEL_PATHS)
        if not _pruned_profile(genos, rel) and not _project_owned_profile(rel)
    ]
    pairs += [(rel, root / rel) for rel in kernel_files(DISCOVERY_PATHS)]
    changes, shielded, profile_conflicts = [], [], []
    for rel, dst in pairs:
        src = KERNEL / rel
        if rel in ROOT_OWNED and genos == root:
            continue
        if not dst.exists():
            changes.append(Change("new", src, dst))
        elif _same(dst.read_bytes(), src.read_bytes()):
            continue
        elif AGENCY_MARKER in dst.read_text(encoding="utf-8", errors="replace"):
            shielded.append(dst)
        elif _is_shipped_profile_file(rel) and not profile_hashes.is_shipped(rel, dst.read_bytes()):
            # Edited away from every version genOS ever shipped here; an untouched older copy updates normally.
            profile_conflicts.append(Change("conflict", src, dst))
        else:
            changes.append(Change("changed", src, dst))
    obsolete = [genos / rel for rel in OBSOLETE if (genos / rel).is_file()]
    return UpdatePlan(genos, installed, bundled, changes, shielded, obsolete, profile_conflicts)


def apply_update(plan: UpdatePlan, *, keep_profiles: bool = False, overwrite_profiles: bool = False) -> None:
    """Apply plan all-or-nothing: any failure (including post-update validation) restores every touched file.

    Locally modified shipped profiles (plan.profile_conflicts) are never overwritten silently: the caller
    must choose keep_profiles (leave them, apply everything else) or overwrite_profiles (reset to bundled).
    """
    if keep_profiles and overwrite_profiles:
        raise GenosError("choose at most one of keep_profiles and overwrite_profiles.")
    if plan.profile_conflicts and not (keep_profiles or overwrite_profiles):
        names = ", ".join(c.dst.as_posix() for c in plan.profile_conflicts)
        raise GenosError(
            f"modified shipped profile conflict(s): {names}. "
            "Move custom overrides to profiles/local/, or pass --keep-profiles / --overwrite-profiles."
        )
    to_write = [*plan.changes, *(plan.profile_conflicts if overwrite_profiles else [])]
    tracked = [str(plan.genos.resolve()), *(str(c.dst.resolve()) for c in to_write), *(str(p.resolve()) for p in plan.obsolete)]
    try:
        common = Path(os.path.commonpath(tracked))
    except ValueError:  # resolved paths on different drives (junction/symlink): fall back to the install dir
        common = plan.genos.resolve()
    with FileTransaction(common) as txn:
        # AGENTS.md (the version line) goes last, so an interrupted update still plans as outdated.
        for change in sorted(to_write, key=lambda c: c.dst == plan.genos / "AGENTS.md"):
            txn.copy(change.src, change.dst)
        for path in plan.obsolete:
            txn.unlink(path)
        txn.rmdir_if_empty(plan.genos / "guides" / "plans")
        if framework_version(plan.genos / "AGENTS.md") != plan.bundled:
            raise GenosError("post-update validation failed: installed AGENTS.md version did not match bundled kernel")


def changelog_since(text: str, installed: str) -> str:
    """CHANGELOG.md sections for versions newer than installed, in file order."""
    heads = list(CHANGELOG_HEADING_RE.finditer(text))
    sections = []
    for i, head in enumerate(heads):
        if version_key(head.group(1)) > version_key(installed):
            end = heads[i + 1].start() if i + 1 < len(heads) else len(text)
            sections.append(text[head.start():end].rstrip())
    return "\n\n".join(sections)
