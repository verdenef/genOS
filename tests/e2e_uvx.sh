#!/usr/bin/env bash
# End-to-end check of the built wheel: uvx install, root and sidecar init, doctor, update.
# Usage (repository root, after `uv build`): bash tests/e2e_uvx.sh [PYTHON_VERSION]
set -euo pipefail
py="${1:-3.9}"
expected="$(sed -n 's/^> \*\*Framework Version:\*\* *\([0-9.]*\).*/\1/p' AGENTS.md)"
name="genos_cli-${expected}-py3-none-any.whl"
test -f "dist/$name" || { echo "dist/$name not found; run uv build" >&2; exit 1; }
wheel="$(cd dist && (pwd -W 2>/dev/null || pwd))/$name"   # Windows path under Git Bash
root=""; side=""
trap 'rm -rf "$root" "$side"' EXIT
genos() { uvx --python "$py" --from "$wheel" genos "$@"; }
run_py() { uv run --no-project --python "$py" python "$@"; }

# Capture output before grep: `cmd | grep -q` can fail under pipefail when grep exits early.
out="$(genos --version)"; grep -q "genOS $expected" <<<"$out"
out="$(uvx --python "$py" --from "$wheel" genos-cli --version)"; grep -q "genOS $expected" <<<"$out"

root="$(mktemp -d)"
(
  cd "$root"
  genos init
  genos doctor
  run_py guides/scripts/doctor.py brain --template
  for f in CLAUDE.md .cursor/rules/genos.mdc .agents/skills/ponytail/SKILL.md; do test -f "$f"; done
)

side="$(mktemp -d)"
(
  cd "$side"
  genos init --sidecar
  genos doctor
  run_py genOS/guides/scripts/doctor.py genOS/brain --template
  grep -q "genOS/AGENTS.md" AGENTS.md
  for f in genOS/.gitignore CLAUDE.md .cursor/rules/genos.mdc .agents/skills/ponytail/SKILL.md; do test -f "$f"; done
  out="$(genos update --yes)"; grep -q "Already up to date" <<<"$out"
)
echo "e2e OK (Python $py)"
