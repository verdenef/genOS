#!/usr/bin/env bash
# End-to-end check of the built wheel: uvx install, root and sidecar init, doctor, update.
# Usage (repository root, after `uv build`): bash tests/e2e_uvx.sh [PYTHON_VERSION]
set -euo pipefail
py="${1:-3.9}"
name="$(cd dist && ls genos_cli-*.whl | head -n 1)"
wheel="$(cd dist && (pwd -W 2>/dev/null || pwd))/$name"   # Windows path under Git Bash
expected="$(sed -n 's/^> \*\*Framework Version:\*\* *\([0-9.]*\).*/\1/p' AGENTS.md)"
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
  test -f CLAUDE.md && test -f .cursor/rules/genos.mdc && test -f .agents/skills/ponytail/SKILL.md
)

side="$(mktemp -d)"
(
  cd "$side"
  genos init --sidecar
  genos doctor
  run_py genOS/guides/scripts/doctor.py genOS/brain --template
  grep -q "genOS/AGENTS.md" AGENTS.md
  test -f genOS/.gitignore && test -f CLAUDE.md && test -f .cursor/rules/genos.mdc && test -f .agents/skills/ponytail/SKILL.md
  out="$(genos update --yes)"; grep -q "Already up to date" <<<"$out"
)
echo "e2e OK (Python $py)"
