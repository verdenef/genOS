"""Fetch and install msitarzewski/agency-agents personas into .agents/skills/ and .cursor/rules/."""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

UPSTREAM_REPO = "msitarzewski/agency-agents"
RAW_BASE = f"https://raw.githubusercontent.com/{UPSTREAM_REPO}/main/"
BLOB_PREFIX = f"https://github.com/{UPSTREAM_REPO}/blob/main/"
TREE_PREFIX = f"https://github.com/{UPSTREAM_REPO}/tree/main/"
TREE_API_BASE = f"https://api.github.com/repos/{UPSTREAM_REPO}/git/trees/"
COMMITS_API_BASE = f"https://api.github.com/repos/{UPSTREAM_REPO}/commits/"
RAW_ROOT = f"https://raw.githubusercontent.com/{UPSTREAM_REPO}/"
DEFAULT_REF = "main"
DEFAULT_DESCRIPTION = "Specialist agent persona imported from msitarzewski/agency-agents"
EXCLUDED_ROOTS = {"docs", ".github", "examples", "scripts", "templates"}
PROVENANCE_PREFIX = "<!-- genos:agency-agent"
PROVENANCE_SOURCE_RE = re.compile(r"<!--\s*genos:agency-agent\b[^>]*?\bsource=([^\s@>]+)(?:@[0-9a-f]{40})?[^>]*-->")


def fetch_text(url: str, timeout: int = 15) -> str:
    """Download UTF-8 text from an HTTP/HTTPS URL using stdlib urllib."""
    req = urllib.request.Request(url, headers={"User-Agent": "genOS-agent-installer/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8-sig")


def normalize_agent_ref(ref: str) -> tuple[str, str, str]:
    """Convert an agent ID or GitHub URL into (rel_path, slug, raw_url)."""
    cleaned = ref.strip().replace("\\", "/")
    # Strip URL query strings or fragments (? / #)
    for sep in ("?", "#"):
        if sep in cleaned:
            cleaned = cleaned.split(sep, 1)[0]

    if cleaned.startswith(RAW_BASE):
        rel = cleaned[len(RAW_BASE):]
    elif cleaned.startswith(BLOB_PREFIX):
        rel = cleaned[len(BLOB_PREFIX):]
    elif cleaned.startswith(TREE_PREFIX):
        rel = cleaned[len(TREE_PREFIX):]
    elif "://" in cleaned:
        raise ValueError(f"Unsupported URL (expected {UPSTREAM_REPO}): {ref}")
    else:
        rel = cleaned
        while rel.startswith("./"):
            rel = rel[2:]
        rel = rel.lstrip("/")

    if not rel or ".." in Path(rel).parts or "/" not in rel:
        raise ValueError(f"Invalid agent path (expected <category>/<agent>.md): {ref}")
    if not rel.endswith(".md"):
        rel = f"{rel}.md"

    slug = re.sub(r"[^a-z0-9-]+", "-", Path(rel).stem.lower()).strip("-")
    if not slug:
        raise ValueError(f"Could not derive slug from: {ref}")
    return rel, slug, f"{RAW_BASE}{rel}"


def parse_upstream_agent(raw_text: str) -> tuple[str, str]:
    """Extract YAML description and return verbatim markdown body after frontmatter."""
    normalized = raw_text.lstrip("\ufeff").replace("\r\n", "\n")
    match = re.match(r"^---\n(.*?)\n---\n*", normalized, flags=re.DOTALL)
    if not match:
        return DEFAULT_DESCRIPTION, normalized.lstrip("\n")

    frontmatter = match.group(1)
    body = normalized[match.end():].lstrip("\n")
    desc_match = re.search(r"^description:\s*(.+)$", frontmatter, flags=re.MULTILINE)
    if not desc_match:
        return DEFAULT_DESCRIPTION, body

    desc = desc_match.group(1).strip()
    if len(desc) >= 2 and desc[0] == desc[-1] and desc[0] in ('"', "'"):
        desc = desc[1:-1]
    return (desc or DEFAULT_DESCRIPTION), body


def detect_repo_root(start_dir: Path | None = None) -> Path:
    """Resolve the project root containing .agents/ and .cursor/ (supports genOS/ subfolder)."""
    cur = (start_dir or Path(__file__).resolve().parent).resolve()
    for candidate in [cur, *cur.parents]:
        if (candidate / "AGENTS.md").exists():
            # If installed inside <project>/genOS/ (without its own .git), install rules/skills at <project>/
            if candidate.name.lower() == "genos" and candidate.parent != candidate and not (candidate / ".git").exists():
                return candidate.parent
            return candidate
    return Path.cwd().resolve()


def resolve_ref(ref: str, fetcher=fetch_text) -> str:
    """Resolve a branch, tag, or SHA to a full 40-hex commit SHA (a SHA is returned without a fetch)."""
    ref = ref.strip()
    if re.fullmatch(r"[0-9a-f]{40}", ref):
        return ref
    try:
        data = json.loads(fetcher(f"{COMMITS_API_BASE}{ref}"))
    except urllib.error.HTTPError as exc:
        raise ValueError(f"Could not resolve ref '{ref}' to a commit: HTTP {exc.code} {exc.reason} (unknown ref or API rate limit)") from exc
    except urllib.error.URLError as exc:
        raise ValueError(f"Could not resolve ref '{ref}' to a commit: {exc.reason}") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(f"Could not resolve ref '{ref}' to a commit: invalid GitHub API response ({exc})") from exc
    sha = data.get("sha") if isinstance(data, dict) else None
    if not isinstance(sha, str) or not re.fullmatch(r"[0-9a-f]{40}", sha):
        msg = data.get("message", "no commit sha in response") if isinstance(data, dict) else "unexpected response"
        raise ValueError(f"Could not resolve ref '{ref}' to a commit: {msg}")
    return sha


def _provenance(rel: str, sha: str) -> str:
    return f"{PROVENANCE_PREFIX} source={UPSTREAM_REPO}/{rel}@{sha} -->\n\n"


def _render_skill_md(slug: str, description: str, body: str, rel: str, sha: str) -> str:
    return f"---\nname: {slug}\ndescription: {json.dumps(description)}\n---\n\n{_provenance(rel, sha)}{body}"


def _render_cursor_mdc(description: str, body: str, rel: str, sha: str) -> str:
    return f'---\ndescription: {json.dumps(description)}\nglobs: ""\nalwaysApply: false\n---\n\n{_provenance(rel, sha)}{body}'


def _provenance_source(text: str) -> str | None:
    """Return '<repo>/<rel>' from an Agency provenance marker, '' if marker lacks source=, or None if absent."""
    if PROVENANCE_PREFIX not in text:
        return None
    match = PROVENANCE_SOURCE_RE.search(text)
    return match.group(1) if match else ""


def _check_destination_provenance(
    expected_source: str,
    rel: str,
    slug: str,
    skill_path: Path,
    rule_path: Path,
    force: bool = False,
) -> None:
    skill_exists = skill_path.exists()
    if skill_exists:
        skill_src = _provenance_source(skill_path.read_text(encoding="utf-8", errors="replace"))
        if skill_src is None:
            raise ValueError(
                f"Refusing to overwrite '{slug}': {skill_path} exists and is not an installed Agency agent. "
                f"The slug '{slug}' collides with an existing genOS or custom skill, so this agent cannot be installed under that slug. "
                "Only if this is a pre-3.3 Agency install you created yourself, delete it and reinstall."
            )
        if skill_src != expected_source:
            raise ValueError(
                f"Refusing to install '{rel}' into slug '{slug}': {skill_path} already belongs to "
                f"'{skill_src or 'unknown source'}'. Delete the existing agent first if replacing it."
            )
    if rule_path.exists():
        rule_src = _provenance_source(rule_path.read_text(encoding="utf-8", errors="replace"))
        if rule_src is not None and rule_src != expected_source:
            raise ValueError(
                f"Refusing to install '{rel}' into slug '{slug}': {rule_path} already belongs to "
                f"'{rule_src or 'unknown source'}'. Delete the existing agent first if replacing it."
            )
        if rule_src is None and (force or not skill_exists):
            raise ValueError(
                f"Refusing to overwrite '{slug}': {rule_path} exists and is not an installed Agency agent. "
                f"The slug '{slug}' collides with an existing genOS or custom rule, so this agent cannot be installed under that slug. "
                "Only if this is a pre-3.3 Agency install you created yourself, delete it and reinstall."
            )


def install_agent(
    agent: str,
    repo_root: Path,
    force: bool = False,
    fetcher=fetch_text,
    ref: str = DEFAULT_REF,
) -> dict[str, str]:
    """Fetch an upstream agent at a resolved commit and write both SKILL.md and .mdc under repo_root."""
    rel, slug, _ = normalize_agent_ref(agent)
    skill_path = repo_root / ".agents" / "skills" / slug / "SKILL.md"
    rule_path = repo_root / ".cursor" / "rules" / f"{slug}.mdc"

    expected_source = f"{UPSTREAM_REPO}/{rel}"

    _check_destination_provenance(expected_source, rel, slug, skill_path, rule_path, force)

    if not force and skill_path.exists() and rule_path.exists():
        return {"slug": slug, "rel": rel, "status": "skipped", "skill": str(skill_path), "rule": str(rule_path)}

    sha = resolve_ref(ref, fetcher=fetcher)
    raw_text = fetcher(f"{RAW_ROOT}{sha}/{rel}")
    description, body = parse_upstream_agent(raw_text)

    if force or not skill_path.exists():
        skill_path.parent.mkdir(parents=True, exist_ok=True)
        skill_path.write_text(_render_skill_md(slug, description, body, rel, sha), encoding="utf-8")

    if force or not rule_path.exists():
        rule_path.parent.mkdir(parents=True, exist_ok=True)
        rule_path.write_text(_render_cursor_mdc(description, body, rel, sha), encoding="utf-8")

    return {"slug": slug, "rel": rel, "sha": sha, "status": "installed", "skill": str(skill_path), "rule": str(rule_path)}


def list_catalog(query: str = "", fetcher=fetch_text, ref: str = DEFAULT_REF) -> list[str]:
    """Fetch and filter available agent markdown IDs from the upstream tree at a ref (branch, tag, or SHA)."""
    data = json.loads(fetcher(f"{TREE_API_BASE}{ref}?recursive=1"))
    if "tree" not in data:
        msg = data.get("message", "Unknown GitHub API error")
        raise ValueError(f"Invalid catalog response from GitHub API: {msg}")
    needle = query.strip().lower()
    agents = []
    for entry in data.get("tree", []):
        path = entry.get("path", "")
        if entry.get("type") != "blob" or not path.endswith(".md") or "/" not in path:
            continue
        top = path.split("/", 1)[0].lower()
        if top in EXCLUDED_ROOTS:
            continue
        if not needle or needle in path.lower():
            agents.append(path)
    return sorted(agents)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Install Agency Agents into .agents/skills/ and .cursor/rules/.")
    parser.add_argument("agents", nargs="*", help="Agent IDs (<category>/<slug>.md) or GitHub URLs")
    parser.add_argument("--root", type=Path, default=None, help="Target repository root")
    parser.add_argument("--force", action="store_true", help="Overwrite existing SKILL.md / .mdc files")
    parser.add_argument("--list", nargs="?", const="", default=None, metavar="QUERY", help="List available upstream agents")
    parser.add_argument("--ref", default=DEFAULT_REF, help="Catalog branch, tag, or commit SHA (default: main); resolved to a SHA and recorded in the marker")
    args = parser.parse_args(argv)

    if args.list is not None:
        try:
            for item in list_catalog(args.list, ref=resolve_ref(args.ref)):
                print(item)
            return 0
        except (urllib.error.URLError, json.JSONDecodeError, ValueError) as exc:
            print(f"ERROR: Could not fetch catalog ({TREE_API_BASE}{args.ref}): {exc}", file=sys.stderr)
            return 1

    if not args.agents:
        parser.print_help()
        return 1

    try:
        sha = resolve_ref(args.ref)  # once, so every agent in this run records the same commit
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    repo_root = args.root.resolve() if args.root else detect_repo_root()
    exit_code = 0
    for agent in args.agents:
        try:
            res = install_agent(agent, repo_root=repo_root, force=args.force, ref=sha)
            print(f"[{res['status'].upper()}] {res['slug']} -> {res['skill']} & {res['rule']}")
        except (ValueError, urllib.error.URLError) as exc:
            print(f"ERROR installing '{agent}': {exc}", file=sys.stderr)
            exit_code = 1
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
