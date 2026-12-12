#!/usr/bin/env bash
# End-to-end check of the built wheel: uvx install, root and sidecar init, doctor, update.
# Usage (repository root, after `uv build`): bash tests/e2e_uvx.sh [PYTHON_VERSION]
set -euo pipefail
py="${1:-3.9}"
expected="$(sed -n 's/^> \*\*Framework Version:\*\* *\([0-9.]*\).*/\1/p' AGENTS.md)"
name="genos_cli-${expected}-py3-none-any.whl"
test -f "dist/$name" || { echo "dist/$name not found; run uv build" >&2; exit 1; }
wheel="$(cd dist && (pwd -W 2>/dev/null || pwd))/$name"   # Windows path under Git Bash
root=""; side=""; legacy=""
trap 'rm -rf "$root" "$side" "$legacy"' EXIT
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
# A genOS 3.1 sidecar with the pre-DEC-014 .gitignore: update upgrades it, doctor --fix restores the allowlist.
legacy="$(mktemp -d)"
(
  cd "$legacy"
  genos init --sidecar
  printf '# genOS Kernel\n\nold 3.1 kernel\n' > genOS/AGENTS.md
  printf '/*\n!/brain/\n!/.gitignore\n' > genOS/.gitignore
  out="$(genos update --yes)"
  grep -q "genOS 3.1 or older is installed" <<<"$out"
  grep -q "predates DEC-014" <<<"$out"
  genos doctor --fix
  grep -qx '!/guides/' genOS/.gitignore
  out="$(genos doctor)"
  if grep -q "predates DEC-014" <<<"$out"; then echo "sidecar .gitignore was not repaired" >&2; exit 1; fi
)
echo "e2e OK (Python $py)"
