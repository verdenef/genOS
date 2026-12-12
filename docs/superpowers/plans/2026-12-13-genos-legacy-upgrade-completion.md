# genOS Legacy Upgrade Completion Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A genOS 3.x project finishes upgrading to 4.1 by typing `update` (or running `uvx genos-cli@latest update`), with no manual changelog steps: every kernel file arrives, the sidecar `.gitignore` stops hiding the kernel from git, and the brain is repaired.

**Why (human-approved 2026-12-13, `TASK-004` in `brain/40_BACKLOG.md`):** Up to 3.3 the update protocol lived inside each project's own `AGENTS.md`. A 3.x user who types `update` runs that outdated protocol:
- The 3.2 file list omits `CHANGELOG.md`, `templates/`, `integrations/`, and everything added since (`guides/scripts/doctor.py`, `hook.py`, `guides/prompts/doctor.md`).
- Every updater shields the sidecar `genOS/.gitignore`. Before 3.3 (DEC-014) it ignored everything except `brain/`, so the kernel was never committed and fresh clones get a brain with no `AGENTS.md` or `guides/`.
- Brain schema migration (3.2 → schema 3) is a manual changelog step.
- `genos update` refuses installs without a Framework Version line (3.0/3.1).

Upstream text reaches an old install only through files its own updater copies and then rereads. Every 3.x updater copies the new `AGENTS.md` and rereads it in its final step (verified for 3.2 `b11122f` and 3.3 `fadcc26`), so `AGENTS.md` carries a check that sends the agent to the **upstream** `update.md` for a second, complete pass. v1/v2 installs are out of scope (human decision).

**Architecture:** Three layers, each catching what the previous misses:
1. `AGENTS.md` BOOT step 1 validates that 4.x kernel files exist; if not, the agent runs the upstream `guides/prompts/update.md` (never the possibly stale local copy).
2. `doctor.py` (copied by 3.3+ updaters, run at every SHUTDOWN) reports `NOTICE: genOS upgrade incomplete` and `NOTICE: …/.gitignore predates DEC-014`; `--fix` appends the missing allowlist lines to a sidecar `.gitignore`, keeping custom lines.
3. `genos update` recognises 3.0/3.1 kernels (`# genOS Kernel` heading, no version line) as `3.1 or older` and syncs them.

**Tech Stack:** Python ≥ 3.9 stdlib, unittest run by pytest, bash e2e (`tests/e2e_uvx.sh`), Markdown protocols.

## Global Constraints

- Framework Version stays **4.1** (main advertises 4.1 but it is not yet tagged or on PyPI). Do not bump it.
- BOOT overhead must stay ≤ 32 KiB: run `python guides/scripts/doctor.py brain --budget` after any `brain/` or `AGENTS.md` edit (it was 31,179 bytes before this plan).
- Do not add marker strings listed in `guides/scripts/test_kernel_layout.py` `HOMES` to `AGENTS.md`, `README.md`, or other `guides/*.md` files; the update protocol's home stays `guides/prompts/update.md` (DEC-015).
- Brain-internal links use Obsidian wikilinks (`[[30_DECISIONS|DEC-017]]`).
- Preserve each edited file's line endings (several files are CRLF).
- `doctor.py --fix` stays lossless: it only appends allowlist lines, never removes or reorders a user's `.gitignore` lines.
- `genos update` still never writes `brain/` or the sidecar `.gitignore`; only `doctor --fix` (an explicit user/agent action) appends to the `.gitignore`.
- Pushing and tagging are human-approved actions; stop and ask.

## File Structure

| File | Responsibility |
|------|----------------|
| `guides/scripts/doctor.py` (modify) | `upgrade_notices`, `sidecar_gitignore_gaps`, `--fix` allowlist append |
| `guides/scripts/test_doctor.py` (modify) | Tests for the above |
| `src/genos_cli/kernel.py`, `scaffold.py`, `update.py` (modify) | `LEGACY`, `install_version`, legacy-aware `version_key` / `find_install` |
| `tests/test_kernel.py`, `tests/test_scaffold.py`, `tests/test_update.py`, `tests/test_cli.py` (modify) | Legacy tests |
| `tests/e2e_uvx.sh` (modify) | Legacy sidecar scenario |
| `AGENTS.md` (modify) | BOOT step 1 kernel-completeness check; one Commands sentence |
| `guides/prompts/update.md`, `guides/prompts/doctor.md`, `.agents/skills/genos-update/SKILL.md`, `.cursor/rules/genos-update.mdc` (modify) | Protocol text |
| `CHANGELOG.md`, `README.md`, `guides/guide.md` (modify) | 4.1 notes and upgrade docs |
| `brain/30_DECISIONS.md`, `brain/40_BACKLOG.md`, `brain/systems/Updater.md` (modify) | DEC-017, TASK-004 done, Updater responsibility |

---

### Task 1: `doctor.py` reports unfinished upgrades and repairs the sidecar `.gitignore`

**Files:** Modify `guides/scripts/doctor.py`, `guides/scripts/test_doctor.py`

**Interfaces (produces, in `doctor`):** `UPGRADE_MARKERS: tuple[str, ...]`, `KERNEL_HEADING = "# genOS Kernel"`, `genos_dir(brain: Path) -> Path | None`, `sidecar_gitignore_gaps(genos: Path) -> list[str]`, `upgrade_notices(brain: Path) -> list[str]`; `fix(brain)` also appends sidecar allowlist lines; `main` prints each notice as `NOTICE: <text>` (not in `--template` mode). Notice texts must contain `genOS upgrade incomplete` and `predates DEC-014` (Task 4's e2e greps them).

- [ ] **Step 1: Write the failing tests** — append to `guides/scripts/test_doctor.py`:

```python
import shutil  # add to the imports at the top if not already present

REPO = SCRIPTS_DIR.parents[1]
OLD_SIDECAR_IGNORE = "# Ignore all genOS framework scaffolding in downstream projects\n/*\n\n!/brain/\n!/.gitignore\ncustom-cache/\n"


class TestUpgradeNotices(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.genos = Path(self._tmp.name).resolve() / "genOS"
        shutil.copytree(REPO / "templates" / "brain", self.genos / "brain")
        (self.genos / "AGENTS.md").write_text("# genOS Kernel\n\n> **Framework Version:** 4.1\n", encoding="utf-8")
        for rel in doctor.UPGRADE_MARKERS:
            src = REPO / rel
            dst = self.genos / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dst)
        self.brain = self.genos / "brain"

    def tearDown(self):
        self._tmp.cleanup()

    def test_complete_kernel_has_no_notices(self):
        self.assertEqual(doctor.upgrade_notices(self.brain), [])

    def test_no_kernel_agents_md_means_no_notices(self):
        (self.genos / "AGENTS.md").write_text("# My project agents\n", encoding="utf-8")
        (self.genos / "CHANGELOG.md").unlink()
        self.assertEqual(doctor.upgrade_notices(self.brain), [])

    def test_missing_kernel_files_are_reported(self):
        (self.genos / "guides" / "prompts" / "doctor.md").unlink()
        shutil.rmtree(self.genos / "templates")
        notices = doctor.upgrade_notices(self.brain)
        self.assertEqual(len(notices), 1)
        self.assertIn("genOS upgrade incomplete", notices[0])
        self.assertIn("guides/prompts/doctor.md", notices[0])
        self.assertIn("templates/brain/20_PROGRESS.yaml", notices[0])
        self.assertIn("update.md", notices[0])

    def test_old_sidecar_gitignore_is_reported_and_fixed(self):
        (self.genos / ".gitignore").write_text(OLD_SIDECAR_IGNORE, encoding="utf-8")
        gaps = doctor.sidecar_gitignore_gaps(self.genos)
        self.assertIn("!/AGENTS.md", gaps)
        self.assertIn("!/guides/", gaps)
        self.assertNotIn("!/brain/", gaps)
        self.assertTrue(any("predates DEC-014" in n for n in doctor.upgrade_notices(self.brain)))
        changes = doctor.fix(self.brain)
        self.assertTrue(any(".gitignore" in c and "git add genOS/" in c for c in changes), changes)
        text = (self.genos / ".gitignore").read_text(encoding="utf-8")
        self.assertTrue(text.startswith(OLD_SIDECAR_IGNORE))
        self.assertIn("\n!/guides/\n", text)
        self.assertEqual(doctor.sidecar_gitignore_gaps(self.genos), [])
        self.assertEqual(doctor.fix(self.brain), [])  # idempotent
        self.assertEqual(doctor.upgrade_notices(self.brain), [])

    def test_crlf_gitignore_stays_crlf(self):
        (self.genos / ".gitignore").write_bytes(OLD_SIDECAR_IGNORE.replace("\n", "\r\n").encode("utf-8"))
        doctor.fix(self.brain)
        raw = (self.genos / ".gitignore").read_bytes()
        self.assertNotIn(b"\n", raw.replace(b"\r\n", b""))

    def test_root_style_gitignore_is_left_alone(self):
        (self.genos / ".gitignore").write_text("__pycache__/\n", encoding="utf-8")
        self.assertEqual(doctor.sidecar_gitignore_gaps(self.genos), [])
        self.assertEqual(doctor.fix(self.brain), [])

    def test_main_prints_notices_and_still_passes(self):
        (self.genos / ".gitignore").write_text(OLD_SIDECAR_IGNORE, encoding="utf-8")
        out = io.StringIO()
        with redirect_stdout(out):
            code = doctor.main([str(self.brain)])
        self.assertEqual(code, 0, out.getvalue())
        self.assertIn("NOTICE: genOS/.gitignore predates DEC-014", out.getvalue())

    def test_template_mode_prints_no_upgrade_notices(self):
        (self.genos / "guides" / "prompts" / "doctor.md").unlink()
        out = io.StringIO()
        with redirect_stdout(out):
            doctor.main([str(self.brain), "--template"])
        self.assertNotIn("upgrade incomplete", out.getvalue())
```

- [ ] **Step 2: Run to verify RED** — `python -m pytest guides/scripts/test_doctor.py -q` → failures with `AttributeError: module 'doctor' has no attribute 'UPGRADE_MARKERS'`.

- [ ] **Step 3: Implement** — in `guides/scripts/doctor.py`, after the existing constants add:

```python
KERNEL_HEADING = "# genOS Kernel"
# Files every 4.x kernel ships; an older (3.x) updater that stopped early leaves some out (DEC-017).
UPGRADE_MARKERS = (
    "CHANGELOG.md",
    "guides/prompts/update.md",
    "guides/prompts/doctor.md",
    "guides/scripts/hook.py",
    "integrations/agency_agents.md",
    "templates/brain/20_PROGRESS.yaml",
    "templates/sidecar.gitignore",
)
```

Before `def _read_raw` (or anywhere after `has_discovery_dirs`), add:

```python
def genos_dir(brain: Path) -> Path | None:
    """The directory holding brain/, when it also holds a genOS kernel AGENTS.md (not a pointer)."""
    genos = brain.resolve().parent
    agents = genos / "AGENTS.md"
    if not agents.is_file():
        return None
    text = agents.read_text(encoding="utf-8", errors="replace").lstrip("﻿")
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
```

In `fix(brain)`, before `return changes`:

```python
    genos = genos_dir(brain)
    if genos is not None:
        changes += _fix_sidecar_gitignore(genos)
```

In `main`, right after the `NOTICE: roster check skipped` block and before `if issues:`:

```python
    if not args.template:
        for notice in upgrade_notices(args.brain):
            print(f"NOTICE: {notice}")
```

Update the `--fix` argparse help to: `"Apply mechanical repairs (missing keys, null lists, bare decision links, sidecar .gitignore allowlist) before validating"`.

- [ ] **Step 4: Run to verify GREEN** — `python -m pytest guides/scripts -q` → 0 failures; `python guides/scripts/doctor.py brain` → `OK:` with no `NOTICE: genOS upgrade` line (this repository is a complete root install); `python guides/scripts/doctor.py templates/brain --template` → `OK:`; `uv run --no-project --python 3.9 --with pytest python -m pytest guides/scripts -q` → 0 failures.

- [ ] **Step 5: Commit**

```bash
git add guides/scripts/doctor.py guides/scripts/test_doctor.py
git commit -m "feat(doctor): report unfinished 3.x upgrades and repair the sidecar .gitignore allowlist"
```

---

### Task 2: `genos` CLI accepts genOS 3.0/3.1 installs

**Files:** Modify `src/genos_cli/kernel.py`, `src/genos_cli/scaffold.py`, `src/genos_cli/update.py`, `tests/test_kernel.py`, `tests/test_scaffold.py`, `tests/test_update.py`, `tests/test_cli.py`

**Interfaces:** Produces `kernel.LEGACY = "3.1 or older"`, `kernel.KERNEL_HEADING = "# genOS Kernel"`, `kernel.install_version(agents_md: Path) -> str | None` (Framework Version, else `LEGACY` for a file whose first line is `# genOS Kernel`, else `None`); `version_key(LEGACY) == (0,)`; `find_install` uses `install_version`. `UpdatePlan.installed` may be `LEGACY`.

- [ ] **Step 1: Write the failing tests**

Append to `tests/test_kernel.py` (class `TestKernel`):

```python
    def test_install_version_recognises_a_legacy_kernel(self):
        with tempfile.TemporaryDirectory() as tmp:
            agents = Path(tmp) / "AGENTS.md"
            agents.write_text("# genOS Kernel\n\nEvery AI agent in this repository must follow this file.\n", encoding="utf-8")
            self.assertEqual(kernel.install_version(agents), kernel.LEGACY)
            agents.write_text("# My project agents\n", encoding="utf-8")
            self.assertIsNone(kernel.install_version(agents))
            self.assertEqual(kernel.install_version(REPO / "AGENTS.md"), kernel.framework_version(REPO / "AGENTS.md"))

    def test_legacy_sorts_before_every_release(self):
        self.assertLess(kernel.version_key(kernel.LEGACY), kernel.version_key("3.2"))

    def test_find_install_finds_a_legacy_sidecar(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "genOS").mkdir()
            (root / "genOS" / "AGENTS.md").write_text("# genOS Kernel\n", encoding="utf-8")
            self.assertEqual(kernel.find_install(root), root / "genOS")
```

Append to `tests/test_scaffold.py` (class `TestInit`):

```python
    def test_init_over_legacy_install_is_refused(self):
        (self.root / "genOS").mkdir()
        (self.root / "genOS" / "AGENTS.md").write_text("# genOS Kernel\n", encoding="utf-8")
        with self.assertRaisesRegex(GenosError, "3.1 or older already exist"):
            scaffold.init(self.root, sidecar=True)
```

In `tests/test_update.py`, replace `test_pre_3_2_install_points_to_chat_update` with:

```python
    def test_legacy_kernel_is_planned_and_upgraded(self):
        (self.genos / "AGENTS.md").write_text("# genOS Kernel\n\nold 3.1 kernel\n", encoding="utf-8")
        plan = update.plan_update(self.root)
        self.assertEqual(plan.installed, kernel.LEGACY)
        self.assertEqual(self.dsts(plan)[self.genos / "AGENTS.md"], "changed")
        update.apply_update(plan)
        self.assertEqual(update.plan_update(self.root).installed, plan.bundled)

    def test_non_genos_agents_md_points_to_init(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "AGENTS.md").write_text("# My project agents\n", encoding="utf-8")
            with self.assertRaisesRegex(GenosError, "genos init"):
                update.plan_update(Path(tmp))
```

and add `from genos_cli import kernel` to its imports. In `TestChangelogSince` add:

```python
    def test_legacy_install_gets_every_release(self):
        notes = update.changelog_since(self.TEXT, kernel.LEGACY)
        self.assertIn("## 3.3", notes)
        self.assertIn("## 4.1", notes)
```

Append to `tests/test_cli.py` (class `TestCli`):

```python
    def test_update_upgrades_a_legacy_install(self):
        self.run_cli("init", "--sidecar")
        agents = self.root / "genOS" / "AGENTS.md"
        agents.write_text("# genOS Kernel\n\nold 3.1 kernel\n", encoding="utf-8")
        code, out = self.run_cli("update", "--yes")
        self.assertEqual(code, 0, out)
        self.assertIn("genOS 3.1 or older is installed", out)
        self.assertEqual(framework_version(agents), framework_version(KERNEL / "AGENTS.md"))
```

- [ ] **Step 2: Run to verify RED** — `python -m pytest tests -q` → the new tests fail (`AttributeError: ... 'install_version'` / `'LEGACY'`, and the update/CLI legacy tests raise `GenosError: no genOS install`).

- [ ] **Step 3: Implement**

`src/genos_cli/kernel.py` — after `VERSION_RE` add:

```python
LEGACY = "3.1 or older"  # genOS 3.0/3.1 kernels predate the Framework Version line (added in 3.2)
KERNEL_HEADING = "# genOS Kernel"
```

after `framework_version` add:

```python
def install_version(agents_md: Path) -> str | None:
    """framework_version, else LEGACY for a 3.0/3.1 kernel (no version line), else None (pointer or other file)."""
    version = framework_version(agents_md)
    if version or not agents_md.is_file():
        return version
    text = agents_md.read_text(encoding="utf-8", errors="replace").lstrip("﻿")
    return LEGACY if text.startswith(KERNEL_HEADING) else None
```

replace `version_key`'s body with `return (0,) if version == LEGACY else tuple(int(part) for part in version.split("."))`, and in `find_install` replace `framework_version(candidate / "AGENTS.md")` with `install_version(candidate / "AGENTS.md")`.

`src/genos_cli/scaffold.py` — import `install_version` from `.kernel`; in `init`'s already-installed error use `install_version(existing / 'AGENTS.md')` instead of `framework_version(...)`.

`src/genos_cli/update.py` — import `install_version`; set `installed = install_version(genos / "AGENTS.md")`; change the no-install error to:

```python
        raise GenosError(
            f"no genOS install in {root} (looked for a genOS kernel AGENTS.md here and in genOS/). "
            "Run this from the repository root. New repository: `genos init`."
        )
```

- [ ] **Step 4: Run to verify GREEN** — `python -m pytest guides/scripts tests -q` and `uv run --no-project --python 3.9 --with pytest python -m pytest guides/scripts tests -q` → 0 failures.

- [ ] **Step 5: Commit**

```bash
git add src/genos_cli/kernel.py src/genos_cli/scaffold.py src/genos_cli/update.py tests/test_kernel.py tests/test_scaffold.py tests/test_update.py tests/test_cli.py
git commit -m "feat(cli): genos update upgrades genOS 3.0/3.1 installs"
```

---

### Task 3: Protocol text — the second pass

**Files:** Modify `AGENTS.md`, `guides/prompts/update.md`, `guides/prompts/doctor.md`, `.agents/skills/genos-update/SKILL.md`, `.cursor/rules/genos-update.mdc`

Judgment task (prose that old agents must follow literally; BOOT budget; one-home rule). Tests: `test_kernel_layout.py` and `doctor.py --budget`.

- [ ] **Step 1: `AGENTS.md` BOOT step 1.** Replace `1. Read this file (\`AGENTS.md\`)` with:

```markdown
1. Read this file (`AGENTS.md`)
   - VALIDATE: `<genos>/guides/prompts/update.md`, `guides/prompts/doctor.md`, `guides/scripts/doctor.py`, and `templates/brain/` exist. If any is missing, an older updater left the upgrade unfinished: tell the human, then run the `update` protocol from upstream `https://github.com/verdenef/genOS/blob/main/guides/prompts/update.md` (the local copy may be outdated) before anything else.
```

- [ ] **Step 2: `AGENTS.md` Commands.** After the sentence ending `it is the only home of that protocol's details (DEC-015).` add: ` If that file is missing, follow BOOT step 1.` Nothing else in `AGENTS.md` changes (Framework Version stays 4.1).

- [ ] **Step 3: `guides/prompts/update.md`.** Keep all existing structure and the `Post-Upgrade Doctor & Proof` heading. Make these edits, matching the file's tone:
  - In the italic *(Self-contained …)* note: this file also finishes a 3.x upgrade that an older updater left incomplete; agents finishing one must use this upstream file, not a local copy that may predate 4.0.
  - Phase 2 **Legacy Signals:** add 3.x signals: any `doctor.py` `NOTICE: genOS upgrade incomplete` file missing locally, and a sidecar `genOS/.gitignore` that starts with `/*` but lacks the `templates/sidecar.gitignore` allowlist lines (`!/AGENTS.md`, `!/guides/`, …; DEC-014).
  - Phase 2 **Short-Circuit:** only "up to date" if, additionally, `python <genos>/guides/scripts/doctor.py <genos>/brain` prints no `NOTICE: genOS upgrade incomplete` and no `predates DEC-014` line.
  - Phase 3 item 6 (Post-Sync Doctor Check): state that `doctor.py --fix` appends the missing DEC-014 allowlist lines to a sidecar `.gitignore` (custom lines kept; the only change ever made to that file), followed by `git add <genos>/` so the kernel is committed — listed here so the human approves it.
  - Phase 4 Strict Shielding: file sync still never overwrites or deletes the sidecar `.gitignore`; note the Phase 5 append as the approved exception.
  - Phase 5 step 1: after `--fix`, if it reported the `.gitignore` allowlist, run `git add <genos>/` and tell the human to commit it; if `NOTICE: genOS upgrade incomplete` remains, copy the listed files from upstream and re-run `doctor.py`.

- [ ] **Step 4: `guides/prompts/doctor.md`.** Extend the `--fix applies only mechanical, lossless repairs (…)` list with "missing DEC-014 allowlist lines in a sidecar `.gitignore`". After the `NOTICE: roster check skipped` sentence add: `NOTICE: genOS upgrade incomplete` means an older updater stopped early: run `update` from the upstream `guides/prompts/update.md`; `NOTICE: <genos>/.gitignore predates DEC-014` means fresh clones miss the kernel: run `--fix`, then `git add <genos>/`.

- [ ] **Step 5: Skill and rule.** In `.agents/skills/genos-update/SKILL.md` and `.cursor/rules/genos-update.mdc`, change `(self-contained, also for legacy \`v1\`/\`v2\` upgrades)` to `(self-contained, also for legacy \`v1\`/\`v2\` upgrades and for finishing 3.x upgrades an older updater left incomplete)`.

- [ ] **Step 6: Verify** — `python -m pytest guides/scripts tests -q` → 0 failures (includes `test_kernel_layout.py`); `python guides/scripts/doctor.py brain --budget` → `OK:` (report the overhead number); `python guides/scripts/doctor.py brain` → `OK:`.

- [ ] **Step 7: Commit**

```bash
git add AGENTS.md guides/prompts/update.md guides/prompts/doctor.md .agents/skills/genos-update/SKILL.md .cursor/rules/genos-update.mdc
git commit -m "feat(update): old installs finish upgrading in a second pass from the upstream protocol"
```

---

### Task 4: End-to-end legacy sidecar scenario

**Files:** Modify `tests/e2e_uvx.sh`

- [ ] **Step 1:** Add `legacy=""` to the `root=""; side=""` line and include `"$legacy"` in the `trap 'rm -rf …' EXIT`.

- [ ] **Step 2:** Before the final `echo "e2e OK (Python $py)"`, add:

```bash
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
```

- [ ] **Step 3: Verify** — `rm -rf dist && uv build && bash tests/e2e_uvx.sh 3.9` → `e2e OK (Python 3.9)`. Then prove the new block bites: temporarily comment out the `changes += _fix_sidecar_gitignore(genos)` line, rebuild, confirm the script fails, restore, rebuild, confirm it passes (do not commit the temporary change).

- [ ] **Step 4: Commit**

```bash
git add tests/e2e_uvx.sh
git commit -m "test(e2e): legacy 3.1 sidecar upgrade and .gitignore repair"
```

---

### Task 5: Release notes, docs, and brain records

**Files:** Modify `CHANGELOG.md`, `README.md`, `guides/guide.md`, `brain/30_DECISIONS.md`, `brain/40_BACKLOG.md`, `brain/systems/Updater.md`

- [ ] **Step 1: `CHANGELOG.md` 4.1.** Add this bullet after the `genos doctor / genos install-agent` bullet:

```markdown
- **Finishing 3.x upgrades:** a 3.x project's own updater uses its old file list and never fixes the sidecar `.gitignore`. The 4.1 `AGENTS.md` now checks at BOOT for kernel files every 4.x install has and, if any is missing, runs the upstream `update.md` for a second, complete pass. `doctor.py` reports `NOTICE: genOS upgrade incomplete` and a sidecar `.gitignore` that predates DEC-014 (it kept the kernel out of git, so fresh clones had no `AGENTS.md`); `--fix` appends the missing allowlist lines and keeps yours. `genos update` now also upgrades genOS 3.0/3.1 installs, which have no Framework Version line.
```

Replace the `### Upgrading from 4.0` body with:

```markdown
No brain changes. Run `uvx genos-cli@latest update` from your repository root, or type `update` in chat.

**From any 3.x version:** type `update` (or run the CLI). If your old updater stops early, the new `AGENTS.md` asks your agent for a second `update`, which adds the missing files, repairs the brain with `doctor.py --fix`, and fixes a sidecar `.gitignore`; then commit with `git add genOS/`. The older "Upgrading from" notes below are kept for reference; you no longer need to follow their steps by hand, apart from the optional ones.
```

- [ ] **Step 2: `README.md`.** Replace the sentence `**Upgrading from 3.3 or earlier?** Follow the [Upgrading from 3.3](CHANGELOG.md#upgrading-from-33) steps (and the 3.2 steps below them if you are on 3.2).` with `**Upgrading from any 3.x version?** Type \`update\`; if your old updater stops early, genOS asks for a second \`update\` that finishes the job (see the 4.1 notes in [\`CHANGELOG.md\`](CHANGELOG.md)).` Also change the heading `### Upgrading an Existing Project (\`v1\`, \`v2\`, or \`v3\`)` only if it would now be inaccurate (it is not; leave it).

- [ ] **Step 3: `guides/guide.md`.** Under `### Upgrading genOS`, after the first sentence add: `Upgrading from 3.x: if your old updater stops early, the new \`AGENTS.md\` asks for a second \`update\`, which finishes the upgrade, including the sidecar \`.gitignore\` (DEC-014).`

- [ ] **Step 4: DEC-017.** In `brain/30_DECISIONS.md` add the Index row after DEC-016 and the entry above `### DEC-016`:

```markdown
| DEC-017 | accepted | 2026-12-13 | Old Installs Finish Upgrading in a Second Pass |
```

```markdown
### DEC-017: Old Installs Finish Upgrading in a Second Pass
- **Status:** accepted
- **Date:** 2026-12-13
- **Reason:** Up to 3.3 the update protocol lived in each project's own `AGENTS.md`, so a 3.x install upgrades with an outdated file list, misses files added later, and never fixes the shielded sidecar `.gitignore`, which before [[30_DECISIONS|DEC-014]] kept the kernel out of git. Upstream reaches an old install only through files its updater copies and rereads, and every 3.x updater rereads the new `AGENTS.md`. Human-approved 2026-12-13; v1/v2 out of scope.
- **Impact:** `AGENTS.md` BOOT step 1 checks for 4.x kernel files and, if any is missing, runs the upstream `update.md`. `doctor.py` reports an incomplete upgrade and a pre-DEC-014 sidecar `.gitignore`; `--fix` appends the missing allowlist lines (custom lines kept). `genos update` accepts 3.0/3.1 kernels. Changelog upgrade steps become reference only.
- **Supersedes:** none
```

- [ ] **Step 5: Backlog and Updater.** In `brain/40_BACKLOG.md` move `TASK-004` from Todo to Done (append ` (done 2026-12-13, [[30_DECISIONS|DEC-017]])`). In `brain/systems/Updater.md` Responsibilities add: ``- Finish 3.x upgrades that an older updater left incomplete: BOOT kernel check, `doctor.py` upgrade notices, and the sidecar `.gitignore` allowlist repair ([[30_DECISIONS|DEC-017]]).``

- [ ] **Step 6: Verify** — `python -m pytest guides/scripts tests -q`; `python guides/scripts/doctor.py brain`; `python guides/scripts/doctor.py brain --budget` (report the number); `python guides/scripts/doctor.py templates/brain --template`; `rm -rf dist && uv build && bash tests/e2e_uvx.sh 3.9`. All must pass.

- [ ] **Step 7: Commit**

```bash
git add CHANGELOG.md README.md guides/guide.md brain/30_DECISIONS.md brain/40_BACKLOG.md brain/systems/Updater.md
git commit -m "chore(release): 4.1 notes, docs, and DEC-017 for finishing 3.x upgrades"
```

---

### Task 6: Review, optional live check, push (human-gated)

- [ ] **Step 1:** Flagship code review of the whole diff since the plan commit; fix findings; re-run Task 5 Step 6.
- [ ] **Step 2 (optional, ask the human first; costs tokens):** live old-protocol check by the coordinator. Build a scratch repository with a 3.2 sidecar: `git -C <genOS repo> archive b11122f` extracted into `<scratch>/genOS/` (delete its `brain/`, copy `templates/brain/` from that archive in its place), `genOS/.gitignore` from `git show dae46a9:templates/sidecar.gitignore`, `git init` and commit. Point the 3.2 protocol at this repository's working tree as the "local drop-in" upstream (its Phase 1 allows a human-provided path) and run `update` with a headless agent. Pass: after the agent finishes (including any second pass it triggers), `doctor.py genOS/brain` prints no `NOTICE: genOS upgrade` lines and `genOS/.gitignore` contains `!/guides/`.
- [ ] **Step 3:** Ask the human to approve `git push origin main` (this also pushes the earlier local commit `60d3fcf`). After the push, confirm the `genOS CI` run passes (`validate` on Ubuntu/Windows, `package` on Ubuntu/Windows/macOS).
- [ ] **Step 4:** SHUTDOWN (PROGRESS: clear `active_plan`/`working_on`; keep `current_milestone: M4` and its human-decision blocker). Remind the human of the pending PyPI trusted-publisher setup and `v4.1` tag.

## Completion Criteria

| Criterion | Evidence |
|---|---|
| A 3.x install reaching the new `AGENTS.md` is told to finish with the upstream `update.md` | `AGENTS.md` BOOT step 1 text; optional Task 6 live check |
| `doctor.py` detects an unfinished upgrade and a pre-DEC-014 sidecar `.gitignore`, and `--fix` repairs the `.gitignore` losslessly | `TestUpgradeNotices` in `guides/scripts/test_doctor.py` |
| `genos update` upgrades a 3.0/3.1 install | `test_legacy_kernel_is_planned_and_upgraded`, `test_update_upgrades_a_legacy_install`, e2e legacy block |
| Users no longer need manual changelog steps | CHANGELOG 4.1 notes, README, DEC-017 |
| CI green on all platforms | `genOS CI` run after the Task 6 push |
