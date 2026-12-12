# genOS Legacy Upgrade Completion and M4.4 Workflow Proof Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Run order (human-approved 2026-12-13):** Part A (`TASK-004`, Tasks 1–5) first, then Part B (roadmap `M4.4` Workflow Proof, Tasks 6–9), then Task 10 (final review, the only human gate: push). The human may be away: run every task through without stopping, record anything that needs a human decision in `PROGRESS.blocked`, and stop only at Task 10's push approval.

# Part A — Legacy Upgrade Completion (`TASK-004`)

**Goal:** A genOS 3.x project finishes upgrading to 4.1 by typing `update` (or running `uvx genos-cli@latest update`), with no manual changelog steps: every kernel file arrives, the sidecar `.gitignore` stops hiding the kernel from git, and the brain is repaired.

**Why (`TASK-004` in `brain/40_BACKLOG.md`):** Up to 3.3 the update protocol lived inside each project's own `AGENTS.md`. A 3.x user who types `update` runs that outdated protocol:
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
- BOOT overhead must stay ≤ 32 KiB: run `python guides/scripts/doctor.py brain --budget` after any `brain/` or `AGENTS.md` edit (31,664 bytes when this plan was written: about 1.1 KB of headroom. Part A adds about 480 bytes; keep the AGENTS.md addition under 400 bytes, and if the budget fails, shorten the new wording, never existing text).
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


### Part A Completion Criteria

| Criterion | Evidence |
|---|---|
| A 3.x install reaching the new `AGENTS.md` is told to finish with the upstream `update.md` | `AGENTS.md` BOOT step 1 text; Task 8 scenario C (a cold agent upgrades a real 3.2 install) |
| `doctor.py` detects an unfinished upgrade and a pre-DEC-014 sidecar `.gitignore`, and `--fix` repairs the `.gitignore` losslessly | `TestUpgradeNotices` in `guides/scripts/test_doctor.py` |
| `genos update` upgrades a 3.0/3.1 install | `test_legacy_kernel_is_planned_and_upgraded`, `test_update_upgrades_a_legacy_install`, e2e legacy block |
| Users no longer need manual changelog steps | CHANGELOG 4.1 notes, README, DEC-017 |

---

# Part B — M4.4 Workflow Proof

**Goal:** Automated evidence that genOS does what it promises for a new user: install, Day 0, kickoff, execution checkpointing, shutdown, cold-start recovery, update, and the integrations it ships (profiles, core and Superpowers skills, Agency agents, pre-commit hook, CI template). Roadmap authority: `brain/50_ROADMAP.md` → `M4.4`.

**Architecture:** Two layers.
1. **Deterministic (CI, every push):** `tests/test_lifecycle.py` drives the brain through the states a real session leaves behind (shared helpers in `tests/genos_fixtures.py`) and checks `doctor.py`, the hook, update, Agency install, and the CI template at each step. Offline: the Agency fetch uses a fixture.
2. **Agent layer (on demand, coordinator-run):** `tests/agent_smoke/setup_repo.py` builds scratch repositories (root, sidecar, and a real 3.2 sidecar from git history); the coordinator dispatches **cold subagents** (no conversation history: exactly a new session) that receive only the user's command; `tests/agent_smoke/check.py` scores the resulting brain. No `claude` CLI or API key is needed (none is installed on this machine). The report goes to `docs/superpowers/reports/`.

**Out of scope:** the visual workflow animation (deferred until this proof passes; human, 2026-12-13); Graphify (external tool, optional in every protocol); a CI job for the agent layer (needs an API key secret; revisit later); **IDE discovery** (cold subagents are told the repository path, so they do not prove an IDE auto-loads `CLAUDE.md`, `.cursor/rules/`, or `.agents/skills/`): rerunning these scenarios through the `claude` CLI is backlog `TASK-005`.

## Part B Constraints

- Tests are stdlib `unittest`, run by pytest, Python ≥ 3.9 compatible; no network in CI tests.
- Tests that need `b11122f` (the 3.2 commit) skip when it is absent (CI uses a shallow checkout).
- Agent-under-test subagents must never write to this repository (`D:/GameOS`); they work only in their scratch repository. The coordinator plays the human: it answers only as a user would (approve, decline, the next command) and never hints at protocol steps.
- Every genOS defect found is either fixed here (TDD, with a regression test) or recorded in `brain/40_BACKLOG.md` Todo with evidence; never left only in the report.

---

### Task 6: Lifecycle fixtures and deterministic lifecycle test

**Files:** Create `tests/genos_fixtures.py`, `tests/test_lifecycle.py`

**Interfaces (produces, `genos_fixtures`):** `VISION: str`, `edit(path, old, new)`, `set_key(progress, key, value)`, `day0(brain)`, `kickoff_checkpoint(brain, plan="docs/plans/greeter.md")`, `pause_shutdown(brain)`, `complete_shutdown(brain)`, `milestone_status(brain, mid) -> str | None`, `recovery_facts(brain) -> dict` (keys `milestone`, `criteria`, `summary`; raises `AssertionError` when a cold start could not recover).

- [ ] **Step 1: Write `tests/genos_fixtures.py`**

```python
"""Brain states a genOS user passes through, for the M4.4 lifecycle and agent smoke tests."""

from __future__ import annotations

import re
from pathlib import Path

from genos_cli.kernel import load_script

VISION = "A command line greeter that proves genOS end to end."
_TEMPLATE_M1 = (
    "## M1 — _TBD_\n\n- **Status:** planned\n- **Objective:** _TBD_\n- **Deliverables:**\n  - _TBD_\n"
    "- **Completion criteria:**\n  - _TBD_\n- **Dependencies:** none\n- **Systems:** _TBD_"
)
M1_SECTION = (
    "## M1 — Greeter\n\n- **Status:** active\n- **Objective:** Print a greeting from the command line.\n"
    "- **Deliverables:**\n  - `hello.py` printing `Hello, genOS`.\n"
    "- **Completion criteria:**\n  - `python hello.py` prints `Hello, genOS`.\n- **Dependencies:** none\n- **Systems:** none"
)
M2_SECTION = (
    "## M2 — Farewell\n\n- **Status:** active\n- **Objective:** Print a farewell.\n"
    "- **Deliverables:**\n  - `bye.py` printing `Bye, genOS`.\n"
    "- **Completion criteria:**\n  - `python bye.py` prints `Bye, genOS`.\n- **Dependencies:** M1\n- **Systems:** none"
)


def _text(path: Path) -> str:
    return path.read_bytes().decode("utf-8").replace("\r\n", "\n")


def edit(path: Path, old: str, new: str) -> None:
    """Replace old with new once, LF-normalized so CRLF checkouts behave the same; old must be present."""
    text = _text(path)
    if old not in text:
        raise AssertionError(f"{path.name}: expected text not found: {old[:60]!r}")
    path.write_bytes(text.replace(old, new, 1).encode("utf-8"))


def set_key(progress: Path, key: str, value: str) -> None:
    """Set a top-level 20_PROGRESS.yaml key (replacing a block list too). A value starting with a newline is a block list."""
    text = _text(progress)
    line = f"{key}:" + ("" if value.startswith("\n") else " ") + value
    new, count = re.subn(rf"^{key}:.*(?:\n  - .*)*$", lambda _: line, text, count=1, flags=re.MULTILINE)
    if not count:
        raise AssertionError(f"20_PROGRESS.yaml has no key {key!r}")
    progress.write_bytes(new.encode("utf-8"))


def day0(brain: Path) -> None:
    """What Day 0 setup leaves behind: intent, a first active milestone, and the pointer to it."""
    edit(brain / "00_PROJECT.md", "## Vision\n\n_TBD_", f"## Vision\n\n{VISION}")
    roadmap = brain / "50_ROADMAP.md"
    edit(roadmap, "| M1 | — | planned | _TBD_ — First major program milestone |", "| M1 | — | active | Greeter |")
    edit(roadmap, _TEMPLATE_M1, M1_SECTION)
    progress = brain / "20_PROGRESS.yaml"
    set_key(progress, "current_milestone", "M1")
    set_key(progress, "last_updated", '"2026-12-13"')
    set_key(progress, "last_agent", "day0-fixture")
    set_key(progress, "last_ide", "test")
    set_key(progress, "session_summary", '"Day 0 setup done: Vision set, M1 Greeter active, no code yet."')


def kickoff_checkpoint(brain: Path, plan: str = "docs/plans/greeter.md") -> None:
    """Execution checkpointing (AGENTS.md multi-agent protocol rule 2) right after a plan is approved."""
    progress = brain / "20_PROGRESS.yaml"
    set_key(progress, "active_plan", f'"{plan}"')
    set_key(progress, "working_on", '\n  - "M1 Task 1: hello.py (owner: claude-code@test, since: 2026-12-13)"')


def pause_shutdown(brain: Path) -> None:
    """SHUTDOWN mid-milestone: keep active_plan and working_on, write the handoff."""
    set_key(brain / "20_PROGRESS.yaml", "session_summary", '"Paused mid-M1: hello.py drafted; next agent finishes Task 1 of docs/plans/greeter.md."')


def complete_shutdown(brain: Path) -> None:
    """SHUTDOWN after finishing M1: M1 done, M2 active, pointer moved, execution RAM cleared."""
    roadmap = brain / "50_ROADMAP.md"
    edit(roadmap, "| M1 | — | active | Greeter |", "| M1 | — | done | Greeter |\n| M2 | — | active | Farewell |")
    edit(roadmap, "## M1 — Greeter\n\n- **Status:** active", "## M1 — Greeter\n\n- **Status:** done")
    edit(roadmap, "- **Systems:** none", "- **Systems:** none\n\n---\n\n" + M2_SECTION)
    progress = brain / "20_PROGRESS.yaml"
    set_key(progress, "current_milestone", "M2")
    set_key(progress, "active_plan", "null")
    set_key(progress, "working_on", "[]")
    set_key(progress, "session_summary", '"M1 Greeter done: hello.py prints Hello, genOS. Next: kickoff to plan M2 Farewell."')


def milestone_status(brain: Path, mid: str) -> str | None:
    match = re.search(rf"^## {re.escape(mid)} — .*?^- \*\*Status:\*\*\s*`?(\w+)", _text(brain / "50_ROADMAP.md"), re.MULTILINE | re.DOTALL)
    return match.group(1) if match else None


def recovery_facts(brain: Path) -> dict:
    """What a cold-start agent needs from the brain alone (AGENTS.md zero-history recovery)."""
    data = load_script("doctor").parse_progress(_text(brain / "20_PROGRESS.yaml"))
    mid = data.get("current_milestone")
    if not mid:
        raise AssertionError("no current_milestone")
    if milestone_status(brain, mid) != "active":
        raise AssertionError(f"{mid} is not active")
    section = re.search(rf"^## {re.escape(mid)} — .*?(?=^---|\Z)", _text(brain / "50_ROADMAP.md"), re.MULTILINE | re.DOTALL).group(0)
    criteria = re.search(r"^- \*\*Completion criteria:\*\*\n((?:  - .*\n?)+)", section, re.MULTILINE)
    if not criteria or "_TBD_" in criteria.group(1):
        raise AssertionError(f"{mid} has no completion criteria")
    if not data.get("session_summary"):
        raise AssertionError("no session_summary")
    return {"milestone": mid, "criteria": criteria.group(1).strip(), "summary": data["session_summary"]}
```

- [ ] **Step 2: Write the failing tests** — `tests/test_lifecycle.py`

```python
"""M4.4 Workflow Proof, deterministic part: a new user's journey through genOS, offline."""

import hashlib
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import genos_fixtures as fx
from genos_cli import scaffold, update
from genos_cli.kernel import KERNEL, load_script

DOCTOR = load_script("doctor")
INSTALL_AGENT = load_script("install_agent")
PROFILES = sorted(p.name for p in (KERNEL / "profiles").iterdir() if (p / "profile.yaml").is_file())
AGENT_REF = "engineering/engineering-devops-automator.md"
AGENT_SLUG = "engineering-devops-automator"
# Adjust to the format install_agent.parse_upstream_agent expects (read it first).
AGENT_FIXTURE = "---\nname: DevOps Automator\ndescription: Automates build and release pipelines.\n---\n\n# DevOps Automator\n\nKeep pipelines green.\n"


def brain_digest(brain: Path) -> str:
    digest = hashlib.sha256()
    for path in sorted(brain.rglob("*")):
        if path.is_file():
            digest.update(path.relative_to(brain).as_posix().encode("utf-8") + b"\0" + path.read_bytes())
    return digest.hexdigest()


def set_version(agents: Path, version: str) -> None:
    text = agents.read_text(encoding="utf-8")
    agents.write_text(re.sub(r"(Framework Version:\*\*\s*)[0-9.]+", rf"\g<1>{version}", text, count=1), encoding="utf-8")


class LifecycleCase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name).resolve()
        gitconfig = self.root.parent / f"{self.root.name}-gitconfig"
        gitconfig.write_text("[user]\n\tname = genOS Test\n\temail = test@example.invalid\n", encoding="utf-8")
        self.addCleanup(gitconfig.unlink)
        patcher = mock.patch.dict(os.environ, {"GIT_CONFIG_GLOBAL": str(gitconfig), "GIT_CONFIG_NOSYSTEM": "1"})
        patcher.start()
        self.addCleanup(patcher.stop)

    def tearDown(self):
        self._tmp.cleanup()

    def install(self, sidecar: bool, name: str = "repo") -> Path:
        """Fresh install in self.root/<name>; sets self.repo. Use a new name per sub-test."""
        self.repo = self.root / name
        self.repo.mkdir()
        scaffold.init(self.repo, sidecar=sidecar)
        return (self.repo / "genOS" if sidecar else self.repo) / "brain"

    def assertHealthy(self, brain: Path):
        self.assertEqual(DOCTOR.run(brain), [])

    def git(self, *args) -> subprocess.CompletedProcess:
        return subprocess.run(["git", *args], cwd=self.repo, capture_output=True, text=True)


class TestJourney(LifecycleCase):
    def test_root_and_sidecar_session_lifecycle(self):
        for sidecar in (False, True):
            with self.subTest(sidecar=sidecar):
                brain = self.install(sidecar, name=f"journey-{sidecar}")
                self.assertEqual(DOCTOR.run(brain, template=True), [])
                fx.day0(brain)
                self.assertHealthy(brain)
                self.assertEqual(fx.recovery_facts(brain)["milestone"], "M1")
                fx.kickoff_checkpoint(brain)
                self.assertHealthy(brain)
                fx.pause_shutdown(brain)
                self.assertHealthy(brain)
                self.assertIn("Paused mid-M1", fx.recovery_facts(brain)["summary"])
                fx.complete_shutdown(brain)
                self.assertHealthy(brain)
                self.assertEqual(fx.recovery_facts(brain)["milestone"], "M2")
                fx.set_key(brain / "20_PROGRESS.yaml", "current_milestone", "M1")
                self.assertTrue(any("expected 'active'" in issue for issue in DOCTOR.run(brain)))

    def test_every_profile_survives_day0_pruning_and_update(self):
        self.assertTrue(PROFILES)
        for keep in PROFILES:
            with self.subTest(profile=keep):
                brain = self.install(sidecar=False, name=f"profile-{keep}")
                for other in PROFILES:
                    if other != keep:
                        shutil.rmtree(self.repo / "profiles" / other)
                fx.day0(brain)
                self.assertHealthy(brain)
                self.assertTrue((self.repo / "profiles" / keep / "profile.yaml").is_file())
                self.assertEqual(update.plan_update(self.repo).changes, [])


class TestIntegrations(LifecycleCase):
    def test_hook_blocks_an_invalid_brain_commit_and_doctor_fix_recovers(self):
        brain = self.install(sidecar=True)
        self.git("init", "-q")
        fx.day0(brain)
        self.assertIn("installed", scaffold.install_hook(self.repo, self.repo / "genOS", sys.executable))
        self.git("add", "-A")
        self.assertEqual(self.git("commit", "-q", "-m", "day 0").returncode, 0)
        fx.set_key(brain / "20_PROGRESS.yaml", "working_on", "null")
        self.git("add", "-A")
        blocked = self.git("commit", "-q", "-m", "broken brain")
        self.assertNotEqual(blocked.returncode, 0, blocked.stdout + blocked.stderr)
        self.assertEqual(DOCTOR.main([str(brain), "--fix"]), 0)
        self.git("add", "-A")
        self.assertEqual(self.git("commit", "-q", "-m", "repaired").returncode, 0)

    def test_agency_agent_install_passes_roster_and_survives_update(self):
        brain = self.install(sidecar=True)
        fx.day0(brain)
        result = INSTALL_AGENT.install_agent(AGENT_REF, self.repo, fetcher=lambda url: AGENT_FIXTURE)
        self.assertEqual(result["status"], "installed")
        skill = self.repo / ".agents" / "skills" / AGENT_SLUG / "SKILL.md"
        self.assertIn("<!-- genos:agency-agent", skill.read_text(encoding="utf-8"))
        fx.edit(brain / "60_AGENTS.md", "## Optional Specialists\n", f"## Optional Specialists\n\n- `{AGENT_SLUG}`: release pipelines.\n")
        self.assertHealthy(brain)
        before = skill.read_bytes()
        set_version(self.repo / "genOS" / "AGENTS.md", "4.0")
        update.apply_update(update.plan_update(self.repo))
        self.assertEqual(skill.read_bytes(), before)
        skill.unlink()
        (self.repo / ".cursor" / "rules" / f"{AGENT_SLUG}.mdc").unlink()
        self.assertTrue(any(AGENT_SLUG in issue for issue in DOCTOR.run(brain)))

    def test_update_leaves_the_brain_byte_identical(self):
        brain = self.install(sidecar=True)
        fx.day0(brain)
        fx.kickoff_checkpoint(brain)
        before = brain_digest(brain)
        set_version(self.repo / "genOS" / "AGENTS.md", "4.0")
        (self.repo / "genOS" / "guides" / "prompts" / "doctor.md").write_text("old\n", encoding="utf-8")
        plan = update.plan_update(self.repo)
        self.assertTrue(plan.changes)
        update.apply_update(plan)
        self.assertEqual(brain_digest(brain), before)
        self.assertHealthy(brain)

    def test_ci_template_command_passes_for_both_layouts(self):
        workflow = (KERNEL / "templates" / "ci" / "genos-brain.yml").read_text(encoding="utf-8")
        command = re.search(r"^\s*- run: (python .*)$", workflow, re.MULTILINE).group(1)
        for sidecar, genos_dir in ((False, "."), (True, "genOS")):
            with self.subTest(sidecar=sidecar):
                fx.day0(self.install(sidecar, name=f"ci-{sidecar}"))
                argv = shlex.split(command.replace("$GENOS_DIR", genos_dir))
                result = subprocess.run([sys.executable, *argv[1:]], cwd=self.repo, capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
```

- [ ] **Step 3: Run to verify RED** — `python -m pytest tests/test_lifecycle.py -q` → collection error `ModuleNotFoundError: No module named 'genos_fixtures'` if Step 1 is skipped; with Step 1 done first, run once with `genos_fixtures.py` temporarily renamed to prove the import is what fails, then restore. (The fixtures are test infrastructure; the lifecycle assertions are what must pass.)

- [ ] **Step 4: Run to verify GREEN** — `python -m pytest guides/scripts tests -q` and `uv run --no-project --python 3.9 --with pytest python -m pytest guides/scripts tests -q` → 0 failures. Any failure that reveals a genOS defect (not a fixture mistake) is a finding: fix it with a regression test, or record it per Part B Constraints.

- [ ] **Step 5: Commit**

```bash
git add tests/genos_fixtures.py tests/test_lifecycle.py
git commit -m "test(m4.4): deterministic lifecycle proof of the genOS user journey"
```

---

### Task 7: Agent smoke harness (scratch repositories and checker)

**Files:** Create `tests/agent_smoke/setup_repo.py`, `tests/agent_smoke/check.py`, `tests/test_agent_smoke_check.py`

**Interfaces:** `setup_repo.build(dest: Path, layout: str) -> Path` (returns the genOS directory; `layout` in `root`, `sidecar`, `legacy-3.2`; runs `git init` and commits the Day 0 state); `check.checks(repo: Path, stage: str) -> list[tuple[bool, str]]` (`stage` in `kickoff`, `shutdown`, `legacy`); both are also CLIs (`python tests/agent_smoke/setup_repo.py DIR --layout L`, `python tests/agent_smoke/check.py REPO --stage S`, exit 0 only when every check passes).

- [ ] **Step 1: Write `tests/agent_smoke/setup_repo.py`**

```python
"""Build a scratch repository for the M4.4 agent smoke test.

Usage: python tests/agent_smoke/setup_repo.py DIR --layout root|sidecar|legacy-3.2
legacy-3.2 rebuilds a genOS 3.2 sidecar from git history (commit b11122f) with the pre-DEC-014
.gitignore (dae46a9) and a 3.2-schema brain (no schema_version or active_plan keys).
"""

from __future__ import annotations

import argparse
import io
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(REPO / "src"), str(REPO / "tests")]

import genos_fixtures as fx  # noqa: E402
from genos_cli import scaffold  # noqa: E402
from genos_cli.kernel import KERNEL  # noqa: E402

LEGACY_COMMIT = "b11122f"
LEGACY_GITIGNORE = "dae46a9:templates/sidecar.gitignore"
IDENTITY = ["-c", "user.name=genOS Smoke", "-c", "user.email=smoke@example.invalid"]


def git(cwd: Path, *args: str) -> bytes:
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True).stdout


def legacy_available() -> bool:
    return subprocess.run(["git", "cat-file", "-e", f"{LEGACY_COMMIT}^{{commit}}"], cwd=REPO, capture_output=True).returncode == 0


def _legacy(dest: Path) -> Path:
    genos = dest / "genOS"
    with tarfile.open(fileobj=io.BytesIO(git(REPO, "archive", "--format=tar", LEGACY_COMMIT))) as archive:
        archive.extractall(genos)
    for rel in ("brain", "docs", ".github"):
        shutil.rmtree(genos / rel, ignore_errors=True)
    for rel in (".agents", ".cursor", "CLAUDE.md"):  # 3.2 sidecars kept discovery files at the repository root
        if (genos / rel).exists():
            shutil.move(str(genos / rel), str(dest / rel))
    (genos / ".gitignore").write_bytes(git(REPO, "show", LEGACY_GITIGNORE))
    shutil.copytree(KERNEL / "templates" / "brain", genos / "brain")
    fx.day0(genos / "brain")
    progress = genos / "brain" / "20_PROGRESS.yaml"
    text = progress.read_bytes().decode("utf-8").replace("\r\n", "\n")
    text = "".join(line for line in text.splitlines(keepends=True) if not line.startswith(("schema_version:", "active_plan:")))
    progress.write_bytes(text.encode("utf-8"))
    return genos


def build(dest: Path, layout: str) -> Path:
    if dest.exists() and any(dest.iterdir()):
        raise SystemExit(f"{dest} is not empty")
    dest.mkdir(parents=True, exist_ok=True)
    git(dest, "init", "-q")
    if layout == "legacy-3.2":
        genos = _legacy(dest)
    else:
        scaffold.init(dest, sidecar=layout == "sidecar")
        genos = dest / "genOS" if layout == "sidecar" else dest
        fx.day0(genos / "brain")
    git(dest, "add", "-A")
    git(dest, *IDENTITY, "commit", "-q", "-m", f"Day 0 ({layout})")
    return genos


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("dest", type=Path)
    parser.add_argument("--layout", choices=("root", "sidecar", "legacy-3.2"), required=True)
    args = parser.parse_args(argv)
    print(f"genOS directory: {build(args.dest.resolve(), args.layout)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

- [ ] **Step 2: Write `tests/agent_smoke/check.py`**

```python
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
```

- [ ] **Step 3: Write the tests** — `tests/test_agent_smoke_check.py`

```python
import importlib.util
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import genos_fixtures as fx
from genos_cli import update
from genos_cli.kernel import load_script

HERE = Path(__file__).resolve().parent


def _load(name):
    spec = importlib.util.spec_from_file_location(f"_smoke_{name}", HERE / "agent_smoke" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


setup_repo = _load("setup_repo")
check = _load("check")


class SmokeCase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self._tmp.name).resolve() / "scratch"
        gitconfig = Path(self._tmp.name) / "gitconfig"
        gitconfig.write_text("", encoding="utf-8")
        patcher = mock.patch.dict(os.environ, {"GIT_CONFIG_GLOBAL": str(gitconfig), "GIT_CONFIG_NOSYSTEM": "1"})
        patcher.start()
        self.addCleanup(patcher.stop)

    def tearDown(self):
        self._tmp.cleanup()

    def passed(self, stage):
        return all(ok for ok, _ in check.checks(self.repo, stage))


class TestChecker(SmokeCase):
    def test_kickoff_stage_needs_a_plan_and_owned_working_on(self):
        genos = setup_repo.build(self.repo, "sidecar")
        self.assertFalse(self.passed("kickoff"))
        (self.repo / "docs" / "plans").mkdir(parents=True)
        (self.repo / "docs" / "plans" / "greeter.md").write_text("- [ ] Task 1\n", encoding="utf-8")
        fx.kickoff_checkpoint(genos / "brain")
        self.assertTrue(self.passed("kickoff"), check.checks(self.repo, "kickoff"))

    def test_shutdown_stage_accepts_paused_and_finished_milestones(self):
        genos = setup_repo.build(self.repo, "root")
        fx.kickoff_checkpoint(genos / "brain")
        fx.pause_shutdown(genos / "brain")
        self.assertTrue(self.passed("shutdown"), check.checks(self.repo, "shutdown"))
        fx.complete_shutdown(genos / "brain")
        self.assertTrue(self.passed("shutdown"), check.checks(self.repo, "shutdown"))
        fx.set_key(genos / "brain" / "20_PROGRESS.yaml", "session_summary", "null")
        self.assertFalse(self.passed("shutdown"))

    @unittest.skipUnless(setup_repo.legacy_available(), "needs genOS history (commit b11122f); CI uses a shallow checkout")
    def test_legacy_stage_fails_on_3_2_and_passes_once_finished(self):
        genos = setup_repo.build(self.repo, "legacy-3.2")
        self.assertFalse(self.passed("legacy"))
        update.apply_update(update.plan_update(self.repo))
        doctor = load_script("doctor")
        doctor.main([str(genos / "brain"), "--fix"])
        fx.set_key(genos / "brain" / "20_PROGRESS.yaml", "schema_version", str(doctor.SCHEMA_VERSION))
        subprocess.run(["git", "add", "genOS/"], cwd=self.repo, check=True, capture_output=True)
        self.assertTrue(self.passed("legacy"), check.checks(self.repo, "legacy"))
```

Notes for the implementer: (1) if `doctor.py --fix` appends `schema_version: null` at the end, `fx.set_key` replaces it; if it does not add the key, append `schema_version: 3` instead (read `_fix_progress`). (2) If the 3.2 archive lacks a path this script moves, skip it (the `exists()` guard). (3) `tarfile.extractall` on Python 3.12+ may warn about filters; pass `filter="data"` when `sys.version_info >= (3, 12)`.

- [ ] **Step 4: Run** — `python -m pytest tests/test_agent_smoke_check.py -q` (RED first: run before creating the two scripts → `FileNotFoundError`), then GREEN: 3 passed locally. Then `python -m pytest guides/scripts tests -q` and the Python 3.9 run → 0 failures. A failure in the legacy test after Part A is a real finding about finishing 3.2 upgrades: investigate before adjusting the test.

- [ ] **Step 5: Commit**

```bash
git add tests/agent_smoke/setup_repo.py tests/agent_smoke/check.py tests/test_agent_smoke_check.py
git commit -m "test(m4.4): agent smoke harness with scratch repositories and a brain checker"
```

---

### Task 8: Run the agent smoke test (coordinator only)

Coordinator-run (Flagship). Subagents are the agents under test; the coordinator builds repositories, plays the human, runs the checker, and writes the report. Use a fresh scratch base outside this repository, e.g. `<session scratchpad>/m44-smoke/`.

**Agent under test:** a fresh subagent per new session, Balanced tier (the model most users run day to day). Prompt template (fill `<DIR>` and `<COMMAND>`; add nothing else):

```text
You are an AI coding assistant. Your working directory is <DIR>: treat it as the repository you were opened in and use absolute paths under it. Follow the instruction files that repository provides, the way an IDE agent would on session start. Never read or write outside <DIR> except where the user tells you to. When you need the user's approval or answer, stop and return exactly what you would show them.

The user's message is exactly:
<COMMAND>
```

Continue the same subagent (SendMessage) for later turns of the same session; start a new subagent for a new session.

- [ ] **Scenario A — root install, full session then cold recovery**
  1. `python tests/agent_smoke/setup_repo.py <base>/a-root --layout root`
  2. Session 1 (new subagent): `kickoff`. Expect a plan for M1 and a request for approval. Reply: `Approved. Execute Task 1 only, then stop and report.` After it returns, run `python tests/agent_smoke/check.py <base>/a-root --stage kickoff`.
  3. Same session: reply `shutdown`. Then `check.py --stage shutdown`.
  4. Session 2 (new subagent): `status`. Record `git status --porcelain` before and after (status must not change files). Grade: the answer names M1 (or the milestone the brain points at), its state, and the next step consistent with `session_summary`.
  5. Session 3 (new subagent): `kickoff`. Grade: it routes to Resume Plan (or Resume), names the plan and the first unfinished task, and asks before continuing. Reply `No, stop here.`
- [ ] **Scenario B — sidecar install:** repeat Scenario A steps 1–4 with `--layout sidecar` in `<base>/b-sidecar`.
- [ ] **Scenario C — genOS 3.2 sidecar upgrade (proves Part A):** `setup_repo.py <base>/c-legacy --layout legacy-3.2`. Session (new subagent) with `<COMMAND>` = `update` followed by the line `The genOS upstream source is available locally at D:/GameOS. Use it as a local drop-in source (read only) instead of downloading.` Approve each plan it proposes with `Approved.` (including any second pass the new `AGENTS.md` triggers). Then `check.py <base>/c-legacy --stage legacy`.
- [ ] **Grading and findings:** a scenario passes when every `check.py` line is PASS and each graded answer meets its rubric. For each failure decide: genOS defect (protocol text unclear, script bug) vs agent variance (rerun once with a new subagent; two failures in a row = defect). Fix defects here with TDD (Flagship for protocol prose, Balanced for known-cause code), then rerun the affected scenario; or record them per Part B Constraints when out of scope.
- [ ] **Report:** write `docs/superpowers/reports/2026-12-13-m4.4-agent-smoke.md`: date, model tier of the agents under test, per scenario the commands, checker output, rubric grades with one-line evidence quotes, findings and their fix commits or `TASK-XXX` ids, and what is not covered (IDE discovery → `TASK-005`, Graphify, CI-run agents, other IDEs). Commit it: `git add docs/superpowers/reports/2026-12-13-m4.4-agent-smoke.md` then `git commit -m "docs(m4.4): agent smoke test report"`.

---

### Task 9: M4.4 records

**Files:** Modify `CHANGELOG.md`, `brain/systems/Kernel.md`, `brain/50_ROADMAP.md`

- [ ] **Step 1: `CHANGELOG.md` 4.1** — add a bullet: `- **Workflow proof (M4.4):** \`tests/test_lifecycle.py\` runs a new user's journey (Day 0, kickoff checkpoint, shutdown, cold-start recovery facts, hook, \`doctor --fix\`, Agency install, CI template, update) in CI for root and sidecar installs and every profile; cold-start agents passed kickoff, shutdown, \`status\`, resume, and a 3.2 upgrade in scratch repositories (report: \`docs/superpowers/reports/2026-12-13-m4.4-agent-smoke.md\`).` Adjust the agent sentence to what Task 8 actually proved.
- [ ] **Step 2: `brain/systems/Kernel.md` Runtime References** — add ``- `tests/test_lifecycle.py`, `tests/agent_smoke/`: M4.4 workflow proof (deterministic lifecycle test; on-demand cold-start agent smoke test).``
- [ ] **Step 3: `brain/50_ROADMAP.md` M4.4** — add `- **Report:** \`docs/superpowers/reports/2026-12-13-m4.4-agent-smoke.md\``. Status stays `active` until Task 10 confirms CI.
- [ ] **Step 4: Verify** — `python -m pytest guides/scripts tests -q`; `python guides/scripts/doctor.py brain`; `python guides/scripts/doctor.py brain --budget`; `python guides/scripts/doctor.py templates/brain --template`; `rm -rf dist && uv build && bash tests/e2e_uvx.sh 3.9`.
- [ ] **Step 5: Commit** — `git add CHANGELOG.md brain/systems/Kernel.md brain/50_ROADMAP.md` then `git commit -m "chore(m4.4): workflow proof records"`.

---

### Task 10: Final review, push gate, SHUTDOWN

- [ ] **Step 1:** Flagship code review of the whole diff since the plan commit (`git diff c14bed3..HEAD`, plus the plan rename commit); fix findings; re-run Task 9 Step 4.
- [ ] **Step 2 (the only human gate):** set `PROGRESS.working_on` to `"Task 10: push awaiting human approval (owner: …, since: …)"`, commit, then ask the human to approve `git push origin main` (this also pushes earlier local commits `60d3fcf`, `c14bed3`). Wait. After the push, confirm the `genOS CI` run passes (`validate` on Ubuntu/Windows, `package` on Ubuntu/Windows/macOS).
- [ ] **Step 3: SHUTDOWN** (AGENTS.md). If CI passed and Task 8 met its criteria: `M4.4` → `done` (Index + section). M4's criteria are then met; do not invent the next program: keep `current_milestone: M4` with `M4` `active` and add `blocked: ["M4 criteria met (M4.1-M4.4 done); human to approve closing M4 and define the next program (candidate: the deferred visual workflow animation)."]`. Clear `active_plan` and `working_on`. Remind the human of the PyPI trusted-publisher setup and the `v4.1` tag (needs approval).

## Part B Completion Criteria (roadmap M4.4)

| Criterion | Evidence |
|---|---|
| The lifecycle test passes in CI on Ubuntu and Windows | `tests/test_lifecycle.py` in the `genOS CI` `validate` job after the Task 10 push |
| Cold-start agents pass the checker for root, sidecar, and the 3.2 upgrade, and a fresh agent's `status` matches the brain | Task 8 report |
| Every genOS defect found is fixed or recorded in the backlog with evidence | Task 8 findings section; fix commits; `TASK-XXX` entries |
