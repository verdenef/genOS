import os
import re
import shutil
import stat
import tempfile
import unittest
import unittest.mock
from pathlib import Path

from genos_cli import kernel, profile_hashes, scaffold, update
from genos_cli.kernel import KERNEL, GenosError, framework_version
from genos_fixtures import link_dir


def set_version(agents: Path, version: str) -> None:
    text = agents.read_text(encoding="utf-8")
    agents.write_text(re.sub(r"(Framework Version:\*\*\s*)[0-9.]+", rf"\g<1>{version}", text, count=1), encoding="utf-8")


class UpdateCase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name).resolve()
        scaffold.init(self.root, sidecar=True)
        self.genos = self.root / "genOS"

    def tearDown(self):
        self._tmp.cleanup()

    def dsts(self, plan):
        return {change.dst: change.kind for change in plan.changes}


class TestPlanUpdate(UpdateCase):
    def test_obsolete_shipped_files_are_planned_for_removal_then_removed(self):
        old = self.genos / "guides" / "plans" / "2026-11-10-self-hosting-genos-plan.md"
        prompt = self.genos / "guides" / "prompts" / "workflow-01-kickoff.md"
        for path in (old, prompt):
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("old", encoding="utf-8")
        plan = update.plan_update(self.root)
        self.assertEqual(sorted(plan.obsolete), sorted([old, prompt]))
        update.apply_update(plan)
        self.assertFalse(old.exists() or prompt.exists())
        self.assertFalse(old.parent.exists())  # emptied guides/plans/ goes too

    def test_project_files_in_guides_plans_are_kept(self):
        mine = self.genos / "guides" / "plans" / "my-plan.md"
        mine.parent.mkdir(parents=True)
        mine.write_text("mine", encoding="utf-8")
        plan = update.plan_update(self.root)
        self.assertEqual(plan.obsolete, [])
        update.apply_update(plan)
        self.assertTrue(mine.exists())

    def test_fresh_install_is_up_to_date(self):
        plan = update.plan_update(self.root)
        self.assertEqual(plan.changes, [])
        self.assertEqual(plan.installed, plan.bundled)
        self.assertEqual(plan.genos, self.genos)

    def test_outdated_files_are_planned_then_applied(self):
        set_version(self.genos / "AGENTS.md", "3.3")
        (self.genos / "guides" / "prompts" / "doctor.md").write_text("old\n", encoding="utf-8")
        (self.genos / "guides" / "prompts" / "update.md").unlink()
        plan = update.plan_update(self.root)
        self.assertEqual(plan.installed, "3.3")
        self.assertEqual(
            self.dsts(plan),
            {
                self.genos / "AGENTS.md": "changed",
                self.genos / "guides" / "prompts" / "doctor.md": "changed",
                self.genos / "guides" / "prompts" / "update.md": "new",
            },
        )
        update.apply_update(plan)
        self.assertEqual(update.plan_update(self.root).changes, [])
        self.assertEqual((self.genos / "guides" / "prompts" / "doctor.md").read_bytes(), (KERNEL / "guides" / "prompts" / "doctor.md").read_bytes())

    def test_brain_gitignore_and_pointers_are_never_touched(self):
        set_version(self.genos / "AGENTS.md", "3.3")
        for path in (self.genos / "brain" / "00_PROJECT.md", self.genos / ".gitignore", self.root / "CLAUDE.md", self.root / "AGENTS.md"):
            path.write_text("project-owned\n", encoding="utf-8")
        plan = update.plan_update(self.root)
        update.apply_update(plan)
        for path in (self.genos / "brain" / "00_PROJECT.md", self.genos / ".gitignore", self.root / "CLAUDE.md", self.root / "AGENTS.md"):
            self.assertEqual(path.read_text(encoding="utf-8"), "project-owned\n", path)

    def test_pruned_profile_is_not_readded(self):
        shutil.rmtree(self.genos / "profiles" / "gamedev")
        plan = update.plan_update(self.root)
        self.assertEqual([c for c in plan.changes if "gamedev" in c.dst.parts], [])

    def test_agency_agent_with_shipped_name_is_shielded(self):
        skill = self.root / ".agents" / "skills" / "ponytail" / "SKILL.md"
        skill.write_text("<!-- genos:agency-agent source=x -->\n\nbody\n", encoding="utf-8")
        plan = update.plan_update(self.root)
        self.assertIn(skill, plan.shielded)
        self.assertNotIn(skill, self.dsts(plan))

    def test_project_files_genos_does_not_ship_are_ignored(self):
        own = self.root / ".agents" / "skills" / "my-agent" / "SKILL.md"
        own.parent.mkdir(parents=True)
        own.write_text("mine\n", encoding="utf-8")
        set_version(self.genos / "AGENTS.md", "3.3")
        update.apply_update(update.plan_update(self.root))
        self.assertEqual(own.read_text(encoding="utf-8"), "mine\n")

    def test_newer_install_is_refused(self):
        set_version(self.genos / "AGENTS.md", "99.0")
        with self.assertRaisesRegex(GenosError, "newer"):
            update.plan_update(self.root)

    def test_missing_install_points_to_init(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(GenosError, "genos init"):
                update.plan_update(Path(tmp))

    def test_line_ending_only_differences_are_up_to_date(self):
        for rel in ("AGENTS.md", "guides/prompts/doctor.md"):
            path = self.genos / rel
            lf = path.read_bytes().replace(b"\r\n", b"\n")
            for data in (lf, lf.replace(b"\n", b"\r\n")):
                path.write_bytes(data)
                self.assertEqual(update.plan_update(self.root).changes, [], rel)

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

    def test_root_install_license_is_project_owned(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            scaffold.init(root, sidecar=False)
            (root / "LICENSE").write_text("Proprietary\n", encoding="utf-8")
            set_version(root / "AGENTS.md", "3.3")
            plan = update.plan_update(root)
            update.apply_update(plan)
            self.assertEqual((root / "LICENSE").read_text(encoding="utf-8"), "Proprietary\n")
            self.assertNotIn(root / "LICENSE", self.dsts(plan))

    def test_root_install_deleted_license_is_not_readded(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            scaffold.init(root, sidecar=False)
            (root / "LICENSE").unlink()
            set_version(root / "AGENTS.md", "3.3")
            plan = update.plan_update(root)
            self.assertNotIn(root / "LICENSE", self.dsts(plan))
            update.apply_update(plan)
            self.assertFalse((root / "LICENSE").exists())

    def test_sidecar_license_is_updated(self):
        (self.genos / "LICENSE").write_text("modified\n", encoding="utf-8")
        self.assertEqual(self.dsts(update.plan_update(self.root)).get(self.genos / "LICENSE"), "changed")

    def test_agents_md_is_written_last_so_failed_update_can_rerun(self):
        set_version(self.genos / "AGENTS.md", "3.3")
        path = self.genos / "guides" / "prompts" / "doctor.md"
        path.write_text("old\n", encoding="utf-8")
        os.chmod(path, stat.S_IREAD)
        try:
            with self.assertRaises(OSError):
                update.apply_update(update.plan_update(self.root))
        finally:
            os.chmod(path, stat.S_IWRITE | stat.S_IREAD)
        self.assertEqual(framework_version(self.genos / "AGENTS.md"), "3.3")


    def test_mid_update_failure_restores_modified_deleted_and_removes_new_files(self):
        set_version(self.genos / "AGENTS.md", "3.3")
        doctor_md = self.genos / "guides" / "prompts" / "doctor.md"
        update_md = self.genos / "guides" / "prompts" / "update.md"
        obsolete = self.genos / "guides" / "plans" / "2026-11-10-self-hosting-genos-plan.md"
        doctor_md.write_text("old-doctor\n", encoding="utf-8")
        update_md.unlink()
        obsolete.parent.mkdir(parents=True, exist_ok=True)
        obsolete.write_text("old-plan\n", encoding="utf-8")

        plan = update.plan_update(self.root)
        real_unlink = update.FileTransaction.unlink

        def fail_on_unlink(txn, dst):
            real_unlink(txn, dst)
            raise OSError("injected failure after deleting obsolete file")

        with unittest.mock.patch.object(update.FileTransaction, "unlink", fail_on_unlink):
            with self.assertRaises(OSError):
                update.apply_update(plan)

        # Every modified, deleted, and created file is restored to pre-update state
        self.assertEqual(framework_version(self.genos / "AGENTS.md"), "3.3")
        self.assertEqual(doctor_md.read_text(encoding="utf-8"), "old-doctor\n")
        self.assertFalse(update_md.exists())
        self.assertTrue(obsolete.is_file())
        self.assertEqual(obsolete.read_text(encoding="utf-8"), "old-plan\n")

    def test_failed_rollback_raises_distinct_rollback_error_with_backup_path(self):
        doctor_md = self.genos / "guides" / "prompts" / "doctor.md"
        primary = OSError("primary failure")
        with unittest.mock.patch.object(
            kernel.FileTransaction, "_restore_file", side_effect=OSError("restore denied")
        ):
            with self.assertRaises(kernel.RollbackError) as ctx:
                with kernel.FileTransaction(self.root) as txn:
                    txn.write_bytes(doctor_md, b"partial\n")
                    raise primary
        msg = str(ctx.exception)
        self.assertIn("rollback failed", msg)
        self.assertIn("backups preserved at", msg)
        self.assertIs(ctx.exception.__cause__, primary)
        backup_dir = ctx.exception.backup_dir
        self.addCleanup(shutil.rmtree, backup_dir, True)
        self.assertTrue(backup_dir.is_dir())
        self.assertIn(str(backup_dir), msg)

    def test_backup_dir_removed_after_success_and_after_clean_rollback(self):
        target = self.genos / "guides" / "prompts" / "doctor.md"
        with kernel.FileTransaction(self.root) as txn:
            txn.write_bytes(target, b"new\n")
        self.assertFalse(txn.backup_dir.exists())
        with self.assertRaises(OSError):
            with kernel.FileTransaction(self.root) as txn2:
                txn2.write_bytes(target, b"newer\n")
                raise OSError("boom")
        self.assertFalse(txn2.backup_dir.exists())

    def test_update_through_a_linked_discovery_directory_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            shared = Path(tmp).resolve() / "agents"
            shutil.move(str(self.root / ".agents"), str(shared))
            link_dir(shared, self.root / ".agents")
            skill = next(shared.rglob("SKILL.md"))
            skill.write_bytes(b"shared by another project")
            with self.assertRaisesRegex(GenosError, "outside"):
                update.apply_update(update.plan_update(self.root))
            self.assertEqual(skill.read_bytes(), b"shared by another project")
            os.unlink(self.root / ".agents") if (self.root / ".agents").is_symlink() else os.rmdir(self.root / ".agents")

    def test_linked_plans_folder_with_nothing_obsolete_does_not_block_update(self):
        with tempfile.TemporaryDirectory() as tmp:
            set_version(self.genos / "AGENTS.md", "3.3")
            plans = self.genos / "guides" / "plans"
            link_dir(Path(tmp).resolve(), plans)
            update.apply_update(update.plan_update(self.root))
            self.assertTrue(plans.is_dir())
            os.unlink(plans) if plans.is_symlink() else os.rmdir(plans)

    def test_killed_update_is_finished_by_running_update_again(self):
        set_version(self.genos / "AGENTS.md", "3.3")
        for rel in ("guides/prompts/doctor.md", "guides/prompts/update.md"):
            (self.genos / rel).write_bytes(b"old\n")
        real_copy, done = update.FileTransaction.copy, []

        def die_after_one(txn, src, dst):
            if done:
                raise KeyboardInterrupt
            done.append(dst)
            real_copy(txn, src, dst)

        # A killed process never reaches rollback.
        with unittest.mock.patch.object(update.FileTransaction, "copy", die_after_one), \
                unittest.mock.patch.object(update.FileTransaction, "rollback", lambda *_: None):
            with self.assertRaises(KeyboardInterrupt):
                update.apply_update(update.plan_update(self.root))
        plan = update.plan_update(self.root)
        self.assertEqual(plan.installed, "3.3")
        update.apply_update(plan)
        self.assertEqual(update.plan_update(self.root).changes, [])

    def test_unlink_of_symlink_removes_link_not_target_and_rollback_restores_link(self):
        target = self.root / "outside-target.txt"
        target.write_text("precious\n", encoding="utf-8")
        link = self.root / "link.txt"
        try:
            os.symlink(target, link)
        except (OSError, NotImplementedError):
            self.skipTest("symlinks unavailable")
        with kernel.FileTransaction(self.root) as txn:
            txn.unlink(link)
        self.assertFalse(link.is_symlink())
        self.assertEqual(target.read_text(encoding="utf-8"), "precious\n")
        os.symlink(target, link)
        with self.assertRaises(OSError):
            with kernel.FileTransaction(self.root) as txn:
                txn.unlink(link)
                raise OSError("boom")
        self.assertTrue(link.is_symlink())
        self.assertTrue(os.path.samefile(link, target))  # not readlink: Windows adds a \\?\ prefix
        self.assertEqual(target.read_text(encoding="utf-8"), "precious\n")


class TestProfileConflicts(UpdateCase):
    def test_custom_local_profile_and_pruned_profile_are_untouched(self):
        local_override = self.genos / "profiles" / "local" / "custom-unity.yaml"
        local_override.parent.mkdir(parents=True)
        local_override.write_text("id: custom-unity\n", encoding="utf-8")
        shutil.rmtree(self.genos / "profiles" / "mobile")
        set_version(self.genos / "AGENTS.md", "4.0")

        plan = update.plan_update(self.root)
        self.assertEqual(plan.profile_conflicts, [])
        update.apply_update(plan)
        self.assertEqual(local_override.read_text(encoding="utf-8"), "id: custom-unity\n")
        self.assertFalse((self.genos / "profiles" / "mobile").exists())

    def test_profiles_local_is_never_planned_even_if_a_kernel_shipped_it(self):
        local = self.genos / "profiles" / "local" / "custom" / "profile.yaml"
        local.parent.mkdir(parents=True)
        local.write_text("id: custom\n", encoding="utf-8")
        real = update.kernel_files

        def with_local(paths):
            files = list(real(paths))
            return [*files, "profiles/local/custom/profile.yaml"] if "profiles" in paths else files

        with unittest.mock.patch.object(update, "kernel_files", side_effect=with_local):
            plan = update.plan_update(self.root)
        self.assertNotIn(local, self.dsts(plan))
        self.assertNotIn(local, [c.dst for c in plan.profile_conflicts])

    def test_new_file_in_kept_profile_is_planned_as_new_not_conflict(self):
        target = self.genos / "profiles" / "gamedev" / "profile.yaml"
        target.unlink()
        plan = update.plan_update(self.root)
        self.assertEqual(plan.profile_conflicts, [])
        self.assertEqual(self.dsts(plan).get(target), "new")

    def test_profiles_readme_is_framework_not_profile_conflict(self):
        readme = self.genos / "profiles" / "README.md"
        readme.write_text("old\n", encoding="utf-8")
        plan = update.plan_update(self.root)
        self.assertEqual(plan.profile_conflicts, [])
        self.assertEqual(self.dsts(plan).get(readme), "changed")

    def _allow(self, rel: str, *contents: bytes):
        """Pretend each of contents was shipped at rel by some earlier genOS release."""
        hashes = {profile_hashes.digest(c) for c in contents}
        hashes.add(profile_hashes.digest((KERNEL / rel).read_bytes()))
        return unittest.mock.patch.object(profile_hashes, "load", return_value={rel: frozenset(hashes)})

    def test_pristine_older_shipped_profile_is_a_normal_update_not_a_conflict(self):
        gamedev = self.genos / "profiles" / "gamedev" / "profile.yaml"
        older = b"# genOS 3.2 gamedev profile\nid: gamedev\n"
        gamedev.write_bytes(older)
        with self._allow("profiles/gamedev/profile.yaml", older):
            plan = update.plan_update(self.root)
        self.assertEqual(plan.profile_conflicts, [])
        self.assertEqual(self.dsts(plan).get(gamedev), "changed")
        update.apply_update(plan)
        self.assertEqual(gamedev.read_bytes(), (KERNEL / "profiles" / "gamedev" / "profile.yaml").read_bytes())

    def test_crlf_copy_of_a_shipped_version_is_pristine(self):
        gamedev = self.genos / "profiles" / "gamedev" / "profile.yaml"
        older = b"# genOS 3.2 gamedev profile\nid: gamedev\n"
        gamedev.write_bytes(older.replace(b"\n", b"\r\n"))
        with self._allow("profiles/gamedev/profile.yaml", older):
            plan = update.plan_update(self.root)
        self.assertEqual(plan.profile_conflicts, [])
        self.assertEqual(self.dsts(plan).get(gamedev), "changed")

    def test_edit_away_from_every_shipped_version_is_a_conflict(self):
        gamedev = self.genos / "profiles" / "gamedev" / "profile.yaml"
        older = b"# genOS 3.2 gamedev profile\nid: gamedev\n"
        gamedev.write_bytes(older + b"# team tweak\n")
        with self._allow("profiles/gamedev/profile.yaml", older):
            plan = update.plan_update(self.root)
        self.assertEqual([c.dst for c in plan.profile_conflicts], [gamedev])
        self.assertNotIn(gamedev, self.dsts(plan))

    def test_conflict_overwrite_is_rolled_back_when_a_later_step_fails(self):
        gamedev = self.genos / "profiles" / "gamedev" / "profile.yaml"
        edited = b"# Team custom edit\nid: gamedev\n"
        gamedev.write_bytes(edited)
        plan = update.plan_update(self.root)
        self.assertEqual([c.dst for c in plan.profile_conflicts], [gamedev])
        with unittest.mock.patch.object(update, "framework_version", return_value="0.0"):
            with self.assertRaisesRegex(GenosError, "post-update validation"):
                update.apply_update(plan, overwrite_profiles=True)
        self.assertEqual(gamedev.read_bytes(), edited)

    def test_keep_and_overwrite_are_mutually_exclusive(self):
        plan = update.plan_update(self.root)
        with self.assertRaisesRegex(GenosError, "at most one"):
            update.apply_update(plan, keep_profiles=True, overwrite_profiles=True)

    def test_modified_shipped_profile_is_flagged_and_never_silently_overwritten(self):
        gamedev = self.genos / "profiles" / "gamedev" / "profile.yaml"
        gamedev.write_text("# Team custom edit\nid: gamedev\n", encoding="utf-8")
        set_version(self.genos / "AGENTS.md", "4.0")

        plan = update.plan_update(self.root)
        self.assertEqual([c.dst for c in plan.profile_conflicts], [gamedev])
        self.assertNotIn(gamedev, self.dsts(plan))

        # Default apply_update refuses unresolved profile conflict without modifying files
        with self.assertRaisesRegex(GenosError, "profile conflict"):
            update.apply_update(plan)
        self.assertEqual(framework_version(self.genos / "AGENTS.md"), "4.0")
        self.assertEqual(gamedev.read_text(encoding="utf-8"), "# Team custom edit\nid: gamedev\n")

        # keep_profiles=True updates framework files and preserves modified profile
        update.apply_update(plan, keep_profiles=True)
        self.assertEqual(framework_version(self.genos / "AGENTS.md"), plan.bundled)
        self.assertEqual(gamedev.read_text(encoding="utf-8"), "# Team custom edit\nid: gamedev\n")

        # overwrite_profiles=True resets modified shipped profile to bundled default
        plan2 = update.plan_update(self.root)
        self.assertEqual([c.dst for c in plan2.profile_conflicts], [gamedev])
        update.apply_update(plan2, overwrite_profiles=True)
        self.assertEqual(gamedev.read_bytes(), (KERNEL / "profiles" / "gamedev" / "profile.yaml").read_bytes())


class TestChangelogSince(unittest.TestCase):
    TEXT = "# Changelog\n\n## 4.1 (2026-12-13)\n- a\n\n### Upgrading from 4.0\n- b\n\n## 4.0 (2026-12-12)\n- c\n\n## 3.3 (2026-12-12)\n- d\n"

    def test_returns_sections_newer_than_installed(self):
        self.assertEqual(update.changelog_since(self.TEXT, "4.0"), "## 4.1 (2026-12-13)\n- a\n\n### Upgrading from 4.0\n- b")

    def test_legacy_install_gets_every_release(self):
        notes = update.changelog_since(self.TEXT, kernel.LEGACY)
        self.assertIn("## 3.3", notes)
        self.assertIn("## 4.1", notes)

    def test_spans_several_releases(self):
        notes = update.changelog_since(self.TEXT, "3.3")
        self.assertIn("## 4.1", notes)
        self.assertIn("## 4.0", notes)
        self.assertNotIn("## 3.3", notes)

    def test_current_install_has_no_notes(self):
        self.assertEqual(update.changelog_since(self.TEXT, "4.1"), "")

    def test_real_changelog_shows_patch_notes_to_a_4_1_install(self):
        text = (Path(__file__).resolve().parents[1] / "CHANGELOG.md").read_text(encoding="utf-8")
        notes = update.changelog_since(text, "4.1")
        self.assertTrue(notes.startswith("## 4.4"), notes[:40])
        self.assertIn("## 4.2", notes)
        self.assertIn("## 4.1.1", notes)
        self.assertNotIn("## 4.1 (", notes)
