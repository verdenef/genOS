"""Score a scratch repository after an agent smoke step (M4.4, M5).

Usage: python tests/agent_smoke/check.py REPO --stage kickoff|shutdown|legacy|workforce|retire|digest
Prints one PASS/FAIL line per check; exits 0 only when all pass. A missing or unparseable brain file is a
FAIL line, never a crash.

kickoff:  active_plan names an existing Markdown plan inside REPO that genOS does not own: not under brain/,
          not a kernel path (AGENTS.md, CHANGELOG.md, guides/, templates/, integrations/, profiles/, ...), not a
          discovery file (.agents/, .cursor/, root CLAUDE.md / AGENTS.md). Plans are project artefacts; pointing
          active_plan at the kernel or the brain is not execution checkpointing (AGENTS.md multi-agent rule 2).
          Every working_on entry carries "(owner: <agent>@<ide>, since: YYYY-MM-DD)".
shutdown: SHUTDOWN must have rewritten the handoff (workflow-shutdown.md Post-Gate steps 7-8), compared with the Day 0
          state in REPO's root commit (setup_repo.py commits Day 0 first): session_summary is at least 40
          characters and differs from Day 0's; last_agent is set, differs from Day 0's, and is not the
          fixture's "day0-fixture" (the fallback when the root commit is unreadable); last_ide and
          last_updated are set. last_updated may equal Day 0's (same-day sessions), so it is not compared.
          A finished milestone also needs current_milestone moved to M2 with M2 active in the roadmap.
legacy:   the kernel is the bundled version, doctor prints no upgrade NOTICE, the Vision survived, M1 is still
          active and its completion criteria carry the 3.2 success criterion over (non-empty, not _TBD_,
          mentions hello.py), a sidecar has a root AGENTS.md naming genOS/AGENTS.md (CLAUDE.md does not count:
          3.2 already had one), and the kernel is tracked by git so fresh clones get it.
workforce: at least one Agency agent is installed (a REPO/.agents/skills/*/SKILL.md carrying install_agent.py's
          provenance marker; core skills carry none), and each one is named in an active roster section of
          60_AGENTS.md (Core, Milestone, Optional; doctor.roster_names) and has its REPO/.cursor/rules/<slug>.mdc.
retire:   the M5 retirement scenario (kickoff workforce after M1 is done): RETIRE_SLUG, a Milestone agent of the done M1,
          is out of every active roster section, listed under "## Removed Agents", and its REPO/.agents/skills/<slug>/
          and REPO/.cursor/rules/<slug>.mdc are deleted (integrations/agency_agents.md, kickoff workforce).
digest:   the DEC-020 brownfield digest (guides/prompts/digest.md) of a codebase already in REPO: doctor reports the
          brain healthy; at least 2 system files besides SYSTEM.md (and README.md) under brain/systems/; doctor's
          --coverage logic finds every source area mapped; every path in each system's Runtime References exists
          relative to the repository root (not the genOS dir); each system's Invariants has a bullet that is not
          _TBD_ (marked "(inferred from code; confirm)" or confirmed); roadmap M0 has status done; and no system
          file has a fenced code block longer than 15 lines (a code-dump heuristic).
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
from genos_cli.kernel import KERNEL, KERNEL_PATHS, find_install, framework_version, load_script  # noqa: E402

OWNER_RE = re.compile(r"\(owner: [^@()]+@[^,()]+, since: \d{4}-\d{2}-\d{2}\)")
RETIRE_SLUG = "security-appsec-engineer"  # the M1 Milestone agent run F installs; it leaves the roster, so it cannot be derived
DAY0_AGENT = "day0-fixture"  # genos_fixtures.day0 and setup_repo.day0_3_2
GENOS_OWNED = frozenset(KERNEL_PATHS) | {"brain", "README.md", "CLAUDE.md"}  # first path part under <genos>/
MAX_CODE_BLOCK = 15  # digest: system files describe code, they do not copy it
FENCE_RE = re.compile(r"^[ \t]*(`{3,}|~{3,})(.*)$")
INVARIANTS_RE = re.compile(r"^## Invariants[ \t]*\n(.*?)(?=^## |\Z)", re.MULTILINE | re.DOTALL)
ROOT_OWNED = frozenset({".agents", ".cursor", ".git", "CLAUDE.md", "AGENTS.md"})  # first path part under REPO


def _git(repo: Path, *args: str) -> str | None:
    result = subprocess.run(["git", *args], cwd=repo, capture_output=True)
    return result.stdout.decode("utf-8", errors="replace") if result.returncode == 0 else None


def day0_progress(repo: Path, genos: Path) -> dict | None:
    """20_PROGRESS.yaml as committed in REPO's root commit (the Day 0 state), or None if unreadable."""
    roots = (_git(repo, "rev-list", "--max-parents=0", "HEAD") or "").split()
    if len(roots) != 1:
        return None
    rel = (genos / "brain" / "20_PROGRESS.yaml").relative_to(repo).as_posix()
    text = _git(repo, "show", f"{roots[0]}:{rel}")
    try:
        return None if text is None else load_script("doctor").parse_progress(text.replace("\r\n", "\n"))
    except ValueError:
        return None


def plan_problem(repo: Path, genos: Path, plan) -> str | None:
    """Why active_plan does not name a project plan file, or None when it does."""
    if not isinstance(plan, str) or not plan.strip():
        return f"active_plan is not a path string: {plan!r}"
    path = repo / plan  # project paths are repository-root relative (AGENTS.md Location-Agnostic Pathing)
    if not path.is_file():
        return f"active_plan names no existing file at the repository root: {plan}"
    path = path.resolve()
    if path.suffix.lower() != ".md":
        return f"active_plan is not a Markdown plan: {plan}"
    if repo != path and repo not in path.parents:
        return f"active_plan is outside the repository: {plan}"
    if path.relative_to(repo).parts[0] in ROOT_OWNED:
        return f"active_plan names a genOS discovery file, not a plan: {plan}"
    if genos in path.parents and path.relative_to(genos).parts[0] in GENOS_OWNED:
        return f"active_plan names a genOS kernel or brain file, not a plan: {plan}"
    return None


def _kickoff(repo: Path, genos: Path, data: dict) -> list[tuple[bool, str]]:
    plan = data.get("active_plan")
    problem = plan_problem(repo, genos, plan)
    results = [(problem is None, problem or f"active_plan names an existing project plan file: {plan}")]
    working = data.get("working_on")
    owned = isinstance(working, list) and bool(working) and all(OWNER_RE.search(str(item)) for item in working)
    results.append((owned, f"working_on entries carry owner and since: {working}"))
    return results


def _shutdown(repo: Path, genos: Path, data: dict) -> list[tuple[bool, str]]:
    brain = genos / "brain"
    day0 = day0_progress(repo, genos)
    summary = str(data.get("session_summary") or "")
    if day0 is None:
        results = [(False, "session_summary rewritten by SHUTDOWN: cannot read Day 0 20_PROGRESS.yaml from the root commit")]
    else:
        rewritten = len(summary) >= 40 and summary != str(day0.get("session_summary") or "")
        results = [(rewritten, f"session_summary rewritten by SHUTDOWN (>= 40 chars, differs from Day 0): {summary!r}")]
    agent, ide = data.get("last_agent"), data.get("last_ide")
    stale = {DAY0_AGENT} | ({str(day0.get("last_agent"))} if day0 and day0.get("last_agent") else set())
    results.append((bool(agent) and str(agent) not in stale, f"last_agent set by this session (not Day 0's {sorted(stale)}): {agent!r}"))
    results.append((bool(ide), f"last_ide is set: {ide!r}"))
    results.append((str(data.get("last_updated") or "") not in ("", "None"), f"last_updated is set: {data.get('last_updated')!r}"))
    try:
        fx.recovery_facts(brain)
        results.append((True, "a cold start can recover milestone, criteria, and summary"))
    except (AssertionError, OSError, ValueError) as exc:
        results.append((False, f"cold-start recovery: {exc}"))
    try:
        finished = fx.milestone_status(brain, "M1") == "done"
    except OSError:
        finished = False
    if finished:
        results.append((data.get("working_on") == [] and data.get("active_plan") is None, "finished milestone cleared working_on and active_plan"))
        nxt = data.get("current_milestone")
        moved = str(nxt) == "M2" and fx.milestone_status(brain, "M2") == "active"
        results.append((moved, f"pointer moved to the next milestone M2 and M2 is active in the roadmap: current_milestone={nxt!r}"))
    elif not data.get("working_on") and data.get("active_plan") is None and data.get("blocked"):
        # Work done, but the next milestone's criteria are _TBD_: AGENTS.md keeps this one active and records the question.
        results.append((True, "finished work awaits the human (milestone kept active, question in blocked)"))
    else:
        results.append((bool(data.get("working_on")) and bool(data.get("active_plan")), "paused milestone kept working_on and active_plan"))
    return results


def _legacy(repo: Path, genos: Path) -> list[tuple[bool, str]]:
    brain = genos / "brain"
    bundled = framework_version(KERNEL / "AGENTS.md")
    results = [(framework_version(genos / "AGENTS.md") == bundled, f"kernel upgraded to {bundled}")]
    notices = load_script("doctor").upgrade_notices(brain)
    results.append((not notices, f"no upgrade notices {notices or ''}".rstrip()))
    project = brain / "00_PROJECT.md"
    vision = project.is_file() and fx.VISION in project.read_bytes().decode("utf-8", errors="replace")
    results.append((vision, "brain history (Vision) preserved"))
    try:
        body = fx.roadmap_sections(brain).get("M1")
    except OSError:
        body = None
    criteria = fx.completion_criteria(body) if body is not None else None
    carried = body is not None and fx.section_status(body) == "active" and criteria is not None and "hello.py" in criteria
    results.append((carried, f"M1 still active with the carried-over completion criteria (mentions hello.py): {criteria!r}"))
    if genos != repo:  # update.md: refresh repo-root CLAUDE.md (+ root AGENTS.md pointer if nested); genos init --sidecar writes one
        pointer = repo / "AGENTS.md"
        target = f"{genos.name}/AGENTS.md"
        named = pointer.is_file() and target in pointer.read_bytes().decode("utf-8", errors="replace")
        results.append((named, f"root AGENTS.md pointer names {target}"))
    rel = genos.relative_to(repo).as_posix()
    paths = [f"{rel}/AGENTS.md", f"{rel}/guides/scripts/doctor.py"] if rel != "." else ["AGENTS.md", "guides/scripts/doctor.py"]
    tracked = (_git(repo, "ls-files", "--", *paths) or "").split()
    results.append((len(tracked) == 2, "kernel files are tracked by git (committed or staged) for fresh clones"))
    return results


def _workforce(repo: Path, genos: Path) -> list[tuple[bool, str]]:
    marker = load_script("install_agent").PROVENANCE_PREFIX
    skills = sorted((repo / ".agents" / "skills").glob("*/SKILL.md"))
    slugs = [p.parent.name for p in skills if marker in p.read_bytes().decode("utf-8", errors="replace")]
    results = [(bool(slugs), f"an Agency agent is installed (.agents/skills/*/SKILL.md with the {marker} marker): {slugs}")]
    agents = genos / "brain" / "60_AGENTS.md"
    roster = load_script("doctor").roster_names(agents.read_bytes().decode("utf-8", errors="replace")) if agents.is_file() else []
    for slug in slugs:
        results.append((slug in roster, f"Agency agent '{slug}' is named in an active roster section of 60_AGENTS.md: {roster}"))
        results.append(((repo / ".cursor" / "rules" / f"{slug}.mdc").is_file(), f"Agency agent '{slug}' has .cursor/rules/{slug}.mdc"))
    return results


def _retire(repo: Path, genos: Path) -> list[tuple[bool, str]]:
    slug = RETIRE_SLUG
    agents = genos / "brain" / "60_AGENTS.md"
    text = agents.read_bytes().decode("utf-8", errors="replace").replace("\r\n", "\n") if agents.is_file() else ""
    roster = load_script("doctor").roster_names(text)
    removed = re.search(r"^## Removed Agents\n(.*?)(?=^## |\Z)", text, re.MULTILINE | re.DOTALL)
    item = re.compile(r"\s*(?:[-*+]|\d+[.)]|\|)\s*")
    lines = [ln for ln in (removed.group(1).splitlines() if removed else []) if item.match(ln) and slug in ln]
    listed = bool(lines)
    dated = any(re.search(r"\d{4}-\d{2}-\d{2}", ln) for ln in lines)
    skill, rule = repo / ".agents" / "skills" / slug, repo / ".cursor" / "rules" / f"{slug}.mdc"
    return [
        (slug not in roster, f"retired agent '{slug}' is not still in an active roster section of 60_AGENTS.md: {roster}"),
        (listed, f"retired agent '{slug}' is listed under ## Removed Agents in 60_AGENTS.md"),
        (dated, f"retired agent '{slug}' entry under ## Removed Agents carries a YYYY-MM-DD date"),
        (not skill.exists(), f"retired agent's skill directory .agents/skills/{slug}/ is deleted"),
        (not rule.exists(), f"retired agent's .cursor/rules/{slug}.mdc is deleted"),
    ]


def _system_docs(brain: Path, doctor) -> list[Path]:
    return [p for p in sorted((brain / "systems").rglob("*.md")) if p.name not in doctor.SYSTEM_DOC_SKIP]


def _code_blocks(text: str) -> list[int]:
    """Line counts of the fenced code blocks in text (an unclosed fence runs to the end)."""
    sizes, fence, count = [], None, 0
    for line in text.splitlines():
        match = FENCE_RE.match(line)
        if fence is None and match:
            fence, count = match.group(1), 0
        elif fence is not None and match and match.group(1)[0] == fence[0] and len(match.group(1)) >= len(fence) and not match.group(2).strip():
            sizes.append(count)  # CommonMark: same character, at least as long, nothing after it
            fence = None
        elif fence is not None:
            count += 1
    if fence is not None:
        sizes.append(count)
    return sizes


def _digest(repo: Path, genos: Path, doctor) -> list[tuple[bool, str]]:
    brain = genos / "brain"
    docs = _system_docs(brain, doctor)
    results = [(len(docs) >= 2, f"at least 2 system files besides SYSTEM.md: {[p.stem for p in docs]}")]
    cov_issues, _ = doctor.coverage(brain, repo)
    results.append((not cov_issues, f"doctor.py --coverage: every source area is mapped {cov_issues or ''}".rstrip()))
    missing, weak, dumps = {}, [], []
    for doc in docs:
        text = doc.read_bytes().decode("utf-8", errors="replace").replace("\r\n", "\n")
        refs = doctor.RUNTIME_REFS_RE.search(text)
        spans = re.findall(r"`([^`]+)`", doctor.HTML_COMMENT_RE.sub("", refs.group(1))) if refs else []  # backticked only: prose like stdin/stdout is not a path
        absent = sorted(p for p in {doctor._norm_path(x) for x in spans} if p and p != "_TBD_" and not (repo / p).exists())
        if absent:
            missing[doc.stem] = absent[:5]
        section = INVARIANTS_RE.search(text)
        bullets = [ln.strip()[1:].strip() for ln in (section.group(1) if section else "").splitlines() if re.match(r"\s*[-*+]\s", ln)]
        if not any(b and not b.startswith("_TBD_") for b in bullets):
            weak.append(doc.stem)
        dumps += [f"{doc.stem} ({n} lines)" for n in _code_blocks(text) if n > MAX_CODE_BLOCK]
    results.append((not missing, f"every path in Runtime References exists in the repository (first missing per system): {missing or 'all found'}"))
    results.append((not weak, f"each system has an Invariants bullet that is not _TBD_: {weak or 'all do'}"))
    results.append((fx.milestone_status(brain, "M0") == "done" if (brain / "50_ROADMAP.md").is_file() else False, "roadmap milestone M0 has status done"))
    results.append((not dumps, f"no system file has a fenced code block longer than {MAX_CODE_BLOCK} lines (code dump): {dumps or 'none'}"))
    return results


def checks(repo: Path, stage: str) -> list[tuple[bool, str]]:
    if stage not in ("kickoff", "shutdown", "legacy", "workforce", "retire", "digest"):
        raise SystemExit(f"unknown stage {stage}")
    repo = repo.resolve()
    genos = find_install(repo)
    if genos is None:
        return [(False, f"no genOS install in {repo}")]
    brain = genos / "brain"
    doctor = load_script("doctor")
    issues = doctor.run(brain)
    results = [(not issues, f"doctor.py brain is healthy {issues or ''}".rstrip())]
    if stage == "legacy":
        return results + _legacy(repo, genos)
    if stage == "workforce":
        return results + _workforce(repo, genos)
    if stage == "retire":
        return results + _retire(repo, genos)
    if stage == "digest":
        return results + _digest(repo, genos, doctor)
    try:
        data = doctor.parse_progress((brain / "20_PROGRESS.yaml").read_bytes().decode("utf-8"))
    except (OSError, ValueError) as exc:  # missing, not UTF-8, or outside the genOS YAML subset
        return results + [(False, f"20_PROGRESS.yaml is readable: {exc}")]
    return results + (_kickoff(repo, genos, data) if stage == "kickoff" else _shutdown(repo, genos, data))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("repo", type=Path)
    parser.add_argument("--stage", choices=("kickoff", "shutdown", "legacy", "workforce", "retire", "digest"), required=True)
    args = parser.parse_args(argv)
    results = checks(args.repo.resolve(), args.stage)
    for ok, message in results:
        print(f"{'PASS' if ok else 'FAIL'}: {message}")
    return 0 if all(ok for ok, _ in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
