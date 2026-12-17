"""genOS branch tools (Python 3 stdlib only).

Usage (from the repository root):
    python <genos>/guides/scripts/team.py start           # give this branch its own progress file
    python <genos>/guides/scripts/team.py start --move    # same, and move the work in 20_PROGRESS.yaml into it

The active progress file is brain/progress/<branch>.yaml when it exists, otherwise brain/20_PROGRESS.yaml (DEC-025).
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
BRAIN = SCRIPTS_DIR.parents[1] / "brain"
sys.path.insert(0, str(SCRIPTS_DIR))

import doctor  # noqa: E402

SHARED_KEYS = ("schema_version", "current_milestone", "systems_in_scope")  # what a new branch file copies
IN_FLIGHT_KEYS = ("working_on", "active_plan", "blocked", "known_issues", "current_scene", "session_summary")
MOVED_SUMMARY = '"No work in progress here: it was moved to a branch progress file (team.py start --move)."'


def default_branch(repo: Path) -> str:
    """origin/HEAD, then main, then master; '' when none can be determined."""
    prefix = "refs/remotes/origin/"
    try:
        ref = doctor._git_out(repo, "symbolic-ref", "-q", prefix + "HEAD").decode("utf-8", "replace").strip()
        if ref.startswith(prefix):
            return ref[len(prefix):]
    except (OSError, subprocess.CalledProcessError):
        pass
    for name in ("main", "master"):
        try:
            if doctor._git_out(repo, "for-each-ref", f"refs/heads/{name}", prefix + name):
                return name
        except (OSError, subprocess.CalledProcessError):
            pass
    return ""


def reset_keys(text: str, values: dict[str, str]) -> str:
    """Set each key in values to its raw YAML value, dropping its list items; every other line stays as it is."""
    out, dropping = [], False
    for line in text.splitlines(keepends=True):
        body = line.rstrip("\r\n")
        match = doctor.KEY_RE.match(body)
        if match:
            key = match.group(1)
            dropping = key in values
            if dropping:
                line = f"{key}: {values[key]}" + line[len(body):]
        elif dropping and body[:1] in (" ", "\t") and body.strip().startswith("- "):
            continue
        out.append(line)
    return "".join(out)


def start(brain: Path, default: str = "", move: bool = False) -> str:
    branch = doctor.current_branch(brain)
    if not branch:
        raise SystemExit("FAIL: no branch is checked out, so there is nothing to start. Create or check out a branch first.")
    default = default or default_branch(brain)
    if not default:
        raise SystemExit("FAIL: cannot tell which branch is the default (no origin/HEAD, main or master). Ask the human, then pass --default NAME.")
    if branch == default:
        raise SystemExit(f"FAIL: {branch} is the default branch; it uses 20_PROGRESS.yaml. Create a work branch first.")
    main_file = brain / "20_PROGRESS.yaml"
    try:
        text = main_file.read_bytes().decode("utf-8")
        data = doctor.parse_progress(text)
    except (OSError, ValueError) as exc:
        raise SystemExit(f"FAIL: cannot read {main_file}: {exc}. Run doctor.py first.") from None

    def empty(keys) -> dict[str, str]:
        return {key: "[]" if key in doctor.LIST_KEYS or isinstance(data[key], list) else "null" for key in keys if key in data}

    target = brain / "progress" / f"{branch}.yaml"
    content = text if move else reset_keys(text, empty(key for key in data if key not in SHARED_KEYS))
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        with open(target, "xb") as handle:  # never overwrite a handoff
            handle.write(content.encode("utf-8"))
    except FileExistsError:
        raise SystemExit(f"FAIL: {target} already exists; this branch is started (or the name differs only in letter case). Nothing changed.") from None
    except OSError as exc:
        raise SystemExit(f"FAIL: cannot create {target}: {exc}") from None
    if branch not in doctor.progress_files(brain):  # Windows and macOS reuse a folder whose name differs only in case
        target.unlink()
        raise SystemExit(f"FAIL: a folder in {brain / 'progress'} matches {branch} except for letter case, so its file would not be read. Rename the branch to match the folder. Nothing changed.")
    if move:  # written second: a kill in between leaves the work in both files, never in neither
        main_file.write_bytes(reset_keys(text, {**empty(IN_FLIGHT_KEYS), "session_summary": MOVED_SUMMARY}).encode("utf-8"))
    return f"{'moved the work in 20_PROGRESS.yaml to' if move else 'created'} {target}; it is now the active progress file on {branch}. Commit it with your work."


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="genOS branch tools.")
    commands = parser.add_subparsers(dest="command", required=True)
    start_parser = commands.add_parser("start", help="give the checked-out branch its own progress file")
    start_parser.add_argument("--move", action="store_true", help="move the in-flight work out of 20_PROGRESS.yaml instead of starting empty")
    start_parser.add_argument("--default", default="", metavar="NAME", help="the default branch, when origin/HEAD, main and master cannot tell")
    args = parser.parse_args(argv)
    doctor.tolerate_any_branch_name()
    print(start(BRAIN, default=args.default, move=args.move))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
