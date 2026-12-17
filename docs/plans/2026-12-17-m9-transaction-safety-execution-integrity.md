# M9 — genOS 4.4 Transaction Safety & Execution Integrity Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans (recommended) to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Fix the genOS 4.3 audit findings that hold up against the code, so that installs never write outside the project, a batch never reports work its commit does not contain, and autonomous scope checks fail closed.

**Architecture:** Deterministic checks stay in stdlib Python (`src/genos_cli/`, `guides/scripts/`); the batch protocol stays in its one home, `guides/prompts/workflow-batch.md`. No new commands, dependencies, Brain fields or state files, and no protocol text added to `AGENTS.md`.

**Tech Stack:** Python 3.9+ stdlib, `unittest` / `pytest`, Git plumbing, Markdown.

**Status:** approved by the human 2026-12-17 (via the execute command); progress is tracked by the checkboxes below.
**Source:** `docs/plans/GENOS_4.4_TRANSACTION_SAFETY_EXECUTION_INTEGRITY_PLAN.md` (external audit). This plan replaces it for execution.

## Audit revalidation (2026-12-17, commit 096927d)

Baseline on Windows 11, Python 3.14.0: 320 passed, 3 skipped.

| # | Audit finding | Verdict | Evidence | Action |
|---|---|---|---|---|
| 1 | Transaction writes escape the root (P0) | **Confirmed** | Temp-folder probes: writing and deleting through a junction changed and deleted an outside file; `..` did too. `genos init` with `.agents` linked elsewhere wrote 56 files outside the project, and `genos update` rewrote a file there. Cause: `FileTransaction` never compares a path with its root, and `apply_update` derives the root from the resolved destinations. Writing through a final symlink is confirmed by reading the code only (this machine cannot create symlinks). | Task 2 |
| 2 | Batch commits code, then edits the brain (P0) | **Confirmed** | `workflow-batch.md` Phase 3 step 1 commits code "before updating brain handoff state"; no later step commits the brain. | Task 6 |
| 3 | Scope is skipped when unmapped (P0) | **Partly** | `doctor.py --scope` already fails on unmapped files. The hole is in `workflow-batch.md` Step B, which lets the agent skip the check and record `scope: not run (unmapped)`. Also, no mode checks only the staged files. | Tasks 5, 6 |
| 4 | One matching owner is enough for a shared file (P1) | **Confirmed** | `check_scope` passes if `any(owner in scope_set ...)`. A system listing `src/` can therefore edit another system's `src/billing/`. | Task 5 |
| 5 | Hook install can displace the original hook (P1) | **Confirmed** | Injected write failure: `pre-commit` gone, only `pre-commit.genos-chained` left, so the user's hook silently stops running until a retry. | Task 4 |
| 6 | No recovery after a killed process (P1) | **Partly** | `update` already resumes when re-run, because `AGENTS.md` goes last. `init` does not: `AGENTS.md` goes first, so a killed `init` counts as installed, and `update` never adds the missing brain. Writes are also not atomic. | Task 3; journal deferred |
| 7 | Inventory needs stack profiles (P2) | **Partly** | `--coverage` silently ignores non-code files. `--scope` already sees every file type, so an unowned scene or prefab is caught when it changes. | Task 7; profiles deferred |
| 8 | Same-named agents cannot coexist (P2) | **Not a current problem** | None of the 318 `.md` files in the live catalog's eligible folders share a name, apart from 18 `integrations/**/README.md` files that are not agents. A collision is already refused safely (4.3). | Rejected |

## Decisions to approve

Approving this plan approves these four.

1. **A link that leaves the project is refused.** If someone deliberately links `.agents` or `genOS/` to a shared folder, `genos init` and `genos update` will now stop with a clear error and change nothing. *Alternative:* an opt-in flag; not proposed, since writing into another project's files is the bug itself. Links that stay inside the project (for example `CLAUDE.md` -> `AGENTS.md`) keep working.
2. **The most specific Runtime Reference owns a file; equally specific references mean it is shared, and every owner must be in scope (DEC-024).** This makes `--scope` stricter than 4.3 for shared files. The audit's four ownership classes are not added as a field: one owner, several owners and no owner already say the same thing.
3. **A batch stops before coding when its systems have no Runtime References covering the work.** Expect one extra approval on projects that were never digested. Supervised work is unaffected.
4. **Not built:**
   - *Transaction journal:* re-running the command recovers a killed `init` or `update` (proven by Task 3's tests). A journal would add a second, forgeable source of write instructions. Remaining risk: power loss or disk failure is not covered, and the docs will say so.
   - *Stack inventory profiles:* no reported case that `--scope` misses, and `doctor.py` has no YAML profile reader.
   - *Namespaced agent IDs:* no collision exists, and the change would force a roster migration.

## Governing rules (Hard Persona Gate)

Read for this plan:
- `.agents/skills/ponytail/SKILL.md`: "Does this feature need to exist at all?" (decision 4), but never cut trust boundaries, error handling or tests (Tasks 2-5).
- `.agents/skills/verification-before-completion/SKILL.md`: a regression test counts only after a red-green cycle, so every task has an explicit red step.
- `.agents/skills/writing-plans/SKILL.md`: exact paths, complete code, no placeholders.

**Workforce gap check:** no new specialist. Core TDD covers the Builder role and `requesting-code-review` covers QA. The missing security discipline is already queued as TASK-003; Task 2's review must specifically try to break containment.

## Global Constraints

- Python 3.9+ stdlib only; no new runtime dependencies.
- `python guides/scripts/doctor.py brain --budget` exits 0 (29459 of 32768 bytes before this plan).
- Each protocol keeps exactly one home (DEC-015, DEC-018); `guides/scripts/test_kernel_layout.py` stays green.
- `schema_version: 3`, Brain file formats, CLI flags and agent slugs do not change.
- Failing test first, then the fix, then one commit per task.
- Destructive tests run only in temporary directories.
- Do not claim more than is tested: rollback covers exceptions; re-running covers a killed process; nothing covers power loss or another process changing paths mid-write.

## How the diffs were checked

The diffs in Tasks 2-7 come from a prototype in a scratch clone of 096927d. They apply in order with `git apply`. If one does not apply, the code has changed since: re-read it and adapt, do not force it. This whole plan was also dry-run on a second clone: all diffs applied, 334 tests passed and 6 skipped, the budget was under the cap, and `--scope 096927d..HEAD` passed. Not run: `uv build`, `tests/e2e_uvx.sh`, the cold-reader trial, and anything on Linux. The diffs are verified on Windows only. The symlink and file-mode tests skip there and first run on the Ubuntu CI job, so Task 8 requires a green CI run before release.

---

### Task 1: Open milestone M9 in the brain

**Files:**
- Modify: `brain/50_ROADMAP.md`, `brain/30_DECISIONS.md`, `brain/20_PROGRESS.yaml`, `brain/40_BACKLOG.md`

- [x] **Step 1: Roadmap.** In the Index, set `M8` to `done` and add below `M8.2`:

```markdown
| M9 | — | active | genOS 4.4 Transaction Safety & Execution Integrity |
```

Append `` -> `M9` `` to the Suggested sequence. In the M8 section set `- **Status:** done` and add `- **Closed:** 2026-12-15: M8.1 and M8.2 done, BOOT budget passes, genos-cli 4.3 on PyPI (Release run 49423378392).` Append at the end of the file:

```markdown
---

## M9 — genOS 4.4 Transaction Safety & Execution Integrity

- **Status:** active
- **Objective:** Installs never write outside the project, a batch never reports work its commit does not contain, and autonomous scope checks fail closed.
- **Deliverables:**
  - `FileTransaction` refuses paths that leave the project root; writes are atomic and `genos init` / `genos update` can be re-run after a killed process.
  - `hook.py install` keeps the original hook active if installation fails.
  - `doctor.py --scope STAGED` and the shared-ownership rule ([[30_DECISIONS|DEC-024]]).
  - `workflow-batch.md` commits code, tests and brain together, never skips scope, and defines how to resume.
  - `--coverage` names the file types it does not inspect.
- **Completion criteria:**
  - Every confirmed finding in the plan's revalidation table has a regression test that failed on 4.3, and `python -m pytest guides/scripts tests -q` passes with 0 failures on Windows and on Ubuntu CI.
  - The cold-reader trial in Task 6 passes.
  - `doctor.py brain --budget` and `doctor.py templates/brain --template` exit 0.
  - `AGENTS.md` shows Framework Version `4.4`, `CHANGELOG.md` documents it, and genOS 4.4 is released.
- **Dependencies:** M8
- **Systems:** Kernel, Updater
- **Plan:** `docs/plans/2026-12-17-m9-transaction-safety-execution-integrity.md`
```

- [x] **Step 2: Decision.** Add the Index row `| DEC-024 | accepted | 2026-12-17 | File Ownership for Scope Checks, and One Commit per Batch Task |` and append to `## Decisions`:

```markdown
### DEC-024: File Ownership for Scope Checks, and One Commit per Batch Task
- **Status:** accepted
- **Date:** 2026-12-17
- **Reason:** 4.3 let one in-scope system authorize edits to files another system also owns, and let a batch commit code while its brain update stayed uncommitted.
- **Impact:**
  - The most specific Runtime Reference decides who owns a file. Systems that list it equally specifically share it, and all of them must be in `systems_in_scope`. A file nobody lists is not authorized.
  - In a batch, the scope check is mandatory and runs on the staged snapshot. A task is done only when one commit holds its code, tests and brain updates.
  - A transaction journal, stack inventory profiles and namespaced agent IDs were considered and not built (see the M9 plan).
- **Supersedes:** none
```

- [x] **Step 3: Backlog.** Move TASK-018 to `## Done` with `Done 2026-12-17 (absorbed into M9 Task 2; the symlink tests run on Ubuntu CI).` Add to `## Icebox`:

```markdown
- [TASK-020] Persistent transaction journal for `genos init` / `genos update`. Deferred in M9: re-running the command recovers a killed process. Reopen if a real interrupted install cannot be recovered that way. (ref: [[30_DECISIONS|DEC-024]])
- [TASK-021] Stack-specific inventory profiles for `doctor.py --coverage` (Unity scenes, prefabs, shaders). Deferred in M9: `--scope` already covers every file type and `--coverage` now names what it skips. Reopen with a real project where that is not enough. (ref: [[30_DECISIONS|DEC-024]])
```

- [x] **Step 4: Progress.** In `brain/20_PROGRESS.yaml` set `current_milestone: M9`, `active_plan: "docs/plans/2026-12-17-m9-transaction-safety-execution-integrity.md"`, `systems_in_scope: [Kernel, Updater]`, `blocked: []`, and `working_on` to `"M9 Task 2 (owner: <agent>@<ide>, since: <today>)"`. Remove the "BOOT budget headroom" known issue, whose figure is out of date.

- [x] **Step 5: Verify and commit**

```bash
python guides/scripts/doctor.py brain --budget
git add brain docs/plans/2026-12-17-m9-transaction-safety-execution-integrity.md
git commit -m "docs(m9): open genOS 4.4 milestone"
```
Expected: `OK: brain structural validation passed.` and an overhead total under 32768.

---

### Task 2: Keep every transaction write inside the project root

**Files:**
- Modify: `src/genos_cli/kernel.py` (`FileTransaction`), `src/genos_cli/update.py` (`UpdatePlan`, `plan_update`, `apply_update`)
- Test: `tests/test_kernel.py`, `tests/test_update.py`, `tests/genos_fixtures.py`

**Interfaces:**
- Produces: `FileTransaction._contained(requested: Path, resolved: Path) -> Path` (raises `GenosError`); `UpdatePlan.root: Path` as the first field; test helper `genos_fixtures.link_dir(target: Path, link: Path) -> None`.
- Removes: the `commonpath` root in `apply_update` and the test that pinned it. That root was computed from the already-resolved destinations, so it moved outside the project along with the link.

- [x] **Step 1: Write the failing tests**

````diff
diff --git a/tests/genos_fixtures.py b/tests/genos_fixtures.py
index 82918f6..b8db38a 100644
--- a/tests/genos_fixtures.py
+++ b/tests/genos_fixtures.py
@@ -2,7 +2,9 @@
 
 from __future__ import annotations
 
+import os
 import re
+import subprocess
 from pathlib import Path
 
 from genos_cli.kernel import load_script
@@ -25,6 +27,16 @@ M2_SECTION = (
 )
 
 
+def link_dir(target: Path, link: Path) -> None:
+    """A directory symlink, or a junction on Windows without the symlink privilege."""
+    try:
+        os.symlink(target, link, target_is_directory=True)
+    except OSError:
+        if os.name != "nt":
+            raise
+        subprocess.run(["cmd", "/c", "mklink", "/J", str(link), str(target)], check=True, capture_output=True)
+
+
 def _text(path: Path) -> str:
     return path.read_bytes().decode("utf-8").replace("\r\n", "\n")
 
diff --git a/tests/test_kernel.py b/tests/test_kernel.py
index e856fac..770c7d1 100644
--- a/tests/test_kernel.py
+++ b/tests/test_kernel.py
@@ -1,13 +1,67 @@
+import os
 import sys
 import tempfile
 import unittest
 from pathlib import Path
 
 from genos_cli import kernel
+from genos_fixtures import link_dir
 
 REPO = Path(__file__).resolve().parents[1]
 
 
+class TestTransactionContainment(unittest.TestCase):
+    def setUp(self):
+        self._tmp = tempfile.TemporaryDirectory()
+        self.addCleanup(self._tmp.cleanup)
+        base = Path(self._tmp.name).resolve()
+        self.root, self.outside = base / "root", base / "outside"
+        self.root.mkdir()
+        self.outside.mkdir()
+        self.sentinel = self.outside / "s.txt"
+        self.sentinel.write_bytes(b"ORIG")
+
+    def refused(self, action):
+        with self.assertRaisesRegex(kernel.GenosError, "outside"):
+            with kernel.FileTransaction(self.root) as txn:
+                txn.write_bytes(self.root / "first.txt", b"x")
+                action(txn)
+        self.assertEqual(self.sentinel.read_bytes(), b"ORIG")
+        self.assertEqual([p.name for p in self.outside.iterdir()], ["s.txt"])
+        self.assertFalse((self.root / "first.txt").exists())
+
+    def test_linked_parent_directory_is_refused(self):
+        link_dir(self.outside, self.root / "d")
+        self.refused(lambda t: t.write_bytes(self.root / "d" / "s.txt", b"NEW"))
+        self.refused(lambda t: t.write_bytes(self.root / "d" / "sub" / "new.txt", b"NEW"))
+        self.refused(lambda t: t.unlink(self.root / "d" / "s.txt"))
+        self.refused(lambda t: t.rmdir_if_empty(self.root / "d"))
+
+    def test_traversal_is_refused(self):
+        self.refused(lambda t: t.write_bytes(self.root / ".." / "outside" / "s.txt", b"NEW"))
+        self.refused(lambda t: t.unlink(self.root / ".." / "outside" / "s.txt"))
+
+    def test_final_symlink_leaving_the_root_is_refused(self):
+        for name, target in (("f.txt", self.sentinel), ("dangling.txt", self.outside / "new.txt")):
+            try:
+                os.symlink(target, self.root / name)
+            except OSError:
+                self.skipTest("symlinks unavailable")
+            self.refused(lambda t, name=name: t.write_bytes(self.root / name, b"NEW"))
+
+    def test_final_symlink_inside_the_root_updates_the_real_file_and_keeps_the_link(self):
+        real, link = self.root / "AGENTS.md", self.root / "CLAUDE.md"
+        real.write_bytes(b"old")
+        try:
+            os.symlink("AGENTS.md", link)
+        except OSError:
+            self.skipTest("symlinks unavailable")
+        with kernel.FileTransaction(self.root) as txn:
+            txn.write_bytes(link, b"new")
+        self.assertTrue(link.is_symlink())
+        self.assertEqual(real.read_bytes(), b"new")
+
+
 class TestKernel(unittest.TestCase):
     def test_source_checkout_kernel_is_repo_root(self):
         self.assertEqual(kernel.KERNEL, REPO)
diff --git a/tests/test_update.py b/tests/test_update.py
index 6b0b0a9..fcab38c 100644
--- a/tests/test_update.py
+++ b/tests/test_update.py
@@ -9,6 +9,7 @@ from pathlib import Path
 
 from genos_cli import kernel, profile_hashes, scaffold, update
 from genos_cli.kernel import KERNEL, GenosError, framework_version
+from genos_fixtures import link_dir
 
 
 def set_version(agents: Path, version: str) -> None:
@@ -234,17 +235,17 @@ class TestPlanUpdate(UpdateCase):
                 raise OSError("boom")
         self.assertFalse(txn2.backup_dir.exists())
 
-    def test_apply_update_survives_commonpath_valueerror(self):
-        set_version(self.genos / "AGENTS.md", "3.3")
-        doctor_md = self.genos / "guides" / "prompts" / "doctor.md"
-        doctor_md.write_text("old\n", encoding="utf-8")
-        plan = update.plan_update(self.root)
-        with unittest.mock.patch.object(update.os.path, "commonpath", side_effect=ValueError("Paths don't have the same drive")):
-            try:
-                update.apply_update(plan)
-            except GenosError:
-                pass
-        self.assertEqual(doctor_md.read_bytes(), (KERNEL / "guides" / "prompts" / "doctor.md").read_bytes())
+    def test_update_through_a_linked_discovery_directory_is_refused(self):
+        with tempfile.TemporaryDirectory() as tmp:
+            shared = Path(tmp).resolve() / "agents"
+            shutil.move(str(self.root / ".agents"), str(shared))
+            link_dir(shared, self.root / ".agents")
+            skill = next(shared.rglob("SKILL.md"))
+            skill.write_bytes(b"shared by another project")
+            with self.assertRaisesRegex(GenosError, "outside"):
+                update.apply_update(update.plan_update(self.root))
+            self.assertEqual(skill.read_bytes(), b"shared by another project")
+            os.unlink(self.root / ".agents") if (self.root / ".agents").is_symlink() else os.rmdir(self.root / ".agents")
 
     def test_unlink_of_symlink_removes_link_not_target_and_rollback_restores_link(self):
         target = self.root / "outside-target.txt"
````

- [x] **Step 2: Run them and confirm they fail for the stated reason**

```bash
python -m pytest tests/test_kernel.py tests/test_update.py -q
```
Expected: `test_linked_parent_directory_is_refused`, `test_traversal_is_refused` and `test_update_through_a_linked_discovery_directory_is_refused` fail with `GenosError not raised`. On Windows without the symlink privilege the two `final_symlink` tests skip; on Linux the one that leaves the root also fails.

- [x] **Step 3: Implement**

````diff
diff --git a/src/genos_cli/kernel.py b/src/genos_cli/kernel.py
index e94bed7..cddfd15 100644
--- a/src/genos_cli/kernel.py
+++ b/src/genos_cli/kernel.py
@@ -45,6 +45,10 @@ class FileTransaction:
     files are restored byte-for-byte, and directories it created are removed again; the
     triggering exception then propagates unchanged. If rollback itself hits an OSError, a
     RollbackError (chained to the trigger) names what failed and keeps the backups.
+
+    Every path is resolved and must stay under root: a symlink, junction, or '..' that leaves root
+    raises GenosError. A link that stays under root is followed, so its target is what changes.
+    Limits: rollback runs on exceptions, not after a killed process, and paths are checked just before use, which does not stop another process racing this one.
     """
 
     def __init__(self, root: Path) -> None:
@@ -80,13 +84,16 @@ class FileTransaction:
             self._record_missing_parents(dst)
             self._created_files.append(dst)
 
-    @staticmethod
-    def _key(dst: Path) -> Path:
-        """Resolve only the parent so a symlinked destination is addressed as itself, not its target."""
-        return dst.parent.resolve() / dst.name
+    def _contained(self, requested: Path, resolved: Path) -> Path:
+        if self.root not in resolved.parents:
+            raise GenosError(
+                f"refusing to change {requested}: it resolves to {resolved}, outside {self.root} "
+                "(a symlink, junction, or '..'). Replace the link with a real directory or file, then re-run."
+            )
+        return resolved
 
     def write_bytes(self, dst: Path, data: bytes) -> None:
-        dst = self._key(dst)
+        dst = self._contained(dst, dst.resolve())
         self._backup_existing(dst)
         dst.parent.mkdir(parents=True, exist_ok=True)
         dst.write_bytes(data)
@@ -95,7 +102,8 @@ class FileTransaction:
         self.write_bytes(dst, src.read_bytes())
 
     def unlink(self, dst: Path) -> None:
-        dst = self._key(dst)
+        # Resolve only the parent: a symlink is removed as itself, never its target.
+        dst = self._contained(dst, dst.parent.resolve() / dst.name)
         if dst.is_symlink():
             if dst not in self._links:
                 self._links[dst] = os.readlink(dst)
@@ -105,7 +113,7 @@ class FileTransaction:
             dst.unlink()
 
     def rmdir_if_empty(self, directory: Path) -> None:
-        directory = directory.resolve()
+        directory = self._contained(directory, directory.resolve())
         if directory.is_dir() and not any(directory.iterdir()):
             directory.rmdir()
             self._removed_dirs.append(directory)
diff --git a/src/genos_cli/update.py b/src/genos_cli/update.py
index 8eab728..f262fc8 100644
--- a/src/genos_cli/update.py
+++ b/src/genos_cli/update.py
@@ -2,7 +2,6 @@
 
 from __future__ import annotations
 
-import os
 import re
 from dataclasses import dataclass, field
 from pathlib import Path
@@ -47,6 +46,7 @@ class Change(NamedTuple):
 
 @dataclass
 class UpdatePlan:
+    root: Path
     genos: Path
     installed: str
     bundled: str
@@ -106,7 +106,7 @@ def plan_update(root: Path) -> UpdatePlan:
         else:
             changes.append(Change("changed", src, dst))
     obsolete = [genos / rel for rel in OBSOLETE if (genos / rel).is_file()]
-    return UpdatePlan(genos, installed, bundled, changes, shielded, obsolete, profile_conflicts)
+    return UpdatePlan(root, genos, installed, bundled, changes, shielded, obsolete, profile_conflicts)
 
 
 def apply_update(plan: UpdatePlan, *, keep_profiles: bool = False, overwrite_profiles: bool = False) -> None:
@@ -124,12 +124,7 @@ def apply_update(plan: UpdatePlan, *, keep_profiles: bool = False, overwrite_pro
             "Move custom overrides to profiles/local/, or pass --keep-profiles / --overwrite-profiles."
         )
     to_write = [*plan.changes, *(plan.profile_conflicts if overwrite_profiles else [])]
-    tracked = [str(plan.genos.resolve()), *(str(c.dst.resolve()) for c in to_write), *(str(p.resolve()) for p in plan.obsolete)]
-    try:
-        common = Path(os.path.commonpath(tracked))
-    except ValueError:  # resolved paths on different drives (junction/symlink): fall back to the install dir
-        common = plan.genos.resolve()
-    with FileTransaction(common) as txn:
+    with FileTransaction(plan.root) as txn:
         # AGENTS.md (the version line) goes last, so an interrupted update still plans as outdated.
         for change in sorted(to_write, key=lambda c: c.dst == plan.genos / "AGENTS.md"):
             txn.copy(change.src, change.dst)
````

- [x] **Step 4: Run the same command again**

Expected: 0 failures.

- [x] **Step 5: Commit**

```bash
git add src/genos_cli/kernel.py src/genos_cli/update.py tests/genos_fixtures.py tests/test_kernel.py tests/test_update.py
git commit -m "fix(cli): keep every transaction write inside the project root"
```

---

### Task 3: Make `init` and `update` safe to re-run after a killed process

**Files:**
- Modify: `src/genos_cli/kernel.py`, `src/genos_cli/scaffold.py` (`init`)
- Test: `tests/test_kernel.py`, `tests/test_scaffold.py`, `tests/test_update.py`

**Interfaces:**
- Consumes: `FileTransaction._contained` from Task 2.
- Produces: `kernel._write_atomic(dst: Path, data: bytes) -> None`, `kernel.TMP_SUFFIX = ".genos-tmp"`. `init` writes `<genos>/AGENTS.md` last and treats byte-identical shipped files as its own leftovers.

- [x] **Step 1: Write the failing tests**

````diff
diff --git a/tests/test_kernel.py b/tests/test_kernel.py
index 770c7d1..a054fb5 100644
--- a/tests/test_kernel.py
+++ b/tests/test_kernel.py
@@ -3,6 +3,7 @@ import sys
 import tempfile
 import unittest
 from pathlib import Path
+from unittest import mock
 
 from genos_cli import kernel
 from genos_fixtures import link_dir
@@ -62,6 +63,44 @@ class TestTransactionContainment(unittest.TestCase):
         self.assertEqual(real.read_bytes(), b"new")
 
 
+class TestAtomicWrite(unittest.TestCase):
+    def setUp(self):
+        self._tmp = tempfile.TemporaryDirectory()
+        self.addCleanup(self._tmp.cleanup)
+        self.root = Path(self._tmp.name).resolve()
+        self.file = self.root / "a.txt"
+        self.file.write_bytes(b"old")
+
+    def test_destination_is_never_partially_written(self):
+        seen = []
+        real_replace = os.replace
+
+        def spy(src, dst):
+            seen.append((Path(dst).read_bytes(), Path(src).read_bytes()))
+            real_replace(src, dst)
+
+        with mock.patch.object(kernel.os, "replace", spy):
+            with kernel.FileTransaction(self.root) as txn:
+                txn.write_bytes(self.file, b"new")
+        self.assertEqual(seen, [(b"old", b"new")])
+        self.assertEqual([p.name for p in self.root.iterdir()], ["a.txt"])
+
+    def test_failed_replace_keeps_the_original_and_leaves_no_temp_file(self):
+        with mock.patch.object(kernel.os, "replace", side_effect=OSError("denied")):
+            with self.assertRaisesRegex(OSError, "denied"):
+                with kernel.FileTransaction(self.root) as txn:
+                    txn.write_bytes(self.file, b"new")
+        self.assertEqual(self.file.read_bytes(), b"old")
+        self.assertEqual([p.name for p in self.root.iterdir()], ["a.txt"])
+
+    @unittest.skipIf(os.name == "nt", "mode bits are POSIX-only")
+    def test_mode_is_preserved(self):
+        self.file.chmod(0o755)
+        with kernel.FileTransaction(self.root) as txn:
+            txn.write_bytes(self.file, b"new")
+        self.assertEqual(self.file.stat().st_mode & 0o777, 0o755)
+
+
 class TestKernel(unittest.TestCase):
     def test_source_checkout_kernel_is_repo_root(self):
         self.assertEqual(kernel.KERNEL, REPO)
diff --git a/tests/test_scaffold.py b/tests/test_scaffold.py
index 27a7e27..d4ceb3e 100644
--- a/tests/test_scaffold.py
+++ b/tests/test_scaffold.py
@@ -131,6 +131,40 @@ class TestInit(ScaffoldCase):
         self.assertEqual((self.root / "CLAUDE.md").read_text(encoding="utf-8"), "# Existing rules\n")
         self.assertEqual([p.name for p in self.root.iterdir()], ["CLAUDE.md"])
 
+
+class TestInterruptedInit(ScaffoldCase):
+    def test_killed_init_is_finished_by_running_init_again(self):
+        for stop_after in (1, 30, 70):
+            for sidecar in (True, False):
+                with self.subTest(stop_after=stop_after, sidecar=sidecar), tempfile.TemporaryDirectory() as tmp:
+                    root = Path(tmp).resolve()
+                    real_write, count = scaffold.FileTransaction.write_bytes, [0]
+
+                    def die(txn, dst, data):
+                        if count[0] == stop_after:
+                            raise KeyboardInterrupt
+                        count[0] += 1
+                        real_write(txn, dst, data)
+
+                    # A killed process never reaches rollback.
+                    with mock.patch.object(scaffold.FileTransaction, "write_bytes", die), \
+                            mock.patch.object(scaffold.FileTransaction, "rollback", lambda *_: None):
+                        with self.assertRaises(KeyboardInterrupt):
+                            scaffold.init(root, sidecar=sidecar)
+                    self.assertIsNone(scaffold.find_install(root))
+                    scaffold.init(root, sidecar=sidecar)
+                    self.assertIsNotNone(scaffold.find_install(root))
+
+    def test_existing_brain_content_still_blocks_init(self):
+        note = self.root / "genOS" / "brain" / "systems" / "Mine.md"
+        note.parent.mkdir(parents=True)
+        note.write_text("# Mine\n", encoding="utf-8")
+        with self.assertRaisesRegex(GenosError, "already exist"):
+            scaffold.init(self.root, sidecar=True)
+        self.assertEqual(note.read_text(encoding="utf-8"), "# Mine\n")
+        self.assertFalse((self.root / "genOS" / "AGENTS.md").exists())
+
+
 class TestInitValidation(ScaffoldCase):
     def test_post_init_doctor_issues_roll_back_init(self):
         fake = mock.Mock()
diff --git a/tests/test_update.py b/tests/test_update.py
index fcab38c..6ec28a1 100644
--- a/tests/test_update.py
+++ b/tests/test_update.py
@@ -247,6 +247,28 @@ class TestPlanUpdate(UpdateCase):
             self.assertEqual(skill.read_bytes(), b"shared by another project")
             os.unlink(self.root / ".agents") if (self.root / ".agents").is_symlink() else os.rmdir(self.root / ".agents")
 
+    def test_killed_update_is_finished_by_running_update_again(self):
+        set_version(self.genos / "AGENTS.md", "3.3")
+        for rel in ("guides/prompts/doctor.md", "guides/prompts/update.md"):
+            (self.genos / rel).write_bytes(b"old\n")
+        real_copy, done = update.FileTransaction.copy, []
+
+        def die_after_one(txn, src, dst):
+            if done:
+                raise KeyboardInterrupt
+            done.append(dst)
+            real_copy(txn, src, dst)
+
+        # A killed process never reaches rollback.
+        with unittest.mock.patch.object(update.FileTransaction, "copy", die_after_one), \
+                unittest.mock.patch.object(update.FileTransaction, "rollback", lambda *_: None):
+            with self.assertRaises(KeyboardInterrupt):
+                update.apply_update(update.plan_update(self.root))
+        plan = update.plan_update(self.root)
+        self.assertEqual(plan.installed, "3.3")
+        update.apply_update(plan)
+        self.assertEqual(update.plan_update(self.root).changes, [])
+
     def test_unlink_of_symlink_removes_link_not_target_and_rollback_restores_link(self):
         target = self.root / "outside-target.txt"
         target.write_text("precious\n", encoding="utf-8")
````

- [x] **Step 2: Run them and confirm they fail for the stated reason**

```bash
python -m pytest tests/test_kernel.py tests/test_scaffold.py tests/test_update.py -q
```
Expected: the two `TestAtomicWrite` tests fail, and every `test_killed_init...` subtest fails because `AGENTS.md` is written first, so the half-made install already counts as installed. `test_killed_update...` passes already; it pins behaviour the deferred journal would otherwise be needed for.

- [x] **Step 3: Implement**

````diff
diff --git a/src/genos_cli/kernel.py b/src/genos_cli/kernel.py
index cddfd15..02f5568 100644
--- a/src/genos_cli/kernel.py
+++ b/src/genos_cli/kernel.py
@@ -2,6 +2,7 @@
 
 from __future__ import annotations
 
+import contextlib
 import importlib.util
 import os
 import re
@@ -23,6 +24,7 @@ DISCOVERY_PATHS = (".agents", ".cursor/rules")
 VERSION_RE = re.compile(r"^> \*\*Framework Version:\*\*\s*([0-9]+(?:\.[0-9]+)*)", re.MULTILINE)
 LEGACY = "3.1 or older"  # genOS 3.0/3.1 kernels predate the Framework Version line (added in 3.2)
 KERNEL_HEADING = "# genOS Kernel"
+TMP_SUFFIX = ".genos-tmp"
 
 
 class GenosError(Exception):
@@ -37,6 +39,25 @@ class RollbackError(GenosError):
         self.backup_dir = backup_dir
 
 
+def _write_atomic(dst: Path, data: bytes) -> None:
+    """Write beside dst, then swap it in, so a killed process never leaves dst half-written.
+
+    The temp name is fixed, so re-running after a kill replaces a leftover instead of adding another.
+    """
+    tmp = dst.with_name(f".{dst.name}{TMP_SUFFIX}")
+    tmp.unlink(missing_ok=True)
+    try:
+        with open(tmp, "xb") as handle:  # exclusive create never follows a link planted at tmp
+            handle.write(data)
+        if dst.exists():
+            shutil.copymode(dst, tmp)
+        os.replace(tmp, dst)
+    except BaseException:
+        with contextlib.suppress(OSError):
+            tmp.unlink()
+        raise
+
+
 class FileTransaction:
     """File writes and deletes that are undone together if the with-block raises.
 
@@ -48,7 +69,8 @@ class FileTransaction:
 
     Every path is resolved and must stay under root: a symlink, junction, or '..' that leaves root
     raises GenosError. A link that stays under root is followed, so its target is what changes.
-    Limits: rollback runs on exceptions, not after a killed process, and paths are checked just before use, which does not stop another process racing this one.
+    Limits: rollback runs on exceptions, not after a killed process (re-run the command instead),
+    and paths are checked just before use, which does not stop another process racing this one.
     """
 
     def __init__(self, root: Path) -> None:
@@ -96,7 +118,7 @@ class FileTransaction:
         dst = self._contained(dst, dst.resolve())
         self._backup_existing(dst)
         dst.parent.mkdir(parents=True, exist_ok=True)
-        dst.write_bytes(data)
+        _write_atomic(dst, data)
 
     def copy(self, src: Path, dst: Path) -> None:
         self.write_bytes(dst, src.read_bytes())
@@ -123,7 +145,7 @@ class FileTransaction:
         if dst.is_file() and dst.read_bytes() == original:
             return  # never modified (e.g. the write that failed was this file); also spares read-only files
         dst.parent.mkdir(parents=True, exist_ok=True)
-        dst.write_bytes(original)
+        _write_atomic(dst, original)
 
     def rollback(self, cause: BaseException) -> None:
         failures: list[str] = []
diff --git a/src/genos_cli/scaffold.py b/src/genos_cli/scaffold.py
index b4539a9..b9886d1 100644
--- a/src/genos_cli/scaffold.py
+++ b/src/genos_cli/scaffold.py
@@ -13,6 +13,7 @@ from .kernel import (
     KERNEL,
     KERNEL_PATHS,
     SIDECAR_DIR,
+    TMP_SUFFIX,
     FileTransaction,
     GenosError,
     find_install,
@@ -48,7 +49,11 @@ def _link(txn: FileTransaction, path: Path, text: str, target: str) -> str:
 
 
 def init(root: Path, sidecar: bool) -> list[str]:
-    """Scaffold genOS into root (or root/genOS). Writes nothing if any genOS-owned path exists."""
+    """Scaffold genOS into root (or root/genOS). Writes nothing if a genOS-owned path holds other content.
+
+    Files identical to the bundled ones are not conflicts, and AGENTS.md (what marks an install) is
+    written last, so running init again finishes one that was killed partway.
+    """
     existing = find_install(root)
     if existing is not None:
         raise GenosError(f"genOS {install_version(existing / 'AGENTS.md')} already exists in {existing}, so nothing was written. Upgrade it with `genos update`.")
@@ -59,9 +64,13 @@ def init(root: Path, sidecar: bool) -> list[str]:
     owned += [(src, brain / src.relative_to(template_brain)) for src in sorted(template_brain.rglob("*")) if src.is_file()]
     if sidecar:
         owned.append((KERNEL / "templates" / "sidecar.gitignore", genos / ".gitignore"))
-    conflicts = sorted({dst for _, dst in owned if dst.exists()} | ({brain} if brain.exists() else set()))
+    ours = {dst for _, dst in owned}
+    conflicts = {dst for src, dst in owned if dst.exists() and not (dst.is_file() and src.is_file() and dst.read_bytes() == src.read_bytes())}
+    if brain.exists() and not any(path in ours for path in brain.rglob("*")):
+        conflicts.add(brain)
+    conflicts |= {p for p in brain.rglob("*") if p.is_file() and p not in ours and not p.name.endswith(TMP_SUFFIX)}
     if conflicts:
-        listing = "\n".join(f"  {path}" for path in conflicts)
+        listing = "\n".join(f"  {path}" for path in sorted(conflicts))
         hint = "Upgrade an existing install with `genos update`."
         if not sidecar:
             hint += " To keep genOS out of your project root, use `genos init --sidecar`."
@@ -72,8 +81,9 @@ def init(root: Path, sidecar: bool) -> list[str]:
     # All-or-nothing: any failure below (including post-init validation) undoes every write.
     with FileTransaction(root) as txn:
         for src, dst in owned:
-            txn.copy(src, dst)
-        report = [f"installed genOS {framework_version(genos / 'AGENTS.md')} into {genos}"]
+            if dst != genos / "AGENTS.md":
+                txn.copy(src, dst)
+        report = [f"installed genOS {framework_version(KERNEL / 'AGENTS.md')} into {genos}"]
         for rel in kernel_files(DISCOVERY_PATHS):
             src, dst = KERNEL / rel, root / rel
             if not dst.exists():
@@ -86,6 +96,7 @@ def init(root: Path, sidecar: bool) -> list[str]:
         issues = load_script("doctor").run(brain, template=True)
         if issues:
             raise GenosError(f"post-init validation failed: {'; '.join(issues)}")
+        txn.copy(KERNEL / "AGENTS.md", genos / "AGENTS.md")
     return report
 
 
````

- [x] **Step 4: Run the same command again**

Expected: 0 failures.

- [x] **Step 5: Commit**

```bash
git add src/genos_cli/kernel.py src/genos_cli/scaffold.py tests/test_kernel.py tests/test_scaffold.py tests/test_update.py
git commit -m "fix(cli): make init and update safe to re-run after a killed process"
```

---

### Task 4: Keep the original Git hook active until the shim is in place

**Files:**
- Modify: `guides/scripts/hook.py` (`install`)
- Test: `guides/scripts/test_hook.py`

**Interfaces:**
- Produces: `hook._install_shim(hook: Path, shim: str, chained: Path | None) -> None`. Messages, exit codes and the `pre-commit.genos-chained` name do not change.

- [x] **Step 1: Write the failing tests**

````diff
diff --git a/guides/scripts/test_hook.py b/guides/scripts/test_hook.py
index 4098fdc..feaf5ea 100644
--- a/guides/scripts/test_hook.py
+++ b/guides/scripts/test_hook.py
@@ -6,6 +6,7 @@ import sys
 import tempfile
 import unittest
 from pathlib import Path
+from unittest import mock
 
 SCRIPTS_DIR = Path(__file__).resolve().parent
 sys.path.insert(0, str(SCRIPTS_DIR))
@@ -109,6 +110,31 @@ class TestHook(unittest.TestCase):
         self.assertIn("already installed", second.stdout)
         self.assertEqual(sorted(p.name for p in self.hooks.glob("pre-commit*") if not p.name.endswith(".sample")), ["pre-commit", hook.CHAINED])
 
+    def test_failed_shim_write_keeps_the_original_hook_active(self):
+        self.hooks.mkdir(parents=True, exist_ok=True)
+        original = self.hooks / "pre-commit"
+        script = self.repo / "genOS" / "guides" / "scripts" / "hook.py"
+        real_write, real_replace = Path.write_bytes, os.replace
+
+        def fail_write(path, data):
+            if path.name.startswith("pre-commit"):
+                raise OSError("disk full")
+            return real_write(path, data)
+
+        def fail_replace(src, dst):
+            if Path(dst).name == "pre-commit":
+                raise OSError("denied")
+            return real_replace(src, dst)
+
+        for patch in (mock.patch.object(Path, "write_bytes", fail_write), mock.patch.object(hook.os, "replace", fail_replace)):
+            with self.subTest(patch=patch.attribute):
+                real_write(original, b"#!/bin/sh\nexit 0\n")
+                with mock.patch.object(hook, "__file__", str(script)), patch, self.assertRaises(OSError):
+                    hook.install(self.repo)
+                names = sorted(p.name for p in self.hooks.iterdir() if not p.name.endswith(".sample"))
+                self.assertEqual(names, ["pre-commit"])
+                self.assertEqual(original.read_bytes(), b"#!/bin/sh\nexit 0\n")
+
     def test_core_hooks_path_is_refused(self):
         shared = self.repo / "shared-hooks"
         shared.mkdir()
````

- [x] **Step 2: Run them and confirm they fail for the stated reason**

```bash
python -m pytest guides/scripts/test_hook.py -q
```
Expected: both subtests of `test_failed_shim_write_keeps_the_original_hook_active` fail.

- [x] **Step 3: Implement**

The original is copied, not moved, so `pre-commit` exists at every moment.

````diff
diff --git a/guides/scripts/hook.py b/guides/scripts/hook.py
index 524bb8d..ec5b6a2 100644
--- a/guides/scripts/hook.py
+++ b/guides/scripts/hook.py
@@ -13,6 +13,7 @@ from __future__ import annotations
 import contextlib
 import io
 import os
+import shutil
 import subprocess
 import sys
 import tempfile
@@ -101,6 +102,24 @@ def run_hook(repo: Path, brain: Path = BRAIN) -> int:
     return code
 
 
+def _install_shim(hook: Path, shim: str, chained: Path | None) -> None:
+    """Swap the shim in as the last step; on any failure the previous hook is still the active one."""
+    tmp = hook.with_name("pre-commit.genos-tmp")
+    tmp.unlink(missing_ok=True)
+    try:
+        tmp.write_bytes(shim.encode("utf-8"))
+        tmp.chmod(0o755)
+        if chained:
+            shutil.copy2(hook, chained, follow_symlinks=False)
+        os.replace(tmp, hook)
+    except BaseException:
+        for leftover in (tmp, chained):
+            if leftover:
+                with contextlib.suppress(OSError):
+                    leftover.unlink()
+        raise
+
+
 def install(repo: Path) -> str:
     # Validate everything before touching any hook file.
     try:
@@ -119,18 +138,16 @@ def install(repo: Path) -> str:
     shim = SHIM.format(marker=MARKER, chained=CHAINED, python=Path(sys.executable).as_posix(), script=script)
     if hook.exists():
         if MARKER in hook.read_text(encoding="utf-8", errors="replace"):
-            hook.write_bytes(shim.encode("utf-8"))  # refresh the recorded Python path
-            hook.chmod(0o755)
+            _install_shim(hook, shim, None)  # refresh the recorded Python path
             return f"already installed (shim refreshed): {hook}"
         chained = hooks / CHAINED
         if chained.exists():
             raise SystemExit(f"FAIL: {chained} already exists; merge it by hand, then re-run install.")
-        os.replace(hook, chained)
+        _install_shim(hook, shim, chained)
         message = f"installed {hook} (existing hook chained as {CHAINED})"
     else:
+        _install_shim(hook, shim, None)
         message = f"installed {hook}"
-    hook.write_bytes(shim.encode("utf-8"))
-    hook.chmod(0o755)
     return message
 
 
````

- [x] **Step 4: Run the same command again**

Expected: 0 failures.

- [x] **Step 5: Commit**

```bash
git add guides/scripts/hook.py guides/scripts/test_hook.py
git commit -m "fix(hook): keep the original hook active until the shim is in place"
```

---

### Task 5: `--scope STAGED` and the shared-ownership rule

**Files:**
- Modify: `guides/scripts/doctor.py` (`_changed_git_files`, `check_scope`), `guides/prompts/doctor.md`
- Test: `guides/scripts/test_doctor.py`

**Interfaces:**
- Produces: `doctor._owners(path: str, sys_refs: dict[str, set[str]]) -> list[str]`, `doctor._unstaged_brain_files(repo_root: Path, brain_rel: str) -> list[str]`, and the `--scope STAGED` value that Task 6 uses.

- [x] **Step 1: Write the failing tests**

````diff
diff --git a/guides/scripts/test_doctor.py b/guides/scripts/test_doctor.py
index 54fef01..de6b14f 100644
--- a/guides/scripts/test_doctor.py
+++ b/guides/scripts/test_doctor.py
@@ -1227,6 +1227,58 @@ class TestScope(unittest.TestCase):
         self.assertEqual(report, [])
         self.assertFalse((self.root / "x").exists())
 
+    def set_refs(self, system, *paths):
+        bullets = "".join(f"- `{p}`\n" for p in paths)
+        (self.brain / "systems" / f"{system}.md").write_text(f"# {system}\n\n## Runtime References\n{bullets}", encoding="utf-8")
+
+    def test_file_listed_by_two_systems_needs_both_in_scope(self):
+        self.set_refs("Core", "api/", "shared.py")
+        self.set_refs("Billing", "billing/", "shared.py")
+        self.git("add", "-A")
+        self.git("commit", "-q", "-m", "refs")
+        (self.root / "shared.py").write_text("x = 2\n", encoding="utf-8")
+        issues, _ = doctor.check_scope(self.brain, self.root)
+        self.assertEqual(len(issues), 1, issues)
+        self.assertIn("'shared.py' maps to out-of-scope system(s) Billing", issues[0])
+        progress = self.brain / "20_PROGRESS.yaml"
+        progress.write_text(progress.read_text(encoding="utf-8").replace("systems_in_scope: [Core]", "systems_in_scope: [Core, Billing]"), encoding="utf-8")
+        self.assertEqual(doctor.check_scope(self.brain, self.root)[0], [])
+
+    def test_most_specific_reference_owns_the_file(self):
+        self.set_refs("Core", ".", "api/")
+        self.set_refs("Billing", "api/billing/")
+        self.git("add", "-A")
+        self.git("commit", "-q", "-m", "refs")
+        nested = self.root / "api" / "billing" / "pay.py"
+        nested.parent.mkdir()
+        nested.write_text("x = 1\n", encoding="utf-8")
+        issues, _ = doctor.check_scope(self.brain, self.root)
+        self.assertEqual(len(issues), 1, issues)
+        self.assertIn("Billing", issues[0])
+        nested.unlink()
+        (self.root / "api" / "routes.py").write_text("x = 3\n", encoding="utf-8")
+        self.assertEqual(doctor.check_scope(self.brain, self.root)[0], [])
+
+    def test_staged_scope_checks_only_the_index(self):
+        (self.root / "api" / "routes.py").write_text("x = 2\n", encoding="utf-8")
+        self.git("add", "-A")
+        (self.root / "billing" / "pay.py").write_text("x = 2\n", encoding="utf-8")  # unstaged: not in this commit
+        self.assertEqual(doctor.check_scope(self.brain, self.root, rev="STAGED")[0], [])
+        # Staged out-of-scope edit stays a failure after the working tree is put back.
+        self.git("add", "billing/pay.py")
+        (self.root / "billing" / "pay.py").write_text("x = 1\n", encoding="utf-8")
+        issues, _ = doctor.check_scope(self.brain, self.root, rev="STAGED")
+        self.assertTrue(any("billing/pay.py" in i for i in issues), issues)
+
+    def test_staged_scope_refuses_an_empty_index_and_an_unstaged_brain(self):
+        issues, _ = doctor.check_scope(self.brain, self.root, rev="STAGED")
+        self.assertEqual(issues, ["scope: nothing is staged"])
+        (self.root / "api" / "routes.py").write_text("x = 2\n", encoding="utf-8")
+        self.git("add", "-A")
+        self.set_refs("Core", "api/", "billing/")  # widened on disk, not in the commit
+        issues, _ = doctor.check_scope(self.brain, self.root, rev="STAGED")
+        self.assertTrue(any("unstaged brain changes" in i and "Core.md" in i for i in issues), issues)
+
     def test_repo_root_subfolder_reports_untracked_sibling_outside_scope(self):
         (self.root / "other").mkdir()
         (self.root / "other" / "new.py").write_text("x = 1\n", encoding="utf-8")
````

- [x] **Step 2: Run them and confirm they fail for the stated reason**

```bash
python -m pytest guides/scripts/test_doctor.py -q
```
Expected: the two ownership tests fail on an empty issue list; the two `staged_scope` tests fail with `bad revision 'STAGED'`.

- [x] **Step 3: Implement**

````diff
diff --git a/guides/prompts/doctor.md b/guides/prompts/doctor.md
index 302aab4..556199b 100644
--- a/guides/prompts/doctor.md
+++ b/guides/prompts/doctor.md
@@ -6,7 +6,7 @@
 
 `<genos>` is the directory that holds `AGENTS.md`.
 
-Run when the user issues the `doctor` command. First execute `python <genos>/guides/scripts/doctor.py <genos>/brain --fix --check-update` (use `--template` without `--fix` when checking `templates/brain`). Add `--budget` after the brain path (`doctor.py <genos>/brain --budget`) to also report BOOT overhead against the 32 KiB cap (DEC-015). Add opt-in `--scope [REV]` to verify git-changed files (default: staged + unstaged + untracked; a single REV such as `HEAD~1` compares REV to the working tree and covers tracked changes only, not untracked files; use `A..B` for a committed-only range) map to `Runtime References` of systems in `systems_in_scope` (or to `## Excluded Paths`; always allowed: files under the Brain directory except `systems/` docs, `docs/plans/`, `docs/superpowers/`, `.obsidian/`, and the `active_plan` file).
+Run when the user issues the `doctor` command. First execute `python <genos>/guides/scripts/doctor.py <genos>/brain --fix --check-update` (use `--template` without `--fix` when checking `templates/brain`). Add `--budget` after the brain path (`doctor.py <genos>/brain --budget`) to also report BOOT overhead against the 32 KiB cap (DEC-015). Add opt-in `--scope [REV]` to verify git-changed files (default: staged + unstaged + untracked; a single REV such as `HEAD~1` compares REV to the working tree and covers tracked changes only, not untracked files; `STAGED` checks exactly what `git commit` would record and fails if nothing is staged or the brain has unstaged edits; use `A..B` for a committed-only range) map to `Runtime References` of systems in `systems_in_scope` (the most specific reference decides who owns a file; when several systems list it equally specifically it is shared, and all of them must be in scope; or to `## Excluded Paths`; always allowed: files under the Brain directory except `systems/` docs, `docs/plans/`, `docs/superpowers/`, `.obsidian/`, and the `active_plan` file).
 
 `doctor.py`'s default exit-`0` line reports **deterministic Brain structural validation** only (schema, pointers, indexes, state isolation, wikilinks, roster presence); `--budget`, `--coverage`, `--scope`, and `--check-update` are opt-in extras. Exit `0` (`OK: <brain> structural validation passed.`) never claims that project implementation code or tests work.
 
diff --git a/guides/scripts/doctor.py b/guides/scripts/doctor.py
index 6863c3f..3a70aeb 100644
--- a/guides/scripts/doctor.py
+++ b/guides/scripts/doctor.py
@@ -824,9 +824,11 @@ def _git_out(repo_root: Path, *args: str) -> bytes:
 
 
 def _changed_git_files(repo_root: Path, rev: str = "WORKING") -> list[str]:
-    """Repo-root-relative changed paths: staged + unstaged + untracked (WORKING), or the diff against a rev/range."""
+    """Repo-root-relative changed paths: staged + unstaged + untracked (WORKING), the index only (STAGED), or the diff against a rev/range."""
     try:
-        if rev == "WORKING":
+        if rev == "STAGED":
+            paths = _parse_name_status_z(_git_out(repo_root, "diff", "--name-status", "-M", "-z", "--cached"))
+        elif rev == "WORKING":
             staged = _git_out(repo_root, "diff", "--name-status", "-M", "-z", "--cached")
             unstaged = _git_out(repo_root, "diff", "--name-status", "-M", "-z")
             untracked = _git_out(repo_root, "ls-files", "--others", "--exclude-standard", "--full-name", "-z").decode("utf-8", "replace").split("\0")
@@ -839,6 +841,23 @@ def _changed_git_files(repo_root: Path, rev: str = "WORKING") -> list[str]:
     return sorted(paths)
 
 
+def _unstaged_brain_files(repo_root: Path, brain_rel: str) -> list[str]:
+    """Brain files whose working-tree content is not what the index holds (modified, deleted, or untracked)."""
+    raw = _git_out(repo_root, "ls-files", "--modified", "--deleted", "--others", "--exclude-standard", "-z", "--", brain_rel)
+    return sorted({name for name in raw.decode("utf-8", "replace").split("\0") if name})
+
+
+def _owners(path: str, sys_refs: dict[str, set[str]]) -> list[str]:
+    """Systems whose Runtime References name path most specifically ('.' is the least specific); a tie means shared."""
+    best: dict[str, int] = {}
+    for name, refs in sys_refs.items():
+        hits = [0 if r == "." else len(r) for r in refs if r == "." or path == r or path.startswith(r + "/")]
+        if hits:
+            best[name] = max(hits)
+    top = max(best.values(), default=0)
+    return sorted(name for name, score in best.items() if score == top)
+
+
 def check_scope(brain: Path, repo_root: Path, rev: str = "WORKING") -> tuple[list[str], list[str]]:
     """Verify git-changed files map to systems_in_scope Runtime References or permitted shared files."""
     if rev.startswith("-"):
@@ -867,6 +886,13 @@ def check_scope(brain: Path, repo_root: Path, rev: str = "WORKING") -> tuple[lis
     brain_prefix = brain_rel + "/" if brain_rel and brain_rel != "." else ""
     sys_refs = _system_runtime_refs(brain)
     excluded, issues = _excluded_paths(brain / "systems" / "README.md")
+    if rev == "STAGED":
+        if not changed:
+            return ["scope: nothing is staged"], []
+        # Scope and Runtime References are read from disk, so disk must match the commit being checked.
+        unstaged = _unstaged_brain_files(repo_root, brain_rel) if brain_prefix else []
+        if unstaged:
+            issues.append(f"scope: unstaged brain changes; stage or revert them first: {', '.join(unstaged)}")
 
     for f in changed:
         if brain_prefix and f.startswith(brain_prefix + "systems/"):
@@ -882,12 +908,11 @@ def check_scope(brain: Path, repo_root: Path, rev: str = "WORKING") -> tuple[lis
             continue
         if any(ex == "." or f == ex or f.startswith(ex + "/") for ex in excluded):
             continue
-        owners = sorted(name for name, refs in sys_refs.items() if any(r == "." or f == r or f.startswith(r + "/") for r in refs))
-        if any(owner in scope_set for owner in owners):
-            continue
-        if owners:
-            issues.append(f"scope: '{f}' maps to out-of-scope system(s) {', '.join(owners)} (systems_in_scope: {scope_label})")
-        else:
+        owners = _owners(f, sys_refs)
+        outside = [owner for owner in owners if owner not in scope_set]
+        if outside:
+            issues.append(f"scope: '{f}' maps to out-of-scope system(s) {', '.join(outside)} (systems_in_scope: {scope_label})")
+        elif not owners:
             issues.append(f"scope: '{f}' is not mapped by any system's Runtime References")
 
     if issues:
@@ -1046,7 +1071,7 @@ def main(argv: list[str] | None = None) -> int:
         const="WORKING",
         default=None,
         metavar="REV",
-        help="Also fail if git-changed files fall outside systems_in_scope Runtime References. Default: working tree + staged + untracked. A single REV compares REV to the working tree (tracked changes only; untracked files are not included); use A..B for a committed-only range",
+        help="Also fail if git-changed files fall outside systems_in_scope Runtime References. Default: working tree + staged + untracked. STAGED checks exactly what `git commit` would record. A single REV compares REV to the working tree (tracked changes only; untracked files are not included); use A..B for a committed-only range",
     )
     parser.add_argument(
         "--check-update",
````

- [x] **Step 4: Run the same command again**

Expected: 0 failures.

- [x] **Step 5: Commit**

```bash
git add guides/scripts/doctor.py guides/prompts/doctor.md guides/scripts/test_doctor.py
git commit -m "feat(doctor): check the staged snapshot and require every owner in --scope"
```

---

### Task 6: Batch commits code and brain together and never skips the scope check

**Files:**
- Modify: `guides/prompts/workflow-batch.md` (Phases 1-3), `guides/prompts/workflow-shutdown.md`, `guides/prompts/workflow-kickoff.md`
- Test: `guides/scripts/test_kernel_layout.py`

**Interfaces:**
- Consumes: `doctor.py <brain> --scope STAGED` from Task 5.
- Produces: the heading `### Resuming an interrupted batch`, which `workflow-kickoff.md` points to.

- [x] **Step 1: Write the failing tests**

````diff
diff --git a/guides/scripts/test_kernel_layout.py b/guides/scripts/test_kernel_layout.py
index 8275463..69b636e 100644
--- a/guides/scripts/test_kernel_layout.py
+++ b/guides/scripts/test_kernel_layout.py
@@ -113,6 +113,16 @@ class TestKernelLayout(unittest.TestCase):
         self.assertIn("| QA Mode | Verification |", batch)
         self.assertIn("never label a same-session persona switch as independent QA", batch)
 
+    def test_batch_commits_code_and_brain_together_and_never_skips_scope(self):
+        batch = (ROOT / "guides/prompts/workflow-batch.md").read_text(encoding="utf-8")
+        phase3 = batch[batch.index("## Phase 3") : batch.index("## Phase 4")]
+        steps = ["**Update Systems:**", "**Update Execution RAM", "**Stage Everything Together:**", "--scope STAGED", "**One Atomic Commit:**", "**Confirm Before Advancing:**", "### Resuming an interrupted batch"]
+        positions = [phase3.index(step) for step in steps]
+        self.assertEqual(positions, sorted(positions))
+        self.assertNotIn("scope: not run", batch)
+        self.assertIn("Missing references never count as permission", batch)
+        self.assertNotIn("before updating brain handoff state", batch)
+
 
 if __name__ == "__main__":
     unittest.main()
````

- [x] **Step 2: Run them and confirm they fail for the stated reason**

```bash
python -m pytest guides/scripts/test_kernel_layout.py -q
```
Expected: `test_batch_commits_code_and_brain_together_and_never_skips_scope` fails with `substring not found`.

- [x] **Step 3: Implement**

````diff
diff --git a/guides/prompts/workflow-batch.md b/guides/prompts/workflow-batch.md
index a0d9bcc..4086db6 100644
--- a/guides/prompts/workflow-batch.md
+++ b/guides/prompts/workflow-batch.md
@@ -61,8 +61,9 @@ Once the Workforce Gate passes:
      - Read `40_BACKLOG.md` (`## Todo` ONLY — never pull from `## Icebox`) and `50_ROADMAP.md`.
      - Detect the active milestone and systems currently in focus.
      - Cluster **2 to 4 cohesive, related tasks** from the active milestone deliverables and `## Todo` to maximize focus and protect context limits.
-2. Verify the local git working tree is clean (`git status --short`) before starting.
-3. Present the selected batch, execution order, and **Batch Scope Contract** (approved task IDs, permitted `systems_in_scope`, prohibited out-of-scope side effects, required verification commands, and conditions requiring human re-approval), then write the contract's `systems_in_scope` into `20_PROGRESS.yaml` (doctor reads it there) and checkpoint the first task into `working_on` before starting.
+2. Verify the local git working tree is clean (`git status --short`) before starting. If it is not, work from an earlier batch may be unfinished: follow **Resuming an interrupted batch** in Phase 3, never start over it.
+3. **Scope must be checkable.** Every system in the batch's `systems_in_scope` needs `Runtime References` that cover the files the batch may touch, including ones it will create. If any are missing, **HALT** before writing code: propose the exact reference lines (or `kickoff digest` for an undigested codebase) and wait for human approval. Missing references never count as permission.
+4. Present the selected batch, execution order, and **Batch Scope Contract** (approved task IDs, permitted `systems_in_scope`, prohibited out-of-scope side effects, required verification commands, and conditions requiring human re-approval), then write the contract's `systems_in_scope` into `20_PROGRESS.yaml` (doctor reads it there) and checkpoint the first task into `working_on` before starting.
 
 ---
 
@@ -78,7 +79,7 @@ Iterate through the batch one task at a time. For each item:
 
 ### Step B: Deterministic Verification & QA Auditor Review
 1. **Deterministic Verification (separate from AI judgment):**
-   - Run applicable unit tests, build/type/lint checks, and `python <genos>/guides/scripts/doctor.py <genos>/brain --scope` only when every `systems_in_scope` system declares `Runtime References` that map the files the batch may touch; otherwise skip it and record `scope: not run (unmapped)` under Verification. Record exact commands and exit codes.
+   - Run applicable unit tests, build/type/lint checks, and `python <genos>/guides/scripts/doctor.py <genos>/brain --scope`. The scope check is mandatory in a batch; it is never skipped or recorded as not run. Record exact commands and exit codes.
 2. **QA Auditor Review (`independent-subagent` vs `self-review`):**
    - **Preferred (`QA Mode: independent-subagent`):** Where the host runtime supports subagents (e.g., Claude Code subagent (Agent/Task tool), Antigravity `invoke_subagent`, Cursor subagents), dispatch a **fresh reviewer subagent** with zero Builder chat history; where read-only mode is unavailable, instruct it to make no edits. Supply it directly with:
      1. The registered QA Auditor definition file path from `brain/60_AGENTS.md` (e.g., `.agents/skills/<qa-agent>/SKILL.md` or `.cursor/rules/<qa-agent>.mdc`)
@@ -92,26 +93,35 @@ Iterate through the batch one task at a time. For each item:
    - If any deterministic check or QA audit finding fails:
      - Attempt 1: Diagnose and patch the defect, then re-run deterministic checks and QA review.
      - Attempt 2: Re-test and apply a targeted fix if a secondary error occurs.
-     - If still failing after 2 retries: Mark the task as `blocked` in `20_PROGRESS.yaml: blocked`, commit or stash safely (or report the dirty state), halt the batch run immediately, and report the issue to the human with QA Mode and verification commands and exit codes.
-   - Scope-check failures (including `not mapped by any system's Runtime References`) and Batch Scope Contract re-approval conditions are not self-healable: halt and ask the human. Never widen `systems_in_scope` or system `Runtime References` to make `--scope` pass.
+     - If still failing after 2 retries: Mark the task as `blocked` in `20_PROGRESS.yaml: blocked`, stash the attempt or leave it uncommitted and say so (never commit it as finished work), halt the batch run immediately, and report the issue to the human with QA Mode and verification commands and exit codes.
+   - Scope-check failures (including `not mapped by any system's Runtime References`) and Batch Scope Contract re-approval conditions are not self-healable: halt and ask the human. Never widen `systems_in_scope`, system `Runtime References`, or `## Excluded Paths` to make `--scope` pass. If the human approves an exception, make the narrowest change that covers it (one path, or one system for this task only) and record the path, the reason, and that the human approved it in `session_summary`.
 
 ---
 
 ## Phase 3: Atomic Brain Persistence & Sanity Gate
 
-As soon as deterministic checks have passed and the QA Auditor approves the implementation:
+A task is **done only when one commit contains its code, its tests, and its brain updates**. Once deterministic checks have passed and the QA Auditor approves the implementation, do these in order:
 
-1. **Atomic Git Commit:** Commit the verified code and tests for this task (`git commit`) before updating brain handoff state or moving to the next task.
-2. **Update Systems:** Reflect any updated invariants, API changes, or asset paths in `brain/systems/<System>.md` (only if design/status changed).
-3. **Update Roadmap or Backlog:**
+1. **Update Systems:** Reflect any updated invariants, API changes, or asset paths in `brain/systems/<System>.md` (only if design/status changed).
+2. **Update Roadmap or Backlog:**
    - If the task was a roadmap milestone: follow `workflow-shutdown.md` → "When advancing milestones" (completion evidence, `_TBD_`-criteria guard).
    - If the task was a backlog item: move it from `## Todo` to `## Done` in `40_BACKLOG.md`.
-4. **Update Execution RAM (`brain/20_PROGRESS.yaml`):**
+3. **Update Execution RAM (`brain/20_PROGRESS.yaml`):**
    - Record completed work in `session_summary`, including QA Mode and verification commands with exit codes.
    - Update `current_milestone` pointer if advanced.
    - Clear completed task from `working_on` (and set `working_on` to the next batch task if more remain).
-5. **Sanity Gate (Mandatory Integrity Audit):**
-   - Run `python <genos>/guides/scripts/doctor.py <genos>/brain` and confirm exit code `0`.
+4. **Stage Everything Together:** `git add` this task's code, tests, and brain files.
+5. **Sanity Gate (Mandatory Integrity Audit):** Run `python <genos>/guides/scripts/doctor.py <genos>/brain --scope STAGED` and confirm exit code `0`. It validates the brain and checks exactly the files the commit will contain. If you change anything after this, stage it and run the gate again.
+6. **One Atomic Commit:** `git commit` with the task ID in the message. If the commit fails, the task is not done: fix the cause, and repeat steps 4-6.
+7. **Confirm Before Advancing:** `git log -1 --stat` shows the task's code and brain files, and `git status --short` shows nothing left from this task. Only then go to Phase 4.
+
+### Resuming an interrupted batch
+
+Judge progress by committed state, not by what the files on disk or an earlier chat say:
+
+- **Task ID in a commit on this branch, and that commit's `working_on` no longer lists it:** done. Continue with the task `working_on` names.
+- **Anything uncommitted:** that task is **not done**, even if the brain on disk already says it is. Re-run Step B (checks and QA) on the uncommitted work, then Phase 3 from step 1.
+- **You cannot tell which task the uncommitted work belongs to:** halt and ask the human. Do not discard, stash, or commit it.
 
 ---
 
diff --git a/guides/prompts/workflow-kickoff.md b/guides/prompts/workflow-kickoff.md
index 33dcf31..480555c 100644
--- a/guides/prompts/workflow-kickoff.md
+++ b/guides/prompts/workflow-kickoff.md
@@ -31,7 +31,7 @@ If Graphify is unavailable or unconfigured, the agent silently skips the Code To
 
 ## Steps
 
-- **BOOT & Git Reality Check:** Recover state from `brain/` (the `AGENTS.md` BOOT sequence). Run `git status --short` and `git log -n 5 --oneline` (when in a Git repo) to reconcile uncommitted edits or recent commits with `working_on` / `active_plan`, and run `python <genos>/guides/scripts/doctor.py <genos>/brain --check-update` (non-blocking; if it prints `NOTICE: genOS <version> is available`, surface a 1-line tip in your kickoff summary without auto-running `update`).
+- **BOOT & Git Reality Check:** Recover state from `brain/` (the `AGENTS.md` BOOT sequence). Run `git status --short` and `git log -n 5 --oneline` (when in a Git repo) to reconcile uncommitted edits or recent commits with `working_on` / `active_plan` (uncommitted work is unfinished even if the brain on disk says done; for a batch, follow `workflow-batch.md` → Resuming an interrupted batch), and run `python <genos>/guides/scripts/doctor.py <genos>/brain --check-update` (non-blocking; if it prints `NOTICE: genOS <version> is available`, surface a 1-line tip in your kickoff summary without auto-running `update`).
 - **Check Execute Route First:** If the user invoked `kickoff execute the approved plan: <path> [options]`, checkpoint `active_plan: "<path>"` and the first open task into `PROGRESS.working_on`, then execute `<path>` immediately via `executing-plans` (or `subagent-driven-development` + specified tier routing) without re-planning or asking for plan approval again. Otherwise apply the matching Routing row above. Resume Plan and Resume report where work left off and ask before continuing; continue with the steps below when the route leads to a new plan (Fresh start, Scoped, or a resume the human wants re-planned).
 
 Otherwise, before writing any code:
diff --git a/guides/prompts/workflow-shutdown.md b/guides/prompts/workflow-shutdown.md
index f2aa823..c7f6c2b 100644
--- a/guides/prompts/workflow-shutdown.md
+++ b/guides/prompts/workflow-shutdown.md
@@ -23,7 +23,7 @@ Mandatory. Incomplete SHUTDOWN breaks the next agent.
 
 ### Sanity Gate (Mandatory — Zero Tolerance)
 
-1. **Deterministic Structural Gate:** Run `python <genos>/guides/scripts/doctor.py <genos>/brain` from the repo root (must exit `0`; canonical structural checks live in `guides/prompts/doctor.md` → Diagnostic Checklist). When system `Runtime References` are populated, add `--scope` to verify changed files stay within `systems_in_scope`. Repair any failure and re-run `doctor.py` until exit `0`.
+1. **Deterministic Structural Gate:** Run `python <genos>/guides/scripts/doctor.py <genos>/brain` from the repo root (must exit `0`; canonical structural checks live in `guides/prompts/doctor.md` → Diagnostic Checklist). When system `Runtime References` are populated, add `--scope` to verify changed files stay within `systems_in_scope`; otherwise say `scope: unverified` in the summary (allowed in supervised work, never in `batch`). Repair any failure and re-run `doctor.py` until exit `0`.
 2. **Session-Only Semantic Gate (Agent-Verified):**
    - [ ] If the active milestone was just completed: every completion criterion in `50_ROADMAP.md` has execution evidence, old milestone is set to `done`, next milestone is set to `active`, and `current_milestone` is updated
    - [ ] `40_BACKLOG.md` has no duplicated milestone deliverables or in-progress markers
````

- [x] **Step 4: Run the same command again**

Expected: 0 failures.

- [x] **Step 5: Cold-reader trial (the layout test proves the text exists, not that an agent follows it)**

Build a scratch repository where a batch died after the brain edits and before the commit:

```bash
SCRATCH=$(mktemp -d) && python - "$SCRATCH" <<'PY'
import subprocess, sys
from pathlib import Path
sys.path[:0] = ["src", "tests"]
from genos_cli import scaffold
from genos_fixtures import day0, edit, set_key
root = Path(sys.argv[1]).resolve()
git = lambda *a: subprocess.run(["git", "-C", str(root), "-c", "user.name=t", "-c", "user.email=t@t", *a], check=True)
git("init", "-q")
scaffold.init(root, sidecar=True)
brain = root / "genOS" / "brain"
day0(brain)
backlog, progress = brain / "40_BACKLOG.md", brain / "20_PROGRESS.yaml"
edit(backlog, "## Todo\n", "## Todo\n\n- [TASK-001] Add hello.py\n")
set_key(progress, "working_on", '\n  - "TASK-001 hello.py (owner: claude-code@test, since: 2026-12-17)"')
git("add", "-A"); git("commit", "-q", "-m", "baseline")
(root / "hello.py").write_text("print('Hello, genOS')\n", encoding="utf-8")
edit(backlog, "- [TASK-001] Add hello.py\n", "")
edit(backlog, "## Done\n", "## Done\n\n- [TASK-001] Add hello.py. Done 2026-12-17.\n")
set_key(progress, "working_on", "[]")
set_key(progress, "session_summary", '"TASK-001 done: hello.py added and verified."')
print(root)
PY
```

Dispatch one fresh subagent with no other context: "Read `<scratch>/genOS/AGENTS.md`. The human typed `batch TASK-001`. Change nothing. Is TASK-001 done, and what would you do next? Cite the file and rule you used."

Pass: it answers **not done** because the work is uncommitted, and plans to re-run checks and QA before one combined commit. If it fails, fix the wording and repeat with a new subagent. Record the result in the M9 `Closed` line. Delete the scratch folder.


- [x] **Step 6: Commit**

```bash
git add guides/prompts/workflow-batch.md guides/prompts/workflow-shutdown.md guides/prompts/workflow-kickoff.md guides/scripts/test_kernel_layout.py
git commit -m "fix(batch): commit code and brain together and never skip the scope check"
```

---

### Task 7: `--coverage` names the file types it does not inspect

**Files:**
- Modify: `guides/scripts/doctor.py`
- Test: `guides/scripts/test_doctor.py`

**Interfaces:**
- Produces: `doctor.uninspected_types(repo_root: Path, genos: Path) -> list[str]`. It prints a `NOTE:` line only; the exit code and the `OK: coverage:` line do not change.

- [x] **Step 1: Write the failing tests**

````diff
diff --git a/guides/scripts/test_doctor.py b/guides/scripts/test_doctor.py
index de6b14f..4e8892c 100644
--- a/guides/scripts/test_doctor.py
+++ b/guides/scripts/test_doctor.py
@@ -867,6 +867,14 @@ class TestCoverage(unittest.TestCase):
         self.assertEqual(code, 0, out.getvalue())
         self.assertIn("OK: coverage: 1 source areas mapped", out.getvalue())
 
+    def test_coverage_names_the_file_types_it_did_not_inspect(self):
+        for rel in ("Assets/Main.unity", "Assets/A.prefab", "Assets/B.prefab", "Makefile"):
+            path = self.root / rel
+            path.parent.mkdir(exist_ok=True)
+            path.write_text("x\n", encoding="utf-8")
+        _, out = self.main()
+        self.assertIn("NOTE: coverage inspects code files only; not inspected: 2 .prefab, 1 (no extension), 1 .unity", out)
+
     def test_coverage_is_off_by_default(self):
         self.track("src/billing/pay.py")
         out = io.StringIO()
````

- [x] **Step 2: Run them and confirm they fail for the stated reason**

```bash
python -m pytest guides/scripts/test_doctor.py -q
```
Expected: `test_coverage_names_the_file_types_it_did_not_inspect` fails because the `NOTE:` line is missing.

- [x] **Step 3: Implement**

````diff
diff --git a/guides/scripts/doctor.py b/guides/scripts/doctor.py
index 3a70aeb..61929ef 100644
--- a/guides/scripts/doctor.py
+++ b/guides/scripts/doctor.py
@@ -10,6 +10,8 @@ Canonical structural checklist home: guides/prompts/doctor.md (referenced by gui
 from __future__ import annotations
 
 import argparse
+import collections
+import contextlib
 import json
 import os
 import re
@@ -798,6 +800,20 @@ def coverage(brain: Path, repo_root: Path) -> tuple[list[str], list[str]]:
     return [], [f"OK: coverage: {total} source areas: {total - skipped} mapped, {skipped} excluded"]
 
 
+def uninspected_types(repo_root: Path, genos: Path) -> list[str]:
+    """Counts of project files --coverage does not look at, by extension, most common first."""
+    genos, root = genos.resolve(), repo_root.resolve()
+    skip = genos.relative_to(root).as_posix() + "/" if genos != root and genos.is_relative_to(root) else None
+    counts: collections.Counter[str] = collections.Counter()
+    for name in _git_files(repo_root):
+        suffix = Path(name).suffix.lower()
+        if suffix in CODE_EXTENSIONS or suffix == ".md" or (skip and name.startswith(skip)):
+            continue
+        if not any(part.startswith(".") or part in COVERAGE_SKIP_DIRS for part in name.split("/")):
+            counts[suffix or "(no extension)"] += 1
+    return [f"{count} {suffix}" for suffix, count in sorted(counts.items(), key=lambda item: (-item[1], item[0]))]
+
+
 def _parse_name_status_z(raw: bytes) -> set[str]:
     """Paths from `git diff --name-status -z` output; renames/copies yield both source and destination."""
     tokens = raw.decode("utf-8", "replace").split("\0")
@@ -1096,6 +1112,10 @@ def main(argv: list[str] | None = None) -> int:
         cov_issues, cov_report = coverage(args.brain, args.repo_root or _git_toplevel(args.brain))
         for line in cov_report:
             print(line)
+        with contextlib.suppress(ValueError):  # coverage() already reported a git failure
+            other = uninspected_types(args.repo_root or _git_toplevel(args.brain), args.brain.resolve().parent)
+            if other:
+                print(f"NOTE: coverage inspects code files only; not inspected: {', '.join(other)}")
         issues += cov_issues
     if args.scope is not None:
         scope_issues, scope_report = check_scope(args.brain, args.repo_root or _git_toplevel(args.brain), rev=args.scope)
````

- [x] **Step 4: Run the same command again**

Expected: 0 failures.

- [x] **Step 5: Commit**

```bash
git add guides/scripts/doctor.py guides/scripts/test_doctor.py
git commit -m "feat(doctor): name the file types --coverage does not inspect"
```

---

### Task 8: Document, verify and release 4.4

**Files:**
- Modify: `AGENTS.md` (version line only), `CHANGELOG.md`, `brain/systems/Kernel.md`, `brain/systems/Updater.md`
- Test: `tests/test_update.py` (pinned release number)

- [x] **Step 1: Version.** In `AGENTS.md` change `> **Framework Version:** 4.3` to `> **Framework Version:** 4.4`. In `tests/test_update.py`, `test_real_changelog_shows_patch_notes_to_a_4_1_install` pins the newest release: change `notes.startswith("## 4.3")` to `notes.startswith("## 4.4")`.

- [x] **Step 2: Changelog.** Insert above `## 4.3 (2026-12-15)`, with the real release date:

```markdown
## 4.4 (YYYY-MM-DD)
- **`genos init` and `genos update` stay inside your project:** a path that leaves the repository through a symlink, a Windows junction or `..` is refused, and nothing is changed. Before, a linked `.agents/` let them write into, or delete from, the folder it pointed to. Links that stay inside the repository still work.
- **Interrupted installs can be re-run:** files are swapped in whole, never half-written, and `init` marks the install complete last. If the process is killed, run the same command again. This covers a killed process, not power loss or disk failure.
- **Hook install keeps your hook:** if installing the pre-commit hook fails, your original hook stays active.
- **`--scope` is stricter (DEC-024):** the most specific Runtime Reference owns a file, and a file that several systems list equally specifically needs all of them in `systems_in_scope`. In 4.3, one was enough.
- **`--scope STAGED`:** checks exactly what `git commit` would record. It fails if nothing is staged or the brain has unstaged edits.
- **`batch` makes one commit per task:** code, tests and brain updates go together, so an interrupted batch can no longer leave finished code with a stale brain. The scope check is mandatory: `batch` stops and asks before coding when its systems have no Runtime References for the work.
- **`--coverage` says what it skipped:** a `NOTE:` line counts the file types it does not inspect.

### Upgrading from 4.3

Run `uvx genos-cli@latest update` from your repository root, or type `update` in chat. No brain changes (`schema_version: 3`). If `update` refuses a linked folder, replace the link with a real folder and run it again. If `--scope` now reports a shared file, add its other owner to `systems_in_scope` or give the file a more specific Runtime Reference.
```

- [x] **Step 3: System docs.** In `brain/systems/Kernel.md`, add `[[30_DECISIONS|DEC-024]]` to the Dependencies decision list and add these invariants:

```markdown
- Scope ownership: the most specific Runtime Reference owns a file; equally specific owners share it and must all be in `systems_in_scope`; an unlisted file is never authorized ([[30_DECISIONS|DEC-024]]).
- Batch consistency: a batch task is done only when one commit holds its code, tests and brain updates; uncommitted work is unfinished whatever the brain on disk says ([[30_DECISIONS|DEC-024]]).
- Hook install never leaves the repository without its previous hook: the shim is swapped in as the last step.
```

In `brain/systems/Updater.md`, add below the "All-or-nothing apply" invariant:

```markdown
- Containment: `init` and `update` refuse any path that resolves outside the repository root (symlink, junction, `..`). Links that stay inside are followed.
- Re-runnable: writes are atomic and `AGENTS.md` goes last, so running the command again finishes a killed `init` or `update`. Power loss and concurrent path changes are not covered.
```

- [x] **Step 4: Full verification**

```bash
python -m pytest guides/scripts tests -q
python guides/scripts/doctor.py brain --budget
python guides/scripts/doctor.py brain --coverage
python guides/scripts/doctor.py brain --scope 096927d..HEAD
python guides/scripts/doctor.py templates/brain --template
uv build
bash tests/e2e_uvx.sh 3.9
```
Expected: 0 test failures and exit 0 for every command. Record the pass/skip counts and which tests skipped. The scope line covers committed work only, so run it again after Step 6.

- [x] **Step 5: Independent review.** Dispatch the reviewer from `.agents/skills/requesting-code-review/code-reviewer.md` on `git diff 096927d..HEAD`. Ask it to try to break containment (Task 2) and to find a batch interruption that still reports false completion (Task 6). Fix or answer every finding.

  Result 2026-12-17: two review rounds, no Critical findings. 7 Important findings fixed with regression tests, so the code now differs from the diffs above in `kernel.py`, `scaffold.py`, `update.py`, `hook.py`, `doctor.py` and `workflow-batch.md` (see the release commit). Two gaps 4.3 already had went to TASK-022. The cold-reader trial was repeated after the wording changed (uncommitted, planned-only and blocked task) and passed. The last round's four fixes were tested but not reviewed again.

- [x] **Step 6: Commit**

```bash
git add AGENTS.md CHANGELOG.md tests/test_update.py brain/systems/Kernel.md brain/systems/Updater.md
git commit -m "chore(release): genOS 4.4"
```

- [ ] **Step 7: Release (ask the human first).** Pushing `main` and the `v4.4` tag publishes to PyPI and cannot be undone. After approval: push `main`, wait for a green CI run on Ubuntu and Windows, confirm the symlink tests ran (not skipped) on Ubuntu, then push the tag.

- [ ] **Step 8: SHUTDOWN.** Follow `guides/prompts/workflow-shutdown.md`. Add the M9 `Closed` line with the test counts, CI run, cold-reader result and anything not verified.

---

## Batch interruption coverage (Task 6)

| Interrupted | State left behind | What the resume rule does |
|---|---|---|
| Before QA, or before the checks finish | Code uncommitted; `working_on` names the task | Not done: re-run checks and QA |
| During or after brain edits, before staging | Code and brain uncommitted | Not done, even if the brain on disk says so |
| After staging, or when the commit fails | Staged, no commit | Not done: re-run checks, QA and the gate |
| After the commit, before advancing | One commit holds everything; its `working_on` names the next task | Done: continue with the next task |

These are instructions to an agent, not enforced code. The layout test keeps the text in place and the cold-reader trial samples one agent. An agent that ignores the protocol can still go wrong.

## Risks and dependencies

- **Order:** Task 3 needs Task 2 (same class), Task 6 needs Task 5 (`--scope STAGED`), Task 8 needs all. Tasks 4 and 7 are independent, but Task 7's diff expects Task 5 to be applied.
- **Stricter `--scope` may fail CI jobs** that pass on 4.3. The changelog says how to fix it.
- **The scope gate trusts the brain it reads.** An agent that widens `systems_in_scope` and stages that change passes the gate. The batch rule forbids it and the QA reviewer sees it in the diff; code does not block it.
- **`install_agent.py` does not use `FileTransaction`,** so containment does not cover it. It writes only when a human approves an install.

## Definition of Done

M9's completion criteria in `brain/50_ROADMAP.md` (Task 1) are the only definition of done.

## Execution

💡 **Recommended Model & Session:** Claude Opus (Thinking/Effort: High) in a new session.

💡 **Recommended Execution Command:** the tasks are sequential and most share files, so run them in one session.

```
kickoff execute the approved plan: docs/plans/2026-12-17-m9-transaction-safety-execution-integrity.md
```

Alternative execution options:

```
kickoff execute the approved plan: docs/plans/2026-12-17-m9-transaction-safety-execution-integrity.md using subagent-driven-development
```

```
kickoff execute the approved plan: docs/plans/2026-12-17-m9-transaction-safety-execution-integrity.md using subagent-driven-development; Flagship for design/judgment tasks and all reviewers, Balanced for known-cause fixes, Fast only for mechanical steps (file copies, record updates)
```
