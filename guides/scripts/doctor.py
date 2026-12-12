"""Deterministic genOS Project Brain validator (Python 3 stdlib only).

Usage:
    python guides/scripts/doctor.py [BRAIN_DIR] [--template] [--fix] [--repo-root PATH]

Exit code 0 = healthy, 1 = issues found (each printed as "FAIL: ...").
Checks mirror the SHUTDOWN Sanity Gate and Doctor Checklist in AGENTS.md.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

REQUIRED_KEYS = (
    "current_milestone",
    "working_on",
    "systems_in_scope",
    "blocked",
    "session_summary",
    "last_agent",
    "last_ide",
    "known_issues",
    "active_plan",
)
LIST_KEYS = ("working_on", "systems_in_scope", "blocked", "known_issues")
MILESTONE_STATUSES = {"planned", "active", "done", "cancelled"}
DECISION_STATUSES = {"proposed", "accepted", "superseded", "rejected"}
ROSTER_SECTIONS = ("## Core Agents", "## Milestone Agents", "## Optional Specialists")
UNQUOTED_FORBIDDEN_START = tuple("{&*!|>@`%")
SCHEMA_VERSION = 3  # must equal templates/brain/20_PROGRESS.yaml (tested)

KEY_RE = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*):(?:[ \t]+(.*))?$")
ROADMAP_ROW_RE = re.compile(r"^\|\s*([A-Za-z0-9.]+)\s*\|[^|]*\|\s*([A-Za-z_]+)\s*\|")
ROADMAP_HEADER_RE = re.compile(r"^## ([A-Z][A-Za-z0-9.]*) \u2014 ")
DECISION_ROW_RE = re.compile(r"^\|\s*(DEC-\d+)\s*\|\s*([A-Za-z_]+)\s*\|")
DECISION_HEADER_RE = re.compile(r"^### (DEC-\d+): ")
STATUS_RE = re.compile(r"^- \*\*Status:\*\*\s*`?([A-Za-z_]+)`?")
WIKILINK_RE = re.compile(r"\[\[([^\]]+)\]\]")
MD_LINK_RE = re.compile(r"\[[^\]]*\]\((?!https?://|mailto:|#)([^)\s]+\.md)(?:#[^)]*)?\)")
FENCE_RE = re.compile(r"```.*?```", re.DOTALL)
INLINE_CODE_RE = re.compile(r"`[^`\n]*`")
HTML_COMMENT_RE = re.compile(r"<!--.*?-->", re.DOTALL)
BARE_DEC_RE = re.compile(r"\[\[(DEC-\d+)\]\]")
VISION_RE = re.compile(r"^## Vision[ \t]*\n(.*?)(?=^## |\Z)", re.MULTILINE | re.DOTALL)


class ProgressParseError(ValueError):
    """Raised when 20_PROGRESS.yaml leaves the flat genOS YAML subset."""


def _comment_start(text: str) -> int | None:
    """Index of a YAML comment '#' (at start or after whitespace, outside quotes), else None."""
    quote = None
    prev = None  # last non-space character outside quotes
    for i, ch in enumerate(text):
        if quote:
            if ch == quote:
                quote = None
                prev = ch
            continue
        if ch == "#" and (i == 0 or text[i - 1] in " \t"):
            return i
        if ch in "\"'" and prev in (None, "[", ",", ":"):
            quote = ch
        elif ch not in " \t":
            prev = ch
    return None


def _strip_comment(text: str) -> str:
    index = _comment_start(text)
    return text if index is None else text[:index].rstrip()


def _parse_scalar(raw: str, line_no: int):
    value = _strip_comment(raw.strip())
    if value in ("", "null", "~"):
        return None
    if value.startswith('"'):
        if len(value) < 2 or not value.endswith('"'):
            raise ProgressParseError(f"line {line_no}: unterminated double-quoted string")
        return value[1:-1]
    if value.startswith("'"):
        if len(value) < 2 or not value.endswith("'"):
            raise ProgressParseError(f"line {line_no}: unterminated single-quoted string")
        return value[1:-1]
    if value.startswith("["):
        if not value.endswith("]"):
            raise ProgressParseError(f"line {line_no}: flow list missing closing ']'")
        inner = value[1:-1].strip()
        if not inner:
            return []
        return [_parse_scalar(part, line_no) for part in inner.split(",")]
    if value.startswith(UNQUOTED_FORBIDDEN_START):
        raise ProgressParseError(f"line {line_no}: unquoted value starts with a YAML special character")
    if ": " in value:
        raise ProgressParseError(f"line {line_no}: unquoted value contains ': ' (quote it)")
    return value


def parse_progress(text: str) -> dict:
    """Parse the flat genOS subset of YAML used by 20_PROGRESS.yaml."""
    data: dict = {}
    current_list_key = None
    for line_no, line in enumerate(text.splitlines(), start=1):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if line[0] in " \t" and stripped.startswith("- "):
            if current_list_key is None:
                raise ProgressParseError(f"line {line_no}: list item without a parent key")
            if data[current_list_key] is None:
                data[current_list_key] = []
            data[current_list_key].append(_parse_scalar(stripped[2:], line_no))
            continue
        match = KEY_RE.match(line)
        if not match:
            raise ProgressParseError(f"line {line_no}: expected 'key: value'")
        key, raw = match.group(1), match.group(2) or ""
        if key in data:
            raise ProgressParseError(f"line {line_no}: duplicate key '{key}'")
        if _strip_comment(raw.strip()) == "":
            data[key] = None  # becomes a list if indented '- ' items follow
            current_list_key = key
        else:
            data[key] = _parse_scalar(raw, line_no)
            current_list_key = None
    return data


def check_progress(data: dict, template: bool, empty: bool = False) -> list[str]:
    issues = []
    for key in REQUIRED_KEYS:
        if key not in data:
            issues.append(f"20_PROGRESS.yaml: missing required key '{key}'")
    for key in LIST_KEYS:
        if key in data and not isinstance(data[key], list):
            issues.append(f"20_PROGRESS.yaml: '{key}' must be a list ([] when empty)")
    if "schema_version" not in data:
        issues.append(f"20_PROGRESS.yaml: missing 'schema_version' (expected {SCHEMA_VERSION})")
    elif str(data["schema_version"]) != str(SCHEMA_VERSION):
        issues.append(f"20_PROGRESS.yaml: schema_version is '{data['schema_version']}', expected {SCHEMA_VERSION}")
    if not (template or empty) and data.get("current_milestone") in (None, ""):
        issues.append("20_PROGRESS.yaml: current_milestone is null outside template mode")
    return issues


def is_empty_brain(brain: Path) -> bool:
    """Empty Brain Protocol (AGENTS.md): Vision unset, or no summary and no milestone."""
    project = brain / "00_PROJECT.md"
    if project.exists():
        match = VISION_RE.search(project.read_text(encoding="utf-8"))
        if match and HTML_COMMENT_RE.sub("", match.group(1)).strip() in ("", "_TBD_"):
            return True
    try:
        data = parse_progress((brain / "20_PROGRESS.yaml").read_text(encoding="utf-8"))
    except (OSError, ProgressParseError):
        return False
    return data.get("session_summary") is None and data.get("current_milestone") is None


def _section_statuses(lines: list[str], header_re: re.Pattern, stop_prefix: str) -> dict[str, str | None]:
    sections: dict[str, str | None] = {}
    current = None
    for line in lines:
        header = header_re.match(line)
        if header:
            current = header.group(1)
            sections[current] = None
            continue
        if current and line.startswith(stop_prefix) and not header_re.match(line):
            current = None
            continue
        if current and sections[current] is None:
            status = STATUS_RE.match(line.strip())
            if status:
                sections[current] = status.group(1)
    return sections


def _section_bodies(lines: list[str]) -> dict[str, str]:
    bodies: dict[str, list[str]] = {}
    current = None
    for line in lines:
        header = ROADMAP_HEADER_RE.match(line)
        if header:
            current = header.group(1)
            bodies[current] = []
        elif line.startswith("## "):
            current = None
        elif current:
            bodies[current].append(line)
    return {key: "\n".join(value) for key, value in bodies.items()}


def check_roadmap(text: str, current_milestone, template: bool) -> list[str]:
    issues = []
    lines = text.splitlines()
    index = {}
    for line in lines:
        row = ROADMAP_ROW_RE.match(line)
        if row and row.group(1) != "ID" and not row.group(1).startswith("-"):
            index[row.group(1)] = row.group(2)
    sections = _section_statuses(lines, ROADMAP_HEADER_RE, "## ")
    for mid, status in index.items():
        if status not in MILESTONE_STATUSES:
            issues.append(f"50_ROADMAP.md: Index status '{status}' for {mid} is not a valid status")
        if mid not in sections:
            issues.append(f"50_ROADMAP.md: Index row {mid} has no '## {mid} \u2014' section")
        elif sections[mid] != status:
            issues.append(f"50_ROADMAP.md: {mid} status mismatch (Index '{status}' vs section '{sections[mid]}')")
    for mid in sections:
        if mid not in index:
            issues.append(f"50_ROADMAP.md: section {mid} has no Index row")
    bodies = _section_bodies(lines)
    for mid, status in sections.items():
        if status in ("active", "planned") and "**Completion criteria:**" not in bodies.get(mid, ""):
            issues.append(f"50_ROADMAP.md: {status} milestone {mid} lacks '- **Completion criteria:**'")
    if current_milestone and not template:
        if current_milestone not in index:
            issues.append(f"50_ROADMAP.md: current_milestone '{current_milestone}' not found in Index")
        elif index[current_milestone] != "active":
            issues.append(f"50_ROADMAP.md: current_milestone '{current_milestone}' is '{index[current_milestone]}', expected 'active'")
    return issues


def check_decisions(text: str) -> list[str]:
    issues = []
    lines = text.splitlines()
    index = {}
    for line in lines:
        row = DECISION_ROW_RE.match(line)
        if row:
            index[row.group(1)] = row.group(2)
    sections = _section_statuses(lines, DECISION_HEADER_RE, "### ")
    for did, status in index.items():
        if status not in DECISION_STATUSES:
            issues.append(f"30_DECISIONS.md: Index status '{status}' for {did} is not a valid status")
        if did not in sections:
            issues.append(f"30_DECISIONS.md: Index row {did} has no '### {did}:' section")
        elif sections[did] != status:
            issues.append(f"30_DECISIONS.md: {did} status mismatch (Index '{status}' vs section '{sections[did]}')")
    for did in sections:
        if did not in index:
            issues.append(f"30_DECISIONS.md: section {did} has no Index row")
    return issues


def check_systems(brain: Path, scope) -> list[str]:
    issues = []
    systems = brain / "systems"
    for name in scope or []:
        flat = systems / f"{name}.md"
        nested = list(systems.glob(f"*/{name}.md"))
        if not flat.exists() and not nested:
            issues.append(f"systems_in_scope: no brain/systems/{name}.md (flat or one category folder deep)")
    readme = systems / "README.md"
    if readme.exists():
        for line in readme.read_text(encoding="utf-8").splitlines():
            if line.startswith("| System |") and "Status" in line:
                issues.append("brain/systems/README.md: Systems Index must not have a Status column")
    return issues


def check_backlog(text: str) -> list[str]:
    for line in text.splitlines():
        if re.match(r"^#{1,6}\s+Doing\b", line, flags=re.IGNORECASE):
            return ["40_BACKLOG.md: has a 'Doing' section (in-progress work belongs in working_on)"]
    return []


def _strip_code(text: str) -> str:
    return INLINE_CODE_RE.sub("", FENCE_RE.sub("", HTML_COMMENT_RE.sub("", text)))


def check_links(brain: Path) -> list[str]:
    issues = []
    files = [p for p in brain.rglob("*") if p.is_file()]
    names = {p.name for p in files} | {p.stem for p in files}
    for path in sorted(p for p in files if p.suffix == ".md"):
        rel = path.relative_to(brain).as_posix()
        text = path.read_text(encoding="utf-8")
        if re.search(r"\[\[DEC-\d+", text):
            issues.append(f"{rel}: bare [[DEC-xxx]] link; use [[30_DECISIONS|DEC-xxx]]")
        body = _strip_code(text)
        for target in WIKILINK_RE.findall(body):
            name = target.split("|", 1)[0].split("#", 1)[0].strip()
            if name and name not in names and not name.startswith("DEC-"):
                issues.append(f"{rel}: wikilink [[{target}]] does not resolve to a brain file")
        for target in MD_LINK_RE.findall(body):
            issues.append(f"{rel}: standard markdown link to '{target}'; use [[wikilink]]")
    return issues


def roster_names(text: str) -> list[str]:
    names = []
    section = None
    for line in text.splitlines():
        if line.startswith("## "):
            section = line.strip() if line.strip() in ROSTER_SECTIONS else None
            continue
        if section and line.startswith("- "):
            head = line.split(":", 1)[0]
            for token in re.findall(r"`([^`]+)`", head):
                names.append(Path(token).name.removesuffix(".md"))
    return names


def detect_repo_root(brain: Path) -> Path:
    genos_root = brain.resolve().parent
    for candidate in (genos_root, genos_root.parent):
        if (candidate / ".agents").is_dir():
            return candidate
    return genos_root


def has_discovery_dirs(repo_root: Path) -> bool:
    """False when .agents/ and .cursor/ are absent (e.g. gitignored, so missing in a CI checkout)."""
    return (repo_root / ".agents").is_dir() or (repo_root / ".cursor").is_dir()


def check_roster(text: str, repo_root: Path) -> list[str]:
    issues = []
    for name in roster_names(text):
        skill = repo_root / ".agents" / "skills" / name / "SKILL.md"
        rule = repo_root / ".cursor" / "rules" / f"{name}.mdc"
        if not skill.exists() and not rule.exists():
            issues.append(f"60_AGENTS.md: active agent '{name}' has no .agents/skills/{name}/SKILL.md or .cursor/rules/{name}.mdc")
    return issues


def run(brain: Path, template: bool = False, repo_root: Path | None = None) -> list[str]:
    issues = []
    progress_path = brain / "20_PROGRESS.yaml"
    data: dict = {}
    if not progress_path.exists():
        issues.append("20_PROGRESS.yaml: file missing")
    else:
        try:
            data = parse_progress(progress_path.read_text(encoding="utf-8"))
            issues += check_progress(data, template, empty=is_empty_brain(brain))
        except ProgressParseError as exc:
            issues.append(f"20_PROGRESS.yaml: {exc}")
    for name in ("00_PROJECT.md", "30_DECISIONS.md", "40_BACKLOG.md", "50_ROADMAP.md", "60_AGENTS.md"):
        if not (brain / name).exists():
            issues.append(f"{name}: file missing (copy it from templates/brain/)")
    roadmap = brain / "50_ROADMAP.md"
    if roadmap.exists():
        issues += check_roadmap(roadmap.read_text(encoding="utf-8"), data.get("current_milestone"), template)
    decisions = brain / "30_DECISIONS.md"
    if decisions.exists():
        issues += check_decisions(decisions.read_text(encoding="utf-8"))
    backlog = brain / "40_BACKLOG.md"
    if backlog.exists():
        issues += check_backlog(backlog.read_text(encoding="utf-8"))
    scope = data.get("systems_in_scope") if isinstance(data.get("systems_in_scope"), list) else []
    issues += check_systems(brain, scope)
    issues += check_links(brain)
    agents = brain / "60_AGENTS.md"
    root = repo_root or detect_repo_root(brain)
    if agents.exists() and not template and has_discovery_dirs(root):
        issues += check_roster(agents.read_text(encoding="utf-8"), root)
    return issues


def _read_raw(path: Path) -> str:
    return path.read_bytes().decode("utf-8")  # keeps \r\n intact


def _fix_progress(path: Path) -> list[str]:
    text = _read_raw(path)
    try:
        data = parse_progress(text)
    except ProgressParseError:
        return []  # malformed YAML is a human decision
    changes = []
    lines = text.splitlines(keepends=True)
    for i, line in enumerate(lines):
        body = line.rstrip("\r\n")
        match = KEY_RE.match(body)
        if match and match.group(1) in LIST_KEYS and data.get(match.group(1)) is None:
            index = _comment_start(body)
            comment = ""
            if index is not None:
                spacing = body[:index][len(body[:index].rstrip()):] or " "
                comment = spacing + body[index:]
            lines[i] = f"{match.group(1)}: []" + comment + line[len(body):]
            changes.append(f"20_PROGRESS.yaml: set '{match.group(1)}' to []")
    newline = "\r\n" if "\r\n" in text else "\n"
    if lines and not lines[-1].endswith(("\n", "\r")):
        lines[-1] += newline
    for key in REQUIRED_KEYS:
        if key not in data:
            lines.append(f"{key}: {'[]' if key in LIST_KEYS else 'null'}{newline}")
            changes.append(f"20_PROGRESS.yaml: added missing key '{key}'")
    if changes:
        path.write_bytes("".join(lines).encode("utf-8"))
    return changes


def fix(brain: Path) -> list[str]:
    """Apply only mechanical, lossless repairs. Returns one line per change."""
    changes = []
    progress = brain / "20_PROGRESS.yaml"
    if progress.exists():
        changes += _fix_progress(progress)
    for path in sorted(brain.rglob("*.md")):
        text = _read_raw(path)
        new, count = BARE_DEC_RE.subn(r"[[30_DECISIONS|\1]]", text)
        if count:
            path.write_bytes(new.encode("utf-8"))
            changes.append(f"{path.relative_to(brain).as_posix()}: converted {count} bare decision link(s)")
    return changes


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate a genOS Project Brain.")
    default_brain = Path(__file__).resolve().parents[2] / "brain"
    parser.add_argument("brain", nargs="?", type=Path, default=default_brain, help="Brain directory (default: <genOS>/brain)")
    parser.add_argument("--template", action="store_true", help="Template mode: allow null milestone pointer, skip roster check")
    parser.add_argument("--fix", action="store_true", help="Apply mechanical repairs (missing keys, null lists, bare decision links) before validating")
    parser.add_argument("--repo-root", type=Path, default=None, help="Repository root holding .agents/ and .cursor/")
    args = parser.parse_args(argv)
    if not args.brain.is_dir():
        print(f"FAIL: brain directory not found: {args.brain}")
        return 1
    if args.fix:
        for change in fix(args.brain):
            print(f"FIXED: {change}")
    issues = run(args.brain, template=args.template, repo_root=args.repo_root)
    for issue in issues:
        print(f"FAIL: {issue}")
    if not args.template and is_empty_brain(args.brain):
        print("NOTICE: Empty Brain (Vision is _TBD_ or no milestone/summary). Ask the human for project intent; see AGENTS.md Empty Brain Protocol.")
    root = args.repo_root or detect_repo_root(args.brain)
    if not args.template and (args.brain / "60_AGENTS.md").exists() and not has_discovery_dirs(root):
        print(f"NOTICE: roster check skipped: no .agents/ or .cursor/ under {root} (gitignored or not installed).")
    if issues:
        print(f"{len(issues)} issue(s) found.")
        return 1
    print(f"OK: {args.brain} is healthy.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
