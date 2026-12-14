"""genos command line: init, update, doctor, install-agent (run in the repository root)."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import scaffold, update
from .kernel import KERNEL, SIDECAR_DIR, GenosError, find_install, framework_version, load_script


def _rel(path: Path, root: Path) -> str:
    try:
        return path.relative_to(root).as_posix()
    except ValueError:
        return str(path)


def _init(root: Path, args: argparse.Namespace) -> int:
    for line in scaffold.init(root, sidecar=args.sidecar):
        print(line)
    genos = find_install(root)
    if args.hook:
        print(scaffold.install_hook(root, genos, scaffold.system_python()))
    else:
        hook = _rel(genos / "guides" / "scripts" / "hook.py", root)
        print(f"optional: block commits that stage an invalid brain: python {hook} install")
    setup = _rel(genos / "guides" / "prompts" / "setup-init.md", root)
    print(f"next: open this repository in your AI IDE and paste {setup} to run Day 0 setup.")
    return 0


def _update(root: Path, args: argparse.Namespace) -> int:
    plan = update.plan_update(root)
    print(f"genOS {plan.installed} is installed; this package ships {plan.bundled}.")
    check_update = sys.stdout.isatty() if args.check_update is None else args.check_update
    if check_update:
        notice = load_script("doctor").update_notice_for_version(plan.bundled, label="bundled")
        if notice:
            print(f"NOTICE: {notice}")
    for path in plan.shielded:
        print(f"  shielded  {_rel(path, root)} (project-installed Agency Agent)")
    if not plan.changes and not plan.obsolete and not plan.profile_conflicts:
        print("Already up to date.")
        return 0
    for change in plan.changes:
        print(f"  {change.kind:<8}  {_rel(change.dst, root)}")
    for path in plan.obsolete:
        print(f"  {'remove':<8}  {_rel(path, root)}")
    for conflict in plan.profile_conflicts:
        print(f"  {'conflict':<8}  {_rel(conflict.dst, root)} (edited away from every shipped version)")
    notes = update.changelog_since((KERNEL / "CHANGELOG.md").read_text(encoding="utf-8"), plan.installed)
    if notes:
        print(f"\nRelease notes since {plan.installed}:\n\n{notes}\n")
    print(
        "Never touched: brain/, the sidecar .gitignore, CLAUDE.md, the root AGENTS.md pointer, a root install's LICENSE, "
        "profiles you removed, profiles/local/, and files genOS does not ship."
    )
    keep_profiles, overwrite_profiles = args.keep_profiles, args.overwrite_profiles
    if plan.profile_conflicts and not (keep_profiles or overwrite_profiles):
        # --yes approves the listed changes; it never decides a profile conflict.
        if args.yes or not sys.stdin.isatty():
            names = ", ".join(_rel(c.dst, root) for c in plan.profile_conflicts)
            print(
                f"Modified shipped profile conflict(s): {names}. No changes made. Move custom profiles to profiles/local/, "
                "or re-run with `--yes --keep-profiles` (keep your edits) or `--yes --overwrite-profiles` (reset shipped defaults)."
            )
            return 1
        try:
            choice = input("Shipped profile(s) were modified locally: [k]eep local / [o]verwrite with shipped / [a]bort? [a] ")
        except (EOFError, KeyboardInterrupt):
            choice = ""
        choice = choice.strip().lower()
        if choice in ("k", "keep"):
            keep_profiles = True
        elif choice in ("o", "overwrite"):
            overwrite_profiles = True
        else:
            print("No changes made.")
            return 1
    total = len(plan.changes) + len(plan.obsolete) + (len(plan.profile_conflicts) if overwrite_profiles else 0)
    if total == 0:
        print("Kept locally modified shipped profile(s); no other framework changes needed.")
        return 0
    if not args.yes:
        if not sys.stdin.isatty():
            print("No terminal to confirm in; re-run with --yes to apply.")
            return 1
        try:
            answer = input(f"Apply {total} change(s)? [y/N] ")
        except (EOFError, KeyboardInterrupt):
            answer = ""
        if answer.strip().lower() not in ("y", "yes"):
            print("No changes made.")
            return 1
    update.apply_update(plan, keep_profiles=keep_profiles, overwrite_profiles=overwrite_profiles)
    print(f"Updated {total} file(s). Validating the brain:")
    return load_script("doctor").main([str(plan.genos / "brain")])


def _doctor(root: Path, rest: list[str]) -> int:
    genos = find_install(root)
    if genos is None:
        raise GenosError(f"no genOS install in {root}. Run `genos init` first.")
    if (
        sys.stdout.isatty()
        and "--template" not in rest
        and "--check-update" not in rest
        and "--no-check-update" not in rest
    ):
        rest = [*rest, "--check-update"]
    return load_script("doctor").main([str(genos / "brain"), *rest])


def _install_agent(root: Path, rest: list[str]) -> int:
    if not any(arg == "--root" or arg.startswith("--root=") for arg in rest):
        rest = [*rest, "--root", str(root)]
    return load_script("install_agent").main(rest)


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="replace")  # CHANGELOG text on legacy Windows code pages
    parser = argparse.ArgumentParser(prog="genos", description="Install, upgrade, and validate genOS in the current repository.")
    parser.add_argument("--version", action="version", version=f"genOS {framework_version(KERNEL / 'AGENTS.md')}")
    commands = parser.add_subparsers(dest="command", metavar="COMMAND", required=True)
    init_parser = commands.add_parser("init", help="scaffold genOS here: kernel, brain from templates, IDE discovery files")
    init_parser.add_argument("--sidecar", action="store_true", help=f"install into {SIDECAR_DIR}/ and keep only discovery pointers at the root")
    init_parser.add_argument("--hook", action="store_true", help="also install the pre-commit hook that blocks invalid brain commits")
    update_parser = commands.add_parser("update", help="refresh framework files from this package; brain/ and your files are never touched")
    update_parser.add_argument("--yes", action="store_true", help="apply without asking")
    update_parser.add_argument(
        "--check-update",
        action=argparse.BooleanOptionalAction,
        default=None,
        help="check PyPI for a newer genOS release than this CLI package (default: on interactive terminals)",
    )
    profile_choice = update_parser.add_mutually_exclusive_group()
    profile_choice.add_argument(
        "--keep-profiles", action="store_true", help="keep locally modified shipped profile files; apply every other change"
    )
    profile_choice.add_argument(
        "--overwrite-profiles", action="store_true", help="reset locally modified shipped profile files to the bundled defaults"
    )
    commands.add_parser("doctor", add_help=False, help="validate the brain (doctor.py options such as --fix and --budget pass through)")
    commands.add_parser("install-agent", add_help=False, help="install Agency Agents (install_agent.py arguments pass through)")
    args, rest = parser.parse_known_args(argv)
    root = Path.cwd()
    try:
        if args.command == "doctor":
            return _doctor(root, rest)
        if args.command == "install-agent":
            return _install_agent(root, rest)
        if rest:
            parser.error(f"unrecognized arguments: {' '.join(rest)}")
        return _init(root, args) if args.command == "init" else _update(root, args)
    except GenosError as exc:
        print(f"genos: error: {exc}", file=sys.stderr)
        return 1
    except OSError as exc:
        print(f"genos: error: {exc}", file=sys.stderr)
        return 1
