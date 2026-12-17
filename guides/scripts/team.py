"""genOS branch tools (Python 3 stdlib only).

Usage (from the repository root):
    python <genos>/guides/scripts/team.py start           # give this branch its own progress file
    python <genos>/guides/scripts/team.py start --move    # same, and move the work in 20_PROGRESS.yaml into it
    python <genos>/guides/scripts/team.py next-id DEC     # next number no known branch uses (or TASK)
    python <genos>/guides/scripts/team.py renumber DEC-025 DEC-027    # this branch's own entry, before merging
    python <genos>/guides/scripts/team.py board           # who is working on what, read from every branch
    python <genos>/guides/scripts/team.py catchup         # what landed that this checkout has not seen
    python <genos>/guides/scripts/team.py land-check      # is the last commit ready to merge?

These read what Git already has, so run `git fetch` first. Process and rules: guides/prompts/workflow-team.md.
The active progress file is brain/progress/<branch>.yaml when it exists, otherwise brain/20_PROGRESS.yaml (DEC-025).
"""

from __future__ import annotations

import argparse
import collections
import re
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


ID_FILES = {"DEC": "30_DECISIONS.md", "TASK": "40_BACKLOG.md"}
DECISION_RE = re.compile(r"^\|\s*(DEC-\d+)\s*\|\s*([A-Za-z_]+)\s*\|[^|]*\|\s*(.*?)\s*\|\s*$")
SHOWN = 20  # landed commits catchup prints


def git(brain: Path, *args: str) -> str:
    return doctor._git_out(brain, *args).decode("utf-8", "replace")


def branch_ref(repo: Path, name: str) -> str:
    """Full ref of a branch, the shared copy on origin first; '' when there is none."""
    refs = [f"refs/remotes/origin/{name}", f"refs/heads/{name}"]
    known = git(repo, "for-each-ref", "--format=%(refname)", *refs).split()  # also lists <name>/...
    return next((ref for ref in refs if ref in known), "")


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
            if branch_ref(repo, name):
                return name
        except (OSError, subprocess.CalledProcessError):
            pass
    return ""


def known_default(repo: Path, default: str = "") -> str:
    default = default or default_branch(repo)
    if not default:
        raise SystemExit("FAIL: cannot tell which branch is the default (no origin/HEAD, main or master). Ask the human, then pass --default NAME.")
    return default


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
    default = known_default(brain, default)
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


def read_at(brain: Path, specs: list[str]) -> dict[str, str]:
    """Text of each '<revision>:<path inside brain/>' that exists, read by one Git process however many branches there are."""
    prefix = git(brain, "rev-parse", "--show-prefix").rstrip("\n")
    names = "".join(spec.replace(":", f":{prefix}", 1) + "\n" for spec in specs)  # a revision never holds ':'
    raw = subprocess.run(["git", "-C", str(brain), "cat-file", "--batch"], input=names.encode("utf-8"), capture_output=True, check=True).stdout
    found, at = {}, 0
    for spec in specs:
        end = raw.index(b"\n", at)
        header, at = raw[at:end], end + 1
        if header.endswith(b" missing"):
            continue
        size = int(header.rsplit(b" ", 1)[1])
        found[spec] = raw[at : at + size].decode("utf-8", "replace")
        at += size + 1
    return found


def on_disk(brain: Path, name: str) -> str:
    path = brain / name
    return path.read_text(encoding="utf-8", errors="replace") if path.is_file() else ""


def entries(kind: str, text: str) -> dict[str, tuple[str, str]]:
    """ID -> (title, status) of each decision Index row or backlog item."""
    found = {}
    for line in text.splitlines():
        if kind == "DEC" and (row := DECISION_RE.match(line)):
            found[row.group(1)] = (row.group(3), row.group(2))
        elif kind == "TASK" and (item := doctor.TASK_ITEM_RE.match(line)):
            found[item.group(1)] = (line[item.end():].strip(), "")
    return found


def used_numbers(brain: Path, kind: str) -> set[int]:
    """Every number of this kind in its file, on disk and on each known branch. A gap is harmless, a reuse is not."""
    name = ID_FILES[kind]
    texts = [on_disk(brain, name)]
    try:
        refs = git(brain, "for-each-ref", "--format=%(refname)", "refs/heads", "refs/remotes").split()
        texts += read_at(brain, [f"{ref}:{name}" for ref in refs]).values()
    except (OSError, subprocess.CalledProcessError):
        print("NOTE: Git is not available here, so only the brain on disk was checked.")
    return {int(n) for text in texts for n in re.findall(rf"\b{kind}-(\d+)", doctor.IGNORED_TEXT_RE.sub(" ", text))}


def next_id(brain: Path, kind: str) -> str:
    return f"{kind}-{max(used_numbers(brain, kind), default=0) + 1:03d}"


def fork_point(brain: Path, ref: str) -> str:
    try:
        return git(brain, "merge-base", "HEAD", ref).strip()
    except subprocess.CalledProcessError:
        raise SystemExit(f"FAIL: this branch and {short(ref)} share no history here. In a shallow clone, run `git fetch --unshallow` first.") from None


def short(ref: str) -> str:
    return re.sub(r"^refs/(heads|remotes)/", "", ref)


def default_ref(brain: Path, default: str) -> tuple[str, str]:
    """(name, full ref) of the default branch."""
    name = known_default(brain, default)
    ref = branch_ref(brain, name)
    if not ref:
        raise SystemExit(f"FAIL: there is no branch {name} here. Run `git fetch`, or pass --default NAME.")
    return name, ref


def renumber(brain: Path, old: str, new: str, default: str = "") -> str:
    kinds = [match and match.group(1) for match in (re.fullmatch(r"(DEC|TASK)-\d{3,}", item) for item in (old, new))]
    if not kinds[0] or kinds[0] != kinds[1]:
        raise SystemExit(f"FAIL: {old} and {new} must be two IDs of the same kind, such as DEC-025 DEC-027.")
    home = ID_FILES[kinds[0]]
    name, ref = default_ref(brain, default)
    base = fork_point(brain, ref)
    if old in entries(kinds[0], read_at(brain, [f"{base}:{home}"]).get(f"{base}:{home}", "")):
        raise SystemExit(f"FAIL: {old} is already on {name}, so it is not only this branch's entry. If two entries now share it, change this branch's mentions by hand. Nothing changed.")
    if old not in entries(kinds[0], on_disk(brain, home)):
        raise SystemExit(f"FAIL: there is no {old} in {home}. Nothing changed.")
    if int(new.rpartition("-")[2]) in used_numbers(brain, kinds[0]):
        raise SystemExit(f"FAIL: {new} is already used; `team.py next-id {kinds[0]}` gives a free one. Nothing changed.")
    top = Path(git(brain, "rev-parse", "--show-toplevel").strip())
    mention = re.compile(rb"(?<!\w)" + old.encode() + rb"(?!\w)")
    changed, left = [], []
    names = [item for item in git(top, "grep", "-l", "-z", "-I", "--untracked", "-F", "-e", old).split("\0") if item]
    names.sort(key=lambda item: (top / item).resolve() == (brain / home).resolve())  # the entry last: a killed run can be repeated
    for item in names:
        path = top / item
        before = subprocess.run(["git", "-C", str(top), "show", f"{base}:{item}"], capture_output=True).stdout
        inherited = {line.rstrip(b"\r\n") for line in before.splitlines()}  # lines older than the branch may mean something else
        lines = path.read_bytes().splitlines(keepends=True)
        ours = [line if line.rstrip(b"\r\n") in inherited else mention.sub(new.encode(), line) for line in lines]
        if ours != lines:
            path.write_bytes(b"".join(ours))
            changed.append(item)
        if any(map(mention.search, ours)):
            left.append(item)
    report = f"{old} is now {new} in: {', '.join(changed)}"
    return report + (f"\nCHECK: lines older than this branch still say {old} in: {', '.join(left)}" if left else "")


def plain(text: object) -> str:
    """Text from someone else's branch, without control characters that could rewrite the terminal."""
    return "".join(ch if ch.isprintable() else "?" for ch in str(text))


def unmerged_branches(brain: Path, name: str, ref: str) -> dict[str, tuple[str, str]]:
    """Branch -> (ref, 'author, age') of its newest copy, newest first, without the default branch and merged ones."""
    fields = "%(committerdate:unix)%09%(refname)%09%(symref)%09%(authorname), %(committerdate:relative)"
    rows = [line.split("\t", 3) for line in git(brain, "for-each-ref", f"--no-merged={ref}", f"--format={fields}", "refs/heads", "refs/remotes").splitlines()]
    found: dict[str, tuple[str, str]] = {}
    for _, full, symref, last in sorted(rows, key=lambda row: -int(row[0])):
        branch = full.split("/", 2 if full.startswith("refs/heads/") else 3)[-1]
        if not symref and branch != name:
            found.setdefault(branch, (full, last))
    return found


def board(brain: Path, default: str = "") -> str:
    name, ref = default_ref(brain, default)
    branches = unmerged_branches(brain, name, ref)
    files = {branch: f"{tip}:progress/{branch}.yaml" for branch, (tip, _) in branches.items()}
    logs = {branch: f"{tip}:{ID_FILES['DEC']}" for branch, (tip, _) in branches.items()}
    texts = read_at(brain, [f"{ref}:{ID_FILES['DEC']}", *files.values(), *logs.values()])
    rows, notes = [("BRANCH", "LAST COMMIT", "MILESTONE", "SYSTEMS", "WORKING ON")], []
    shared = collections.defaultdict(list)
    for branch, (_, last) in branches.items():
        if files[branch] not in texts:
            continue
        try:
            data = doctor.parse_progress(texts[files[branch]])
        except ValueError as exc:
            notes.append(f"UNREADABLE: {branch}: {exc}")
            continue
        systems, working, blocked = ([str(item) for item in data.get(key) or []] if isinstance(data.get(key), list) else [] for key in ("systems_in_scope", "working_on", "blocked"))
        rows.append((branch, last, str(data.get("current_milestone")), ", ".join(systems) or "-", "; ".join(working) or "-"))
        for system in dict.fromkeys(systems):
            shared[f"{system} is in scope"].append(branch)
        for task in dict.fromkeys(re.findall(r"\bTASK-\d+", " ".join(working))):
            shared[f"{task} is in progress"].append(branch)
        notes += [f"BLOCKED: {branch}: {item}" for item in blocked]
    notes += [f"OVERLAP: {what} on {', '.join(sorted(where))}" for what, where in shared.items() if len(where) > 1]
    landed = entries("DEC", texts.get(f"{ref}:{ID_FILES['DEC']}", ""))
    pending = collections.defaultdict(list)
    for branch, (tip, _) in branches.items():
        new = {item: entry for item, entry in entries("DEC", texts.get(logs[branch], "")).items() if landed.get(item, ("",))[0] != entry[0]}
        if not new:
            continue
        try:  # an old branch still has the titles it started with; those are not its decisions
            base = git(brain, "merge-base", tip, ref).strip()
        except subprocess.CalledProcessError:
            continue
        old = entries("DEC", read_at(brain, [f"{base}:{ID_FILES['DEC']}"]).get(f"{base}:{ID_FILES['DEC']}", ""))
        for item, (title, status) in new.items():
            if item not in old:
                pending[f"{item} {title} ({status}, on "].append(branch)
    notes += [f"DECISION NOT LANDED: {what}{', '.join(sorted(where))})" for what, where in pending.items()]
    if len(rows) == 1:
        lines = ["No branch has work in progress that Git knows of (a branch appears once its progress file is committed, and pushed if it is someone else's)."]
    else:
        widths = [max(len(plain(row[i])) for row in rows) for i in range(4)]
        lines = ["  ".join([*(plain(cell).ljust(width) for cell, width in zip(row, widths)), plain(row[4])]) for row in rows]
    return "\n".join(lines + [plain(note) for note in notes])


def catchup(brain: Path, default: str = "") -> str:
    name, ref = default_ref(brain, default)
    behind = int(git(brain, "rev-list", "--count", f"HEAD..{ref}"))
    on_default = doctor.current_branch(brain) == name
    lines = [f"This checkout is {behind} commit{'' if behind == 1 else 's'} behind {short(ref)}; {'pull' if on_default else 'merge it in'} before relying on the brain here."] if behind else []
    if on_default:  # work branches do not edit 20_PROGRESS.yaml, so its summary is as old as its last commit
        to = ref if behind else "HEAD"
        since = git(brain, "log", "-1", "--format=%H", to, "--", "20_PROGRESS.yaml").strip()
        label = "20_PROGRESS.yaml was last updated"
    else:
        to, since, label = ref, fork_point(brain, ref), "this branch started or last merged it in"
    if not since:
        raise SystemExit(f"FAIL: 20_PROGRESS.yaml has never been committed on {name}, so there is nothing to compare with.")
    landed = git(brain, "log", "--first-parent", "--format=%h %an, %cr: %s", f"{since}..{to}").splitlines()
    if not landed:
        return "\n".join([*lines, f"Nothing landed on {short(ref)} since {label}."])
    lines.append(f"Landed on {short(ref)} since {label} ({len(landed)}):")
    lines += [f"LANDED: {item}" for item in landed[:SHOWN]]
    if len(landed) > SHOWN:
        lines.append(f"... and {len(landed) - SHOWN} older")
    for kind, home in ID_FILES.items():
        texts = read_at(brain, [f"{since}:{home}", f"{to}:{home}"])
        old, new = (entries(kind, texts.get(f"{rev}:{home}", "")) for rev in (since, to))
        if kind == "DEC":
            for item, (title, status) in new.items():
                if item not in old:
                    lines.append(f"DECISION: {item} {title} ({status})")
                elif old[item] != (title, status):
                    lines.append(f"DECISION: {item} {title} ({old[item][1]} -> {status})")
        if not on_default:
            for item, (title, _) in entries(kind, on_disk(brain, home)).items():
                if item in new and item not in old and new[item][0] != title:
                    lines.append(f"COLLISION: {item} is '{title}' here and '{new[item][0]}' on {short(ref)}. If they are different entries, renumber this one before merging: team.py renumber {item} {next_id(brain, kind)}")
    changed = git(brain, "diff", "--name-only", "-z", since, to, "--", ".", "../AGENTS.md").split("\0")
    lines += [f"CHANGED: {item}" for item in changed if item]
    return "\n".join(map(plain, lines))


def land_check(brain: Path, default: str = "") -> list[str]:
    """What still stops the last commit from landing; [] when it is ready."""
    name, ref = default_ref(brain, default)
    if doctor.current_branch(brain) == name:
        raise SystemExit(f"FAIL: {name} is the default branch, so there is nothing to land.")
    issues = []
    behind = int(git(brain, "rev-list", "--count", f"HEAD..{ref}"))
    if behind:
        issues.append(f"this branch lacks {behind} commit(s) of {short(ref)}; merge it in and test the result")
    base = fork_point(brain, ref)
    added = git(brain, "diff", "--name-only", "--diff-filter=d", "--no-renames", "-z", base, "HEAD", "--", "progress").split("\0")
    issues += [f"{item} would reach {name}; move lasting information out of it, then delete it" for item in added if item]
    shared = "20_PROGRESS.yaml"
    texts = read_at(brain, [f"{base}:{shared}", f"HEAD:{shared}", "HEAD:50_ROADMAP.md"])
    try:
        before, after = (doctor.parse_progress(texts.get(f"{rev}:{shared}", "")) for rev in (base, "HEAD"))
    except ValueError as exc:
        return [*issues, f"{shared}: {exc}"]
    moved = {**before, **{key: ([] if key in doctor.LIST_KEYS or isinstance(before[key], list) else None) for key in IN_FLIGHT_KEYS if key in before}, "session_summary": MOVED_SUMMARY.strip('"')}
    if after in (before, moved):  # untouched, or emptied by start --move
        return issues
    old = before.get("current_milestone")
    if after.get("current_milestone") == old or doctor._roadmap_index(texts.get("HEAD:50_ROADMAP.md", "")).get(old) == "active":
        issues.append(f"{shared} differs from {name}, but this branch did not finish {old}; restore it: git checkout {short(ref)} -- <genos>/brain/{shared}")
    elif after.get("session_summary") == before.get("session_summary"):
        issues.append(f"{shared} points at a new milestone with the old session_summary; say there what {name} holds after this lands")
    return issues


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="genOS branch tools.")
    commands = parser.add_subparsers(dest="command", required=True)
    start_parser = commands.add_parser("start", help="give the checked-out branch its own progress file")
    start_parser.add_argument("--move", action="store_true", help="move the in-flight work out of 20_PROGRESS.yaml instead of starting empty")
    next_parser = commands.add_parser("next-id", help="print the next ID that no known branch uses")
    next_parser.add_argument("kind", choices=sorted(ID_FILES))
    renumber_parser = commands.add_parser("renumber", help="give this branch's own entry a new ID, before the default branch is merged in")
    renumber_parser.add_argument("old")
    renumber_parser.add_argument("new")
    board_parser = commands.add_parser("board", help="show the work in progress on every known branch")
    catchup_parser = commands.add_parser("catchup", help="show what landed that this checkout or its summary has not seen")
    land_parser = commands.add_parser("land-check", help="fail if the last commit is not ready to merge")
    for item in (start_parser, renumber_parser, board_parser, catchup_parser, land_parser):
        item.add_argument("--default", default="", metavar="NAME", help="the default branch, when origin/HEAD, main and master cannot tell")
    args = parser.parse_args(argv)
    doctor.tolerate_any_branch_name()
    try:
        if args.command == "start":
            print(start(BRAIN, default=args.default, move=args.move))
        elif args.command == "next-id":
            print(next_id(BRAIN, args.kind))
        elif args.command == "renumber":
            print(renumber(BRAIN, args.old, args.new, args.default))
        elif args.command == "board":
            print(board(BRAIN, args.default))
        elif args.command == "catchup":
            print(catchup(BRAIN, args.default))
        elif args.command == "land-check":
            issues = land_check(BRAIN, args.default)
            print("\n".join(f"FAIL: {issue}" for issue in issues) or "OK: the last commit is ready to land.")
            return 1 if issues else 0
    except (OSError, subprocess.CalledProcessError) as exc:
        detail = exc.stderr.decode("utf-8", "replace").strip() if getattr(exc, "stderr", None) else exc
        raise SystemExit(f"FAIL: Git could not answer: {detail}") from None
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
