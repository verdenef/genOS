"""Score a scratch repository after an M4.4 agent smoke step.

Usage: python tests/agent_smoke/check.py REPO --stage kickoff|shutdown|legacy
Prints one PASS/FAIL line per check; exits 0 only when all pass.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(REPO / "src"), str(REPO / "tests")]

import genos_fixtures as fx  # noqa: E402
from genos_cli.kernel import KERNEL, find_install, framework_version, load_script  # noqa: E402

OWNER_RE = re.compile(r"\(owner: [^@()]+@[^,()]+, since: \d{4}-\d{2}-\d{2}\)")


def checks(repo: Path, stage: str) -> list[tuple[bool, str]]:
    genos = find_install(repo)
    if genos is None:
        return [(False, f"no genOS install in {repo}")]
    brain = genos / "brain"
    doctor = load_script("doctor")
    issues = doctor.run(brain)
    results = [(not issues, f"doctor.py brain is healthy {issues or ''}".rstrip())]
    data = doctor.parse_progress((brain / "20_PROGRESS.yaml").read_bytes().decode("utf-8"))
    if stage == "kickoff":
        plan = data.get("active_plan")
        results.append((bool(plan) and ((repo / plan).is_file() or (genos / plan).is_file()), f"active_plan names an existing plan file: {plan}"))
        working = data.get("working_on") or []
        results.append((bool(working) and all(OWNER_RE.search(str(item)) for item in working), f"working_on entries carry owner and since: {working}"))
    elif stage == "shutdown":
        results.append((len(str(data.get("session_summary") or "")) >= 40, "session_summary is written"))
        results.append((bool(data.get("last_agent")) and bool(data.get("last_ide")), "last_agent and last_ide are set"))
        results.append((str(data.get("last_updated") or "") not in ("", "None"), "last_updated is set"))
        try:
            fx.recovery_facts(brain)
            results.append((True, "a cold start can recover milestone, criteria, and summary"))
        except AssertionError as exc:
            results.append((False, f"cold-start recovery: {exc}"))
        if fx.milestone_status(brain, "M1") == "done":
            results.append((data.get("working_on") == [] and data.get("active_plan") is None, "finished milestone cleared working_on and active_plan"))
        else:
            results.append((bool(data.get("working_on")) and bool(data.get("active_plan")), "paused milestone kept working_on and active_plan"))
    elif stage == "legacy":
        bundled = framework_version(KERNEL / "AGENTS.md")
        results.append((framework_version(genos / "AGENTS.md") == bundled, f"kernel upgraded to {bundled}"))
        notices = doctor.upgrade_notices(brain)
        results.append((not notices, f"no upgrade notices {notices or ''}".rstrip()))
        results.append((fx.VISION in (brain / "00_PROJECT.md").read_text(encoding="utf-8"), "brain history (Vision) preserved"))
        tracked = subprocess.run(["git", "ls-files", "--", f"{genos.name}/AGENTS.md", f"{genos.name}/guides/scripts/doctor.py"], cwd=repo, capture_output=True, text=True).stdout.split()
        results.append((len(tracked) == 2, "kernel files are tracked by git (committed or staged) for fresh clones"))
    else:
        raise SystemExit(f"unknown stage {stage}")
    return results


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("repo", type=Path)
    parser.add_argument("--stage", choices=("kickoff", "shutdown", "legacy"), required=True)
    args = parser.parse_args(argv)
    results = checks(args.repo.resolve(), args.stage)
    for ok, message in results:
        print(f"{'PASS' if ok else 'FAIL'}: {message}")
    return 0 if all(ok for ok, _ in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
