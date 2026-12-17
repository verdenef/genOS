"""Brain states a genOS user passes through, for the M4.4 lifecycle and agent smoke tests."""

from __future__ import annotations

import os
import re
import subprocess
from pathlib import Path

from genos_cli.kernel import load_script

_DOCTOR = load_script("doctor")
VISION = "A command line greeter that proves genOS end to end."
_TEMPLATE_M1 = (
    "## M1 — _TBD_\n\n- **Status:** planned\n- **Objective:** _TBD_\n- **Deliverables:**\n  - _TBD_\n"
    "- **Completion criteria:**\n  - _TBD_\n- **Dependencies:** none\n- **Systems:** _TBD_"
)
M1_SECTION = (
    "## M1 — Greeter\n\n- **Status:** active\n- **Objective:** Print a greeting from the command line.\n"
    "- **Deliverables:**\n  - `hello.py` printing `Hello, genOS`.\n"
    "- **Completion criteria:**\n  - `python hello.py` prints `Hello, genOS`.\n- **Dependencies:** none\n- **Systems:** none"
)
M2_SECTION = (
    "## M2 — Farewell\n\n- **Status:** active\n- **Objective:** Print a farewell.\n"
    "- **Deliverables:**\n  - `bye.py` printing `Bye, genOS`.\n"
    "- **Completion criteria:**\n  - `python bye.py` prints `Bye, genOS`.\n- **Dependencies:** M1\n- **Systems:** none"
)


def link_dir(target: Path, link: Path) -> None:
    """A directory symlink, or a junction on Windows without the symlink privilege."""
    try:
        os.symlink(target, link, target_is_directory=True)
    except OSError:
        if os.name != "nt":
            raise
        subprocess.run(["cmd", "/c", "mklink", "/J", str(link), str(target)], check=True, capture_output=True)


def _text(path: Path) -> str:
    return path.read_bytes().decode("utf-8").replace("\r\n", "\n")


def edit(path: Path, old: str, new: str) -> None:
    """Replace old with new once, LF-normalized so CRLF checkouts behave the same; old must be present."""
    text = _text(path)
    if old not in text:
        raise AssertionError(f"{path.name}: expected text not found: {old[:60]!r}")
    path.write_bytes(text.replace(old, new, 1).encode("utf-8"))


def set_key(progress: Path, key: str, value: str) -> None:
    """Set a top-level 20_PROGRESS.yaml key (replacing a block list too). A value starting with a newline is a block list."""
    text = _text(progress)
    line = f"{key}:" + ("" if value.startswith("\n") else " ") + value
    new, count = re.subn(rf"^{key}:.*(?:\n  - .*)*$", lambda _: line, text, count=1, flags=re.MULTILINE)
    if not count:
        raise AssertionError(f"20_PROGRESS.yaml has no key {key!r}")
    progress.write_bytes(new.encode("utf-8"))


def day0(brain: Path) -> None:
    """What Day 0 setup leaves behind: intent, a first active milestone, and the pointer to it."""
    edit(brain / "00_PROJECT.md", "## Vision\n\n_TBD_", f"## Vision\n\n{VISION}")
    roadmap = brain / "50_ROADMAP.md"
    edit(roadmap, "| M1 | — | planned | _TBD_ — First major program milestone |", "| M1 | — | active | Greeter |")
    edit(roadmap, _TEMPLATE_M1, M1_SECTION)
    progress = brain / "20_PROGRESS.yaml"
    set_key(progress, "current_milestone", "M1")
    set_key(progress, "last_updated", '"2026-12-13"')
    set_key(progress, "last_agent", "day0-fixture")
    set_key(progress, "last_ide", "test")
    set_key(progress, "session_summary", '"Day 0 setup done: Vision set, M1 Greeter active, no code yet."')


def kickoff_checkpoint(brain: Path, plan: str = "docs/plans/greeter.md") -> None:
    """Execution checkpointing (AGENTS.md multi-agent protocol rule 2) right after a plan is approved."""
    progress = brain / "20_PROGRESS.yaml"
    set_key(progress, "active_plan", f'"{plan}"')
    set_key(progress, "working_on", '\n  - "M1 Task 1: hello.py (owner: claude-code@test, since: 2026-12-13)"')


def _sign_handoff(progress: Path, summary: str) -> None:
    """workflow-shutdown.md Post-Gate steps 7-8: who wrote the handoff, when, and the self-contained summary."""
    set_key(progress, "last_updated", '"2026-12-14"')
    set_key(progress, "last_agent", "claude-code")
    set_key(progress, "last_ide", "test")
    set_key(progress, "session_summary", f'"{summary}"')


def pause_shutdown(brain: Path) -> None:
    """SHUTDOWN mid-milestone: keep active_plan and working_on, write the handoff."""
    _sign_handoff(brain / "20_PROGRESS.yaml", "Paused mid-M1: hello.py drafted; next agent finishes Task 1 of docs/plans/greeter.md.")


def complete_shutdown(brain: Path) -> None:
    """SHUTDOWN after finishing M1: M1 done, M2 active, pointer moved, execution RAM cleared."""
    roadmap = brain / "50_ROADMAP.md"
    edit(roadmap, "| M1 | — | active | Greeter |", "| M1 | — | done | Greeter |\n| M2 | — | active | Farewell |")
    edit(roadmap, "## M1 — Greeter\n\n- **Status:** active", "## M1 — Greeter\n\n- **Status:** done")
    edit(roadmap, "- **Systems:** none", "- **Systems:** none\n\n---\n\n" + M2_SECTION)
    progress = brain / "20_PROGRESS.yaml"
    set_key(progress, "current_milestone", "M2")
    set_key(progress, "active_plan", "null")
    set_key(progress, "working_on", "[]")
    _sign_handoff(progress, "M1 Greeter done: hello.py prints Hello, genOS. Next: kickoff to plan M2 Farewell.")


# Recovery rule for the smoke checker (stricter than doctor's _criteria_items, which counts unknown bold labels as criteria).
# A '**Completion criteria:**' label anywhere in the milestone section.
# Recovery also needs real content after it: inline text, or '-'/'*' bullets at any indentation, optionally
# after one blank line. A bullet that opens with its own '**Label:**' is the next field, not a criterion.
_CRITERIA_RE = re.compile(
    r"^[ \t]*(?:[-*][ \t]+)?\*\*Completion criteria:\*\*(?P<inline>[^\n]*)(?:\n|\Z)"
    r"(?:[ \t]*\n)?"
    r"(?P<items>(?:[ \t]*[-*][ \t]+(?!\*\*[^*\n]+:\*\*)[^\n]*(?:\n|\Z))*)",
    re.MULTILINE,
)


def roadmap_sections(brain: Path) -> dict[str, str]:
    """Milestone id -> section body, split exactly as doctor.py does ('## <ID> — ' up to the next '## ')."""
    return _DOCTOR._section_bodies(_text(brain / "50_ROADMAP.md").splitlines())


def section_status(body: str) -> str | None:
    """The first '- **Status:**' line of a section, indented or not (doctor.py's rule)."""
    for line in body.splitlines():
        match = _DOCTOR.STATUS_RE.match(line.strip())
        if match:
            return match.group(1)
    return None


def completion_criteria(body: str) -> str | None:
    """The completion criteria text of a section, or None when the label is missing, empty, or _TBD_."""
    match = _CRITERIA_RE.search(body)
    if not match:
        return None
    content = "\n".join(line.strip() for line in (match.group("inline") + "\n" + match.group("items")).splitlines() if line.strip())
    return None if not content or "_TBD_" in content else content


def milestone_status(brain: Path, mid: str) -> str | None:
    body = roadmap_sections(brain).get(mid)
    return None if body is None else section_status(body)


def recovery_facts(brain: Path) -> dict:
    """What a cold-start agent needs from the brain alone (AGENTS.md zero-history recovery)."""
    data = _DOCTOR.parse_progress(_text(brain / "20_PROGRESS.yaml"))
    mid = data.get("current_milestone")
    if not mid:
        raise AssertionError("no current_milestone")
    body = roadmap_sections(brain).get(str(mid))
    if body is None:
        raise AssertionError(f"{mid} has no '## {mid} —' section in 50_ROADMAP.md")
    if section_status(body) != "active":
        raise AssertionError(f"{mid} is not active")
    criteria = completion_criteria(body)
    if criteria is None:
        raise AssertionError(f"{mid} has no completion criteria")
    if not data.get("session_summary"):
        raise AssertionError("no session_summary")
    return {"milestone": mid, "criteria": criteria, "summary": data["session_summary"]}
