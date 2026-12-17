"""Deterministic genOS Project Brain validator (Python 3 stdlib only).

Usage:
    python guides/scripts/doctor.py [BRAIN_DIR] [--template] [--fix] [--repo-root PATH] [--budget [BYTES]] [--coverage] [--scope [REV]] [--branch NAME]

Exit code 0 = Brain structural validation passed (plus optional budget/coverage/scope checks), 1 = issues found (each printed as "FAIL: ...").
Canonical structural checklist home: guides/prompts/doctor.md (referenced by guides/prompts/workflow-shutdown.md).
"""

from __future__ import annotations

import argparse
import collections
import contextlib
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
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
BOOT_BUDGET = 32 * 1024  # LF-normalized bytes of BOOT overhead, systems_in_scope files excluded (DEC-015)

CODE_EXTENSIONS = frozenset(
    ".py .js .jsx .ts .tsx .go .rs .java .kt .cs .cpp .c .h .hpp .rb .php .swift .m .scala .ex .exs .lua .gd .dart .vue .svelte .sql .sh".split()
)
GENOS_CODE_DIR = "guides/scripts"  # the only code genOS ships into a root-layout install
COVERAGE_SKIP_DIRS = frozenset({"__pycache__", "node_modules"})
SYSTEM_DOC_SKIP = {"SYSTEM.md", "README.md"}
RUNTIME_REFS_RE = re.compile(r"^## Runtime References[ \t]*\n(.*?)(?=^## |\Z)", re.MULTILINE | re.DOTALL)
EXCLUDED_PATHS_RE = re.compile(r"^## Excluded Paths[ \t]*\n(.*?)(?=^## |\Z)", re.MULTILINE | re.DOTALL)

KEY_RE = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*):(?:[ \t]+(.*))?$")
ROADMAP_ROW_RE = re.compile(r"^\|\s*([A-Za-z0-9.]+)\s*\|[^|]*\|\s*([A-Za-z_]+)\s*\|")
ROADMAP_HEADER_RE = re.compile(r"^## ([A-Z][A-Za-z0-9.]*) \u2014 ")
DECISION_ROW_RE = re.compile(r"^\|\s*(DEC-\d+)\s*\|\s*([A-Za-z_]+)\s*\|")
DECISION_HEADER_RE = re.compile(r"^### (DEC-\d+): ")
TASK_ITEM_RE = re.compile(r"^[-*+] (?:\[[ xX]\] )?\[(TASK-\d+)\]")  # top-level items only: nested bullets may mention a task
STATUS_RE = re.compile(r"^- \*\*Status:\*\*\s*`?([A-Za-z_]+)`?")
WIKILINK_RE = re.compile(r"\[\[([^\]]+)\]\]")
MD_LINK_RE = re.compile(r"\[[^\]]*\]\((?!https?://|mailto:|#)([^)\s]+\.md)(?:#[^)]*)?\)")
FENCE_RE = re.compile(r"```.*?```", re.DOTALL)
INLINE_CODE_RE = re.compile(r"`[^`\n]*`")
HTML_COMMENT_RE = re.compile(r"<!--.*?-->", re.DOTALL)
# Text an ID check must ignore: fenced blocks, inline code and comments. An unclosed block hides the rest (pass when unsure).
IGNORED_TEXT_RE = re.compile(
    r"^[ \t>]*(?:(?:[-*+]|\d+[.)])[ \t]+)?(`{3,}|~{3,})[^`\n]*\n.*?(?:^[ \t>]*\1[`~]*[ \t]*$|\Z)|`[^`\n]*`|<!--.*?(?:-->|\Z)",
    re.MULTILINE | re.DOTALL,
)
DUPLICATE_ADVICE = "IDs must be unique, so delete the stale copy or renumber the entry that has not been merged yet"
BARE_DEC_RE = re.compile(r"\[\[(DEC-\d+)\]\]")
VISION_RE = re.compile(r"^## Vision[ \t]*\n(.*?)(?=^## |\Z)", re.MULTILINE | re.DOTALL)
ROADMAP_PARENT_RE = re.compile(r"^\|\s*([A-Za-z0-9.]+)\s*\|\s*([^|]*?)\s*\|")
PROPOSED_RE = re.compile(r"^- \*\*Status:\*\*\s*`?proposed\b", re.MULTILINE)
KERNEL_HEADING = "# genOS Kernel"
VERSION_RE = re.compile(r"^> \*\*Framework Version:\*\*\s*([0-9]+(?:\.[0-9]+)*)", re.MULTILINE)
DOTTED_VERSION_RE = re.compile(r"^[0-9]+(?:\.[0-9]+)*$")
LEGACY_VERSION = "3.1 or older"
PYPI_JSON_URL = "https://pypi.org/pypi/genos-cli/json"
UPDATE_CACHE_TTL = 86400
UPDATE_TIMEOUT_SECONDS = 1.5
_FALSY_ENV = {"", "0", "false", "no"}
# Kernel files a sidecar commits (DEC-014 allowlist); an older (3.x) updater that stopped early leaves some out (DEC-017).
# templates/ is git-ignored in sidecars, so a fresh clone lacks it and it is deliberately not a marker.
UPGRADE_MARKERS = (
    "CHANGELOG.md",
    "guides/prompts/update.md",
    "guides/prompts/doctor.md",
    "guides/prompts/digest.md",
    "guides/prompts/workflow-team.md",
    "guides/scripts/hook.py",
    "integrations/agency_agents.md",
)
INDEX_HEADING_RE = re.compile(r"^## Index[ \t]*\r?$", re.MULTILINE)
H2_RE = re.compile(r"^## ", re.MULTILINE)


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


def current_branch(path: Path) -> str:
    """Checked-out branch of the repository holding path; '' when detached (CI, rebase) or outside Git."""
    try:
        ref = _git_out(path, "symbolic-ref", "-q", "HEAD").decode("utf-8", "replace").strip()
    except (OSError, subprocess.CalledProcessError):
        return ""
    return ref[len("refs/heads/"):] if ref.startswith("refs/heads/") else ""  # --short would print heads/x when a tag is also named x


def progress_files(brain: Path) -> dict[str, Path]:
    """Branch name -> its progress file (DEC-025). Names come from the folder listing, so case matters on every OS."""
    folder = brain / "progress"
    return {path.relative_to(folder).as_posix()[: -len(".yaml")]: path for path in sorted(folder.rglob("*.yaml")) if path.is_file()}


def active_progress(brain: Path, branch: str = "") -> Path:
    """The branch's own progress file when it exists, otherwise 20_PROGRESS.yaml (DEC-025)."""
    return progress_files(brain).get(branch, brain / "20_PROGRESS.yaml")


def case_variants(brain: Path, branch: str) -> list[str]:
    """Progress files that would be this branch's if letter case were ignored, when it has no exact match."""
    files = progress_files(brain)
    return [] if branch in files else [owner for owner in files if owner.casefold() == branch.casefold()]


def tolerate_any_branch_name() -> None:
    """Escape what the output encoding lacks (captured output on Windows uses the code page) instead of crashing."""
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="backslashreplace")


def check_progress(data: dict, template: bool, empty: bool = False, name: str = "20_PROGRESS.yaml") -> list[str]:
    issues = []
    for key in REQUIRED_KEYS:
        if key not in data:
            issues.append(f"{name}: missing required key '{key}'")
    for key in LIST_KEYS:
        if key in data and not isinstance(data[key], list):
            issues.append(f"{name}: '{key}' must be a list ([] when empty)")
    if "schema_version" not in data:
        issues.append(f"{name}: missing 'schema_version' (expected {SCHEMA_VERSION})")
    elif str(data["schema_version"]) != str(SCHEMA_VERSION):
        issues.append(f"{name}: schema_version is '{data['schema_version']}', expected {SCHEMA_VERSION}")
    if not (template or empty) and data.get("current_milestone") in (None, ""):
        issues.append(f"{name}: current_milestone is null outside template mode")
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


# Milestone fields (templates/brain/50_ROADMAP.md and older brains) that end a criteria list.
MILESTONE_FIELDS = (
    "status", "objective", "deliverables", "dependencies", "systems", "plan", "spec", "report",
    "decision", "approved", "closed", "deferred", "children", "done when", "success criteria",
)
BULLET = r"(?:[-*+]|\d+[.)])"
CRITERIA_LABEL_RE = re.compile(r"^([ \t]*)(?:" + BULLET + r"[ \t]+)?\*\*[ \t]*Completion criteria[ \t]*:[ \t]*\*\*")
FIELD_RE = re.compile(r"^([ \t]*)(?:" + BULLET + r"[ \t]+)?\*\*[ \t]*([^*\n]+?)[ \t]*:[ \t]*\*\*")
END_RE = re.compile(r"^(#{1,6}(\s|$)|(-{3,}|\*{3,}|_{3,})\s*$)")
TBD_ITEM_RE = re.compile(r"^(\[[ xX]?\]\s*)?`?[_*]{0,2}TBD[_*]{0,2}`?\s*(\([^)]*\))?[.:;,!]*$")


def _criteria_items(body: str):
    """Real criteria under the Completion criteria field (blank and TBD-only entries dropped).

    Returns None when no Completion criteria field line exists (a prose mention is not judged).
    The field ends at a known milestone field indented no deeper than it, a rule, or a heading;
    unknown bold labels count as criteria, so doctor passes when unsure.
    """
    items: list[str] = []
    indent = None
    lines = HTML_COMMENT_RE.sub("", body).splitlines()
    for number, line in enumerate(lines):
        if indent is None:
            label = CRITERIA_LABEL_RE.match(line)
            if not label:
                continue
            indent = len(label.group(1).expandtabs(4))
            line = line[label.end():]
        else:
            field = FIELD_RE.match(line)
            if END_RE.match(line) or (
                field and field.group(2).lower() in MILESTONE_FIELDS and len(field.group(1).expandtabs(4)) <= indent
            ):
                if not items and field and any(
                    (later := FIELD_RE.match(rest)) and later.group(2).lower() == field.group(2).lower()
                    for rest in lines[number + 1:]
                ):
                    return None  # that field comes again later, so this line was a criterion named like it: not judged
                break
        item = re.sub(r"^" + BULLET + r"\s+", "", line.strip()).strip()
        if item and not TBD_ITEM_RE.match(item):
            items.append(item)
    return None if indent is None else items


def _repeated(text: str, item_re: re.Pattern) -> dict[str, int]:
    """IDs that item_re finds at the start of more than one line. Pass text through IGNORED_TEXT_RE first."""
    counts = collections.Counter(match.group(1) for match in map(item_re.match, text.splitlines()) if match)
    return {item: count for item, count in counts.items() if count > 1 and item != "ID"}  # "ID" is a table header


def _duplicate_ids(name: str, text: str, row_re: re.Pattern, header_re: re.Pattern) -> list[str]:
    """Two branches can pick the same next ID; a merge then keeps both entries (DEC-025)."""
    text = IGNORED_TEXT_RE.sub(" ", text)
    table = _through_index(text) if INDEX_HEADING_RE.search(text) else ""
    issues = [f"{name}: {item} has {count} Index rows; {DUPLICATE_ADVICE}" for item, count in _repeated(table, row_re).items()]
    return issues + [f"{name}: {item} has {count} sections; {DUPLICATE_ADVICE}" for item, count in _repeated(text, header_re).items()]


def _roadmap_index(text: str) -> dict[str, str]:
    rows = filter(None, map(ROADMAP_ROW_RE.match, text.splitlines()))
    return {row.group(1): row.group(2) for row in rows if row.group(1) != "ID" and not row.group(1).startswith("-")}


def check_pointer(text: str, current_milestone, source: str = "") -> list[str]:
    """current_milestone must name an active milestone; source names the progress file when it is a branch's."""
    index = _roadmap_index(text)
    if not current_milestone or index.get(current_milestone) == "active":
        return []
    if current_milestone not in index:
        return [f"50_ROADMAP.md: {source}current_milestone '{current_milestone}' not found in Index"]
    return [f"50_ROADMAP.md: {source}current_milestone '{current_milestone}' is '{index[current_milestone]}', expected 'active'"]


def check_roadmap(text: str, current_milestone, template: bool) -> list[str]:
    issues = _duplicate_ids("50_ROADMAP.md", text, ROADMAP_ROW_RE, ROADMAP_HEADER_RE)
    lines = text.splitlines()
    index = _roadmap_index(text)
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
        body = bodies.get(mid, "")
        has_label = "**Completion criteria:**" in body or any(CRITERIA_LABEL_RE.match(row) for row in body.splitlines())
        if status in ("active", "planned") and not has_label:
            issues.append(f"50_ROADMAP.md: {status} milestone {mid} lacks '- **Completion criteria:**'")
        elif status == "active" and _criteria_items(body) == []:
            issues.append(f"50_ROADMAP.md: active milestone {mid} has empty or _TBD_ '- **Completion criteria:**'")
    return issues if template else issues + check_pointer(text, current_milestone)


def check_decisions(text: str) -> list[str]:
    issues = _duplicate_ids("30_DECISIONS.md", text, DECISION_ROW_RE, DECISION_HEADER_RE)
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
    by_name = collections.defaultdict(list)
    for doc in {path.resolve(): path for path in systems.rglob("*.md") if path.is_file()}.values():  # a linked folder is not a second copy
        if doc.name not in SYSTEM_DOC_SKIP:
            by_name[doc.stem.casefold()].append(doc.relative_to(systems).as_posix())
    for paths in by_name.values():
        if len(paths) > 1:
            issues.append(f"brain/systems: {', '.join(sorted(paths, key=str.casefold))} share one name; system names must be unique, so rename one")
    readme = systems / "README.md"
    if readme.exists():
        for line in readme.read_text(encoding="utf-8").splitlines():
            if line.startswith("| System |") and "Status" in line:
                issues.append("brain/systems/README.md: Systems Index must not have a Status column")
    return issues


def check_backlog(text: str) -> list[str]:
    issues = [
        f"40_BACKLOG.md: {item} is listed {count} times; {DUPLICATE_ADVICE}"
        for item, count in _repeated(IGNORED_TEXT_RE.sub(" ", text), TASK_ITEM_RE).items()
    ]
    if re.search(r"^#{1,6}[ \t]+Doing\b", text, flags=re.IGNORECASE | re.MULTILINE):
        issues.append("40_BACKLOG.md: has a 'Doing' section (in-progress work belongs in working_on)")
    return issues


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
            # Names are the code spans leading the bullet ("- `a`, `b` and `c`: ..."); later spans are prose.
            lead = re.match(r"- ((?:`[^`]+`(?:\s*,\s*|\s+and\s+)?)+)", line)
            for token in re.findall(r"`([^`]+)`", lead.group(1) if lead else ""):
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


def run(brain: Path, template: bool = False, repo_root: Path | None = None, branch: str = "") -> list[str]:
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
    branch_data: dict = {}
    for owner, path in progress_files(brain).items():
        name = path.relative_to(brain).as_posix()
        try:
            parsed = parse_progress(path.read_text(encoding="utf-8"))
        except ProgressParseError as exc:
            issues.append(f"{name}: {exc}")
            continue
        issues += check_progress(parsed, template, empty=is_empty_brain(brain), name=name)
        if owner == branch:  # another branch's file may point at a milestone this branch does not have
            branch_data = parsed
    for owner in case_variants(brain, branch):
        issues.append(f"progress/{owner}.yaml is not read on branch {branch}: the names differ in letter case. Check out {owner}, or rename the file or the branch so they match")
    for name in ("00_PROJECT.md", "30_DECISIONS.md", "40_BACKLOG.md", "50_ROADMAP.md", "60_AGENTS.md"):
        if not (brain / name).exists():
            issues.append(f"{name}: file missing (copy it from templates/brain/)")
    roadmap = brain / "50_ROADMAP.md"
    if roadmap.exists():
        text = roadmap.read_text(encoding="utf-8")
        issues += check_roadmap(text, data.get("current_milestone"), template)
        issues += check_pointer(text, branch_data.get("current_milestone"), f"progress/{branch}.yaml ")
    decisions = brain / "30_DECISIONS.md"
    if decisions.exists():
        issues += check_decisions(decisions.read_text(encoding="utf-8"))
    backlog = brain / "40_BACKLOG.md"
    if backlog.exists():
        issues += check_backlog(backlog.read_text(encoding="utf-8"))
    scope = []
    for found in (data.get("systems_in_scope"), branch_data.get("systems_in_scope")):
        scope += [name for name in found if name not in scope] if isinstance(found, list) else []
    issues += check_systems(brain, scope)
    issues += check_links(brain)
    agents = brain / "60_AGENTS.md"
    root = repo_root or detect_repo_root(brain)
    if agents.exists() and not template and has_discovery_dirs(root):
        issues += check_roster(agents.read_text(encoding="utf-8"), root)
    return issues


def genos_dir(brain: Path) -> Path | None:
    """The directory holding brain/, when it also holds a genOS kernel AGENTS.md (not a pointer)."""
    genos = brain.resolve().parent
    agents = genos / "AGENTS.md"
    if not agents.is_file():
        return None
    text = agents.read_text(encoding="utf-8", errors="replace").lstrip("\ufeff")
    return genos if text.startswith(KERNEL_HEADING) else None


def sidecar_gitignore_gaps(genos: Path) -> list[str]:
    """Allowlist lines of templates/sidecar.gitignore missing from a sidecar <genos>/.gitignore (DEC-014)."""
    ignore, template = genos / ".gitignore", genos / "templates" / "sidecar.gitignore"
    if not ignore.is_file() or not template.is_file():
        return []
    try:
        have = {line.strip() for line in ignore.read_bytes().decode("utf-8").splitlines()}
        wanted = [line.strip() for line in template.read_bytes().decode("utf-8").splitlines()]
    except UnicodeDecodeError:
        return []
    if "/*" not in have:
        return []  # a root-style ignore file, not the sidecar one
    return [line for line in wanted if line.startswith("!/") and line not in have]


def upgrade_notices(brain: Path) -> list[str]:
    """Signs that an older updater left a 3.x -> 4.x upgrade unfinished (DEC-017)."""
    genos = genos_dir(brain)
    if genos is None:
        return []
    notices = []
    missing = [rel for rel in UPGRADE_MARKERS if not (genos / rel).exists()]
    if missing:
        notices.append(
            f"genOS upgrade incomplete: {', '.join(missing)} missing under {genos}. An older updater stopped early: "
            "run `update` again using the upstream guides/prompts/update.md, or `uvx genos-cli@latest update`."
        )
    gaps = sidecar_gitignore_gaps(genos)
    if gaps:
        notices.append(
            f"{genos.name}/.gitignore predates DEC-014 and keeps the genOS kernel out of git (missing {' '.join(gaps)}). "
            f"Run doctor.py --fix to add them, then `git add {genos.name}/`."
        )
    return notices


def _fix_sidecar_gitignore(genos: Path) -> list[str]:
    gaps = sidecar_gitignore_gaps(genos)
    if not gaps:
        return []
    path = genos / ".gitignore"
    text = _read_raw(path)
    nl = "\r\n" if "\r\n" in text else "\n"
    lead = "" if not text or text.endswith("\n") else nl
    block = lead + nl + "# Allowlist the runtime kernel so fresh clones get it (DEC-014)" + nl + nl.join(gaps) + nl
    path.write_bytes((text + block).encode("utf-8"))
    return [f"{genos.name}/.gitignore: allowlisted {' '.join(gaps)}; run `git add {genos.name}/` so fresh clones get the kernel"]


def _read_raw(path: Path) -> str:
    return path.read_bytes().decode("utf-8")  # keeps \r\n intact


def _fix_progress(path: Path, name: str = "20_PROGRESS.yaml") -> list[str]:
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
            changes.append(f"{name}: set '{match.group(1)}' to []")
    newline = "\r\n" if "\r\n" in text else "\n"
    if lines and not lines[-1].endswith(("\n", "\r")):
        lines[-1] += newline
    for key in REQUIRED_KEYS:
        if key not in data:
            lines.append(f"{key}: {'[]' if key in LIST_KEYS else 'null'}{newline}")
            changes.append(f"{name}: added missing key '{key}'")
    if changes:
        path.write_bytes("".join(lines).encode("utf-8"))
    return changes


def fix(brain: Path) -> list[str]:
    """Apply only mechanical, lossless repairs. Returns one line per change."""
    changes = []
    progress = brain / "20_PROGRESS.yaml"
    if progress.exists():
        changes += _fix_progress(progress)
    for path in progress_files(brain).values():
        changes += _fix_progress(path, path.relative_to(brain).as_posix())
    for path in sorted(brain.rglob("*.md")):
        text = _read_raw(path)
        new, count = BARE_DEC_RE.subn(r"[[30_DECISIONS|\1]]", text)
        if count:
            path.write_bytes(new.encode("utf-8"))
            changes.append(f"{path.relative_to(brain).as_posix()}: converted {count} bare decision link(s)")
    genos = genos_dir(brain)
    if genos is not None:
        changes += _fix_sidecar_gitignore(genos)
    return changes


def _read_exact(path: Path) -> str:
    """File text with CRLF normalized to LF, so sizes match on every OS checkout; '' if missing."""
    return path.read_bytes().decode("utf-8").replace("\r\n", "\n") if path.exists() else ""


def _size(text: str) -> int:
    return len(text.encode("utf-8"))


def _through_index(text: str) -> str:
    """Text from the start of the file through the end of its '## Index' section."""
    match = INDEX_HEADING_RE.search(text)
    if not match:
        return text
    following = H2_RE.search(text, match.end())
    return text if following is None else text[: following.start()]


def _section_texts(text: str, header_re: re.Pattern, stops: tuple[str, ...]) -> dict[str, str]:
    """Map section id -> section text (header included), ending at the next heading in stops."""
    sections: dict[str, list[str]] = {}
    current = None
    for line in text.splitlines(keepends=True):
        header = header_re.match(line)
        if header:
            current = header.group(1)
            sections[current] = [line]
        elif line.startswith(stops):
            current = None
        elif current:
            sections[current].append(line)
    return {key: "".join(value) for key, value in sections.items()}


def boot_read_set(brain: Path, branch: str = "") -> tuple[list[tuple[str, str]], list[tuple[str, str]]]:
    """What the AGENTS.md BOOT sequence reads, as (overhead, systems) lists of (label, text)."""
    progress = active_progress(brain, branch)
    try:
        data = parse_progress(_read_exact(progress))
    except ProgressParseError:
        data = {}
    overhead = [("AGENTS.md", _read_exact(brain.parent / "AGENTS.md"))]
    for name in ("00_PROJECT.md", progress.relative_to(brain).as_posix(), "60_AGENTS.md", "systems/README.md"):
        overhead.append((name, _read_exact(brain / name)))
    decisions = _read_exact(brain / "30_DECISIONS.md")
    entries = _section_texts(decisions, DECISION_HEADER_RE, ("## ", "### "))
    proposed = "".join(text for text in entries.values() if PROPOSED_RE.search(text))
    if not INDEX_HEADING_RE.search(decisions):
        proposed = ""  # no Index: the whole file is counted already
    overhead.append(("30_DECISIONS.md (Index + proposed)", _through_index(decisions) + proposed))
    roadmap = _read_exact(brain / "50_ROADMAP.md")
    parents = {}
    for line in _through_index(roadmap).splitlines():
        row = ROADMAP_PARENT_RE.match(line)
        if row:
            parents[row.group(1)] = row.group(2)
    milestones = _section_texts(roadmap, ROADMAP_HEADER_RE, ("## ",))
    current = data.get("current_milestone")
    picked = "".join(milestones.get(mid, "") for mid in (current, parents.get(current)) if mid)
    overhead.append(("50_ROADMAP.md (Index + current milestone)", _through_index(roadmap) + picked))
    scope = data.get("systems_in_scope") if isinstance(data.get("systems_in_scope"), list) else []
    systems = []
    for name in scope:
        candidates = [brain / "systems" / f"{name}.md", *sorted((brain / "systems").glob(f"*/{name}.md"))]
        path = next((p for p in candidates if p.exists()), None)
        if path:
            systems.append((path.relative_to(brain).as_posix(), _read_exact(path)))
    return overhead, systems


def check_budget(brain: Path, limit: int, branch: str = "") -> tuple[list[str], list[str]]:
    """BOOT budget report lines and issues (DEC-015)."""
    overhead, systems = boot_read_set(brain, branch)
    lines = [f"BOOT: {_size(text):>6}  {label}" for label, text in overhead]
    total = sum(_size(text) for _, text in overhead)
    lines.append(f"BOOT: {total:>6}  overhead total (limit {limit})")
    lines += [f"BOOT: {_size(text):>6}  {label} (systems_in_scope, not capped)" for label, text in systems]
    if total <= limit:
        return lines, []
    return lines, [f"BOOT overhead is {total} bytes, over the {limit}-byte budget (systems_in_scope files excluded)"]


def _norm_path(raw: str) -> str:
    path = raw.strip().replace("\\", "/")
    if path in (".", "./"):
        return "."
    while path.startswith("./"):
        path = path[2:]
    path = re.sub(r":\d+(?:-\d+)?$", "", path)
    return path.rstrip("/")


def _git_files(repo_root: Path) -> list[str]:
    """Existing tracked + untracked non-ignored files, relative to the git toplevel."""
    try:
        raw = _git_out(repo_root, "ls-files", "--cached", "--others", "--exclude-standard", "--full-name", "-z")
    except (OSError, subprocess.CalledProcessError) as exc:
        detail = exc.stderr.decode("utf-8", "replace").strip() if isinstance(exc, subprocess.CalledProcessError) else str(exc)
        raise ValueError(f"cannot list source files with git in {repo_root}: {detail or 'git failed'}") from exc
    names = raw.decode("utf-8", "replace").split("\0")
    return [name for name in dict.fromkeys(names) if name and (repo_root / name).is_file()]


CONTAINER_DIRS = ("src", "lib", "packages", "apps", "services", "cmd", "internal")
LINK_TARGET_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)[^)]*\)")
EXCLUDED_BULLET_RE = re.compile(r"^[ \t]*[-*][ \t]+(.*)$")


def source_areas(repo_root: Path, genos: Path) -> list[str]:
    """Source areas (DEC-020): root-level code files, top-level dirs with code (tracked or untracked non-ignored), and children of container dirs.

    repo_root must be the git toplevel so paths are toplevel-relative."""
    genos, root = genos.resolve(), repo_root.resolve()
    skip = ""
    if genos != root and genos.is_relative_to(root):
        skip = genos.relative_to(root).as_posix()
    areas = set()
    for name in _git_files(repo_root):
        parts = name.split("/")
        if Path(name).suffix.lower() not in CODE_EXTENSIONS:
            continue
        if any(part.startswith(".") or part in COVERAGE_SKIP_DIRS for part in parts):
            continue
        if len(parts) == 1:
            areas.add(name)
            continue
        folder = "/".join(parts[:-1])
        if skip and (folder == skip or folder.startswith(skip + "/")):
            continue
        if not skip and genos == root and (folder == GENOS_CODE_DIR or folder.startswith(GENOS_CODE_DIR + "/")):
            continue
        areas.add(f"{parts[0]}/{parts[1]}/" if parts[0] in CONTAINER_DIRS and len(parts) >= 3 else f"{parts[0]}/")
    return sorted(areas)


def _paths_in(section: str) -> set[str]:
    section = HTML_COMMENT_RE.sub("", section)
    found = set()
    for line in section.splitlines():
        links = LINK_TARGET_RE.findall(line)
        line = LINK_TARGET_RE.sub(" ", line)
        spans = [*re.findall(r"`([^`]+)`", line), *links]
        bare = INLINE_CODE_RE.sub(" ", line)
        words = [w.strip(",;:()[]\"'") for w in bare.split()]
        for token, is_span in [*((t, True) for t in spans), *((w, False) for w in words if "/" in w or "\\" in w)]:
            norm = _norm_path(token) if "://" not in token else ""
            if norm and (is_span or norm != "."):  # '.' (repo-wide) only from a backtick span or link target, never prose like "relative to ./"
                found.add(norm)
    return found


EXCLUDED_ENTRY_PATH_RE = re.compile(r"`([^`]+)`|\[[^\]]*\]\(([^)\s]+)\)|([^\s:]+)")


def _excluded_paths(readme: Path) -> tuple[set[str], list[str]]:
    """Paths listed under '## Excluded Paths' with a reason, and issues for entries lacking one."""
    paths, issues = set(), []
    match = EXCLUDED_PATHS_RE.search(readme.read_text(encoding="utf-8")) if readme.is_file() else None
    for line in HTML_COMMENT_RE.sub("", match.group(1) if match else "").splitlines():
        bullet = EXCLUDED_BULLET_RE.match(line)
        if not bullet:
            continue
        entry = bullet.group(1).strip()
        found = EXCLUDED_ENTRY_PATH_RE.match(entry)  # the path leads the entry; spans or links in the reason don't count
        if not found:
            continue
        path = _norm_path(next(g for g in found.groups() if g))
        reason = entry[found.end():].partition(":")[2]
        if not path or path == "_TBD_":
            continue
        if reason.strip():
            paths.add(path)
        else:
            label = "`.`" if path == "." else path if "/" not in path and Path(path).suffix.lower() in CODE_EXTENSIONS else f"{path}/"
            issues.append(f"systems/README.md: excluded path '{label}': reason is missing (write '- {label}: <reason>')")
    return paths, issues


def _system_runtime_refs(brain: Path) -> dict[str, set[str]]:
    """Map system stem -> normalized Runtime References paths across brain/systems/."""
    refs: dict[str, set[str]] = {}
    systems_dir = brain / "systems"
    if not systems_dir.is_dir():
        return refs
    for doc in sorted(systems_dir.rglob("*.md")):
        if doc.name in SYSTEM_DOC_SKIP:
            continue
        match = RUNTIME_REFS_RE.search(doc.read_text(encoding="utf-8"))
        refs[doc.stem] = _paths_in(match.group(1)) if match else set()
    return refs


def coverage(brain: Path, repo_root: Path) -> tuple[list[str], list[str]]:
    """Issues and report lines: every source area must be mapped by a system or excluded with a reason (DEC-020)."""
    try:
        repo_root = Path(_git_out(repo_root, "rev-parse", "--show-toplevel").decode("utf-8", "replace").strip())
    except (OSError, subprocess.CalledProcessError):
        pass  # _git_files reports the git failure below
    try:
        areas = source_areas(repo_root, brain.resolve().parent)
    except ValueError as exc:
        return [f"coverage: {exc}"], []
    sys_refs = _system_runtime_refs(brain)
    mapped = set().union(*sys_refs.values()) if sys_refs else set()
    excluded, issues = _excluded_paths(brain / "systems" / "README.md")

    def within(area: str, paths: set[str]) -> bool:
        if "." in paths:  # '.' covers everything, as in check_scope
            return True
        if "/" not in area:  # a root-level code file: covered by itself
            return area in paths
        a = area.rstrip("/")  # a path covers the area only when it equals it or lies under it
        if a in CONTAINER_DIRS:  # the container's own area is its direct files: a listed child directory does not cover it
            return any(p == a or (p.startswith(a + "/") and "/" not in p[len(a) + 1:] and Path(p).suffix.lower() in CODE_EXTENSIONS) for p in paths)
        return any(p == a or p.startswith(a + "/") for p in paths)

    def is_excluded(area: str) -> bool:
        return "." in excluded or area.rstrip("/") in excluded

    missing = [a for a in areas if not within(a, mapped) and not is_excluded(a)]
    missing = [f"{a} (files directly in it)" if a.rstrip("/") in CONTAINER_DIRS else a for a in missing]
    if missing:
        issues.append(f"coverage: {len(missing)} source area(s) not mapped by any system's Runtime References or excluded: {', '.join(missing)}")
    if issues:
        return issues, []
    skipped = sum(1 for a in areas if not within(a, mapped))  # every other area is mapped or excluded exactly
    total = len(areas)
    if not skipped:
        return [], [f"OK: coverage: {total} source areas mapped"]
    return [], [f"OK: coverage: {total} source areas: {total - skipped} mapped, {skipped} excluded"]


def uninspected_types(repo_root: Path, genos: Path) -> list[str]:
    """Counts of project files --coverage does not look at, by extension, most common first."""
    genos, root = genos.resolve(), repo_root.resolve()
    skip = genos.relative_to(root).as_posix() + "/" if genos != root and genos.is_relative_to(root) else None
    counts: collections.Counter[str] = collections.Counter()
    for name in _git_files(repo_root):
        suffix = Path(name).suffix.lower()
        if suffix in CODE_EXTENSIONS or suffix == ".md" or (skip and name.startswith(skip)):
            continue
        if not any(part.startswith(".") or part in COVERAGE_SKIP_DIRS for part in name.split("/")):
            counts[suffix or "(no extension)"] += 1
    return [f"{count} {suffix}" for suffix, count in sorted(counts.items(), key=lambda item: (-item[1], item[0]))]


def _parse_name_status_z(raw: bytes) -> set[str]:
    """Paths from `git diff --name-status -z` output; renames/copies yield both source and destination."""
    tokens = raw.decode("utf-8", "replace").split("\0")
    paths: set[str] = set()
    i = 0
    while i < len(tokens) and tokens[i]:
        status = tokens[i]
        i += 1
        if status.startswith(("R", "C")) and i + 1 < len(tokens):
            if tokens[i]:
                paths.add(tokens[i])
            if tokens[i + 1]:
                paths.add(tokens[i + 1])
            i += 2
        elif i < len(tokens):
            if tokens[i]:
                paths.add(tokens[i])
            i += 1
    return paths


def _git_out(repo_root: Path, *args: str) -> bytes:
    return subprocess.run(["git", "-C", str(repo_root), *args], capture_output=True, check=True).stdout


def _changed_git_files(repo_root: Path, rev: str = "WORKING") -> list[str]:
    """Repo-root-relative changed paths: staged + unstaged + untracked (WORKING), the index only (STAGED), or the diff against a rev/range."""
    try:
        if rev == "STAGED":
            paths = _parse_name_status_z(_git_out(repo_root, "diff", "--name-status", "-M", "-z", "--cached", "--ignore-submodules=none"))
        elif rev == "WORKING":
            staged = _git_out(repo_root, "diff", "--name-status", "-M", "-z", "--cached")
            unstaged = _git_out(repo_root, "diff", "--name-status", "-M", "-z")
            untracked = _git_out(repo_root, "ls-files", "--others", "--exclude-standard", "--full-name", "-z").decode("utf-8", "replace").split("\0")
            paths = _parse_name_status_z(staged) | _parse_name_status_z(unstaged) | {p for p in untracked if p}
        else:
            paths = _parse_name_status_z(_git_out(repo_root, "diff", "--name-status", "-M", "-z", rev, "--"))
    except (OSError, subprocess.CalledProcessError) as exc:
        detail = exc.stderr.decode("utf-8", "replace").strip() if isinstance(exc, subprocess.CalledProcessError) else str(exc)
        raise ValueError(f"cannot inspect git changes in {repo_root}: {detail or 'git failed'}") from exc
    return sorted(paths)


def _unstaged_brain_files(repo_root: Path, brain_rel: str) -> list[str]:
    """Brain files whose working-tree content is not, or may not be, what the index holds."""
    raw = _git_out(repo_root, "ls-files", "--modified", "--deleted", "--others", "--exclude-standard", "-z", "--", brain_rel)
    names = {name for name in raw.decode("utf-8", "replace").split("\0") if name}
    # Git stays silent about ignored files and assume-unchanged/skip-worktree entries; only tag 'H' is a plain index entry.
    listed = _git_out(repo_root, "ls-files", "-v", "-z", "--", brain_rel).decode("utf-8", "replace").split("\0")
    tags = {entry[2:]: entry[0] for entry in listed if entry}
    names |= {name for name, tag in tags.items() if tag != "H"}
    brain = repo_root / brain_rel
    on_disk = (brain / "20_PROGRESS.yaml", *progress_files(brain).values(), *brain.glob("*.md"), *(brain / "systems").rglob("*.md"))
    names |= {path.relative_to(repo_root).as_posix() for path in on_disk if path.is_file()} - tags.keys()
    return sorted(names)


def _is_nested_sidecar(genos: Path) -> bool:
    """True when genos is a plain repository inside the project repository that points at it as its sidecar."""
    pointer = genos.parent / "AGENTS.md"
    if not (genos / ".git").is_dir():  # a submodule or worktree has a .git file
        return False
    try:
        _git_out(genos.parent, "rev-parse", "--show-toplevel")
    except (OSError, subprocess.CalledProcessError):
        return False  # no outer repository, so no commit is missed
    return pointer.is_file() and f"{genos.name}/AGENTS.md" in pointer.read_text(encoding="utf-8", errors="replace")


def _owners(path: str, sys_refs: dict[str, set[str]]) -> list[str]:
    """Systems whose Runtime References name path most specifically ('.' is the least specific); a tie means shared."""
    best: dict[str, int] = {}
    for name, refs in sys_refs.items():
        hits = [0 if r == "." else len(r) for r in refs if r == "." or path == r or path.startswith(r + "/")]
        if hits:
            best[name] = max(hits)
    top = max(best.values(), default=0)
    return sorted(name for name, score in best.items() if score == top)


def check_scope(brain: Path, repo_root: Path, rev: str = "WORKING", branch: str = "") -> tuple[list[str], list[str]]:
    """Verify git-changed files map to systems_in_scope Runtime References or permitted shared files."""
    if rev.startswith("-"):
        return [f"scope: invalid revision '{rev}': must not start with '-'"], []
    try:
        top = Path(_git_out(repo_root, "rev-parse", "--show-toplevel").decode("utf-8", "replace").strip())
    except (OSError, subprocess.CalledProcessError) as exc:
        detail = exc.stderr.decode("utf-8", "replace").strip() if isinstance(exc, subprocess.CalledProcessError) else str(exc)
        return [f"scope: cannot locate git toplevel from {repo_root}: {detail or 'git failed'}"], []
    repo_root = top
    try:
        changed = _changed_git_files(repo_root, rev=rev)
    except ValueError as exc:
        return [f"scope: {exc}"], []
    try:
        data = parse_progress(active_progress(brain, branch).read_text(encoding="utf-8"))
    except (OSError, ProgressParseError):
        data = {}
    scope = data.get("systems_in_scope") if isinstance(data.get("systems_in_scope"), list) else []
    scope_set = {str(s) for s in scope}
    scope_label = ", ".join(str(s) for s in scope) or "none"
    active_plan = data.get("active_plan")
    active_plan_norm = _norm_path(active_plan) if isinstance(active_plan, str) and active_plan.strip() else ""
    root_res, brain_res = repo_root.resolve(), brain.resolve()
    brain_rel = brain_res.relative_to(root_res).as_posix() if brain_res.is_relative_to(root_res) else ""
    brain_prefix = brain_rel + "/" if brain_rel and brain_rel != "." else ""
    sys_refs = _system_runtime_refs(brain)
    excluded, issues = _excluded_paths(brain / "systems" / "README.md")
    if rev == "STAGED":
        if not changed:
            return ["scope: nothing is staged"], []
        # Scope and Runtime References are read from disk, so disk must match the commit being checked.
        if not brain_prefix:
            return [f"scope: the brain {brain_res} is not part of the repository {root_res}, so the commit cannot hold it"], []
        if brain_res.parent == root_res and _is_nested_sidecar(root_res):
            return [f"scope: {root_res} is its own Git repository, so this does not check the project's commit; track {root_res.name}/ in the project's repository instead (keep a copy of its history first)"], []
        unstaged = _unstaged_brain_files(repo_root, brain_rel)
        if unstaged:
            issues.append(f"scope: unstaged brain changes, or brain files git ignores or is told to skip; stage or revert them first: {', '.join(unstaged)}")

    for f in changed:
        if brain_prefix and f.startswith(brain_prefix + "systems/"):
            name = Path(f).name
            if name in SYSTEM_DOC_SKIP:
                continue
            if name.endswith(".md") and Path(f).stem not in scope_set:
                issues.append(f"scope: system doc '{f}' modified, but '{Path(f).stem}' is not in systems_in_scope ({scope_label})")
            continue
        if brain_prefix and f.startswith(brain_prefix):
            continue
        if f.startswith(("docs/plans/", "docs/superpowers/", ".obsidian/")) or (active_plan_norm and f == active_plan_norm):
            continue
        if any(ex == "." or f == ex or f.startswith(ex + "/") for ex in excluded):
            continue
        owners = _owners(f, sys_refs)
        outside = [owner for owner in owners if owner not in scope_set]
        if outside:
            issues.append(f"scope: '{f}' maps to out-of-scope system(s) {', '.join(outside)} (systems_in_scope: {scope_label})")
        elif not owners:
            issues.append(f"scope: '{f}' is not mapped by any system's Runtime References")

    if issues:
        return issues, []
    return [], [f"OK: scope: {len(changed)} changed file(s) within systems_in_scope"]


def _git_toplevel(brain: Path) -> Path:
    try:
        done = subprocess.run(["git", "-C", str(brain), "rev-parse", "--show-toplevel"], capture_output=True, check=True, text=True)
        return Path(done.stdout.strip())
    except (OSError, subprocess.CalledProcessError):
        return brain.resolve().parent  # git_files then reports the failure


def _env_truthy(name: str) -> bool:
    return os.environ.get(name, "").strip().lower() not in _FALSY_ENV


def _version_tuple(version: str) -> tuple[int, ...]:
    return (0,) if version == LEGACY_VERSION else tuple(int(part) for part in version.split("."))


def _installed_framework_version(genos: Path) -> str | None:
    agents = genos / "AGENTS.md"
    if not agents.is_file():
        return None
    text = agents.read_text(encoding="utf-8", errors="replace").lstrip("\ufeff")
    match = VERSION_RE.search(text)
    if match:
        return match.group(1)
    return LEGACY_VERSION if text.startswith(KERNEL_HEADING) else None


def update_cache_path() -> Path:
    override = os.environ.get("GENOS_CACHE_DIR", "").strip()
    if override:
        return Path(override) / "update_check.json"
    if sys.platform == "win32":
        base = Path(os.environ.get("LOCALAPPDATA") or (Path.home() / "AppData" / "Local"))
    elif sys.platform == "darwin":
        base = Path.home() / "Library" / "Caches"
    else:
        base = Path(os.environ.get("XDG_CACHE_HOME") or (Path.home() / ".cache"))
    return base / "genos" / "update_check.json"


def _default_pypi_fetch(url: str, timeout: float) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "genOS-update-check/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="replace")


def latest_pypi_version(
    *,
    fetcher=None,
    cache_file: Path | None = None,
    now: float | None = None,
) -> str | None:
    """Return latest PyPI version using a 24 h OS cache, or None on skip/offline/error."""
    if _env_truthy("CI") or _env_truthy("GENOS_NO_UPDATE_CHECK"):
        return None
    current_time = time.time() if now is None else now
    cache = cache_file or update_cache_path()
    try:
        if cache.is_file():
            cached = json.loads(cache.read_text(encoding="utf-8"))
            checked_at = cached.get("checked_at")
            latest = cached.get("latest")
            if (
                isinstance(checked_at, (int, float))
                and isinstance(latest, str)
                and DOTTED_VERSION_RE.fullmatch(latest)
                and 0 <= current_time - float(checked_at) < UPDATE_CACHE_TTL
            ):
                return latest
    except (OSError, ValueError, TypeError):
        pass

    fetch = fetcher or _default_pypi_fetch
    try:
        payload = json.loads(fetch(PYPI_JSON_URL, UPDATE_TIMEOUT_SECONDS))
        latest = payload.get("info", {}).get("version") if isinstance(payload, dict) else None
    except (OSError, urllib.error.URLError, ValueError, TypeError):
        return None
    if not isinstance(latest, str) or not DOTTED_VERSION_RE.fullmatch(latest):
        return None
    try:
        cache.parent.mkdir(parents=True, exist_ok=True)
        cache.write_text(json.dumps({"checked_at": current_time, "latest": latest}), encoding="utf-8")
    except OSError:
        pass
    return latest


def update_notice_for_version(
    current: str,
    *,
    label: str = "installed",
    fetcher=None,
    cache_file: Path | None = None,
    now: float | None = None,
) -> str | None:
    if not current or (current != LEGACY_VERSION and not DOTTED_VERSION_RE.fullmatch(current)):
        return None
    latest = latest_pypi_version(fetcher=fetcher, cache_file=cache_file, now=now)
    if not latest or _version_tuple(latest) <= _version_tuple(current):
        return None
    if label == "bundled":
        return (
            f"genOS {latest} is on PyPI (this CLI package bundles {current}). "
            "Run 'uvx genos-cli@latest update' to install the latest release."
        )
    return (
        f"genOS {latest} is available ({label}: {current}). "
        "Run 'uvx genos-cli@latest update' or type 'update' in chat."
    )


def check_for_update(
    brain: Path,
    *,
    fetcher=None,
    cache_file: Path | None = None,
    now: float | None = None,
) -> str | None:
    genos = genos_dir(brain)
    if genos is None:
        return None
    current = _installed_framework_version(genos)
    if not current:
        return None
    return update_notice_for_version(current, label="installed", fetcher=fetcher, cache_file=cache_file, now=now)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate a genOS Project Brain.")
    default_brain = Path(__file__).resolve().parents[2] / "brain"
    parser.add_argument("brain", nargs="?", type=Path, default=default_brain, help="Brain directory (default: <genOS>/brain)")
    parser.add_argument("--template", action="store_true", help="Template mode: allow null milestone pointer, skip roster check")
    parser.add_argument("--fix", action="store_true", help="Apply mechanical repairs (missing keys, null lists, bare decision links, sidecar .gitignore allowlist) before validating")
    parser.add_argument("--repo-root", type=Path, default=None, help="Repository root holding .agents/ and .cursor/")
    parser.add_argument(
        "--budget",
        nargs="?",
        type=int,
        const=BOOT_BUDGET,
        default=None,
        metavar="BYTES",
        help=f"Also fail if BOOT overhead exceeds BYTES (default {BOOT_BUDGET}); systems_in_scope files are reported, not capped. Put it after BRAIN_DIR",
    )
    parser.add_argument("--coverage", action="store_true", help="Also fail if a tracked or untracked non-ignored source area (including root code files) is mapped by no system's Runtime References and not listed under Excluded Paths in systems/README.md")
    parser.add_argument(
        "--scope",
        nargs="?",
        const="WORKING",
        default=None,
        metavar="REV",
        help="Also fail if git-changed files fall outside systems_in_scope Runtime References. Default: working tree + staged + untracked. STAGED checks exactly what `git commit` would record. A single REV compares REV to the working tree (tracked changes only; untracked files are not included); use A..B for a committed-only range",
    )
    parser.add_argument(
        "--check-update",
        action=argparse.BooleanOptionalAction,
        default=False,
        help="Check PyPI for a newer genOS release (24 h OS cache; silent offline; skipped on --template, CI, or GENOS_NO_UPDATE_CHECK)",
    )
    parser.add_argument(
        "--branch",
        default=None,
        metavar="NAME",
        help="Branch whose brain/progress/NAME.yaml is the active progress file. Default: the checked-out branch; a detached checkout uses 20_PROGRESS.yaml",
    )
    args = parser.parse_args(argv)
    tolerate_any_branch_name()
    if not args.brain.is_dir():
        print(f"FAIL: brain directory not found: {args.brain}")
        return 1
    branch = current_branch(args.brain) if args.branch is None else args.branch
    if args.fix:
        for change in fix(args.brain):
            print(f"FIXED: {change}")
    issues = run(args.brain, template=args.template, repo_root=args.repo_root, branch=branch)
    if args.budget is not None:
        report, over_budget = check_budget(args.brain, args.budget, branch)
        for line in report:
            print(line)
        issues += over_budget
    if args.coverage:
        cov_issues, cov_report = coverage(args.brain, args.repo_root or _git_toplevel(args.brain))
        for line in cov_report:
            print(line)
        with contextlib.suppress(ValueError):  # coverage() already reported a git failure
            other = uninspected_types(_git_toplevel(args.repo_root or args.brain), args.brain.resolve().parent)
            if other:
                print(f"NOTE: coverage inspects code files only; not inspected: {', '.join(other)}")
        issues += cov_issues
    if args.scope is not None:
        scope_issues, scope_report = check_scope(args.brain, args.repo_root or _git_toplevel(args.brain), rev=args.scope, branch=branch)
        for line in scope_report:
            print(line)
        issues += scope_issues
    for issue in issues:
        print(f"FAIL: {issue}")
    if not args.template and is_empty_brain(args.brain):
        print("NOTICE: Empty Brain (Vision is _TBD_ or no milestone/summary). Ask the human for project intent; see AGENTS.md Empty Brain Protocol.")
    root = args.repo_root or detect_repo_root(args.brain)
    if not args.template and (args.brain / "60_AGENTS.md").exists() and not has_discovery_dirs(root):
        print(f"NOTICE: roster check skipped: no .agents/ or .cursor/ under {root} (gitignored or not installed).")
    if branch:  # a detached checkout (CI) cannot tell whose file it is
        for owner in progress_files(args.brain):
            if owner != branch and owner not in case_variants(args.brain, branch):
                print(f"NOTICE: progress/{owner}.yaml is not read on branch {branch}. If its branch was merged, renamed (move the file too) or deleted, remove the leftover.")
    if not args.template:
        for notice in upgrade_notices(args.brain):
            print(f"NOTICE: {notice}")
    if not args.template and args.check_update:
        notice = check_for_update(args.brain)
        if notice:
            print(f"NOTICE: {notice}")
    if issues:
        print(f"{len(issues)} issue(s) found.")
        return 1
    print(f"OK: {args.brain} structural validation passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
