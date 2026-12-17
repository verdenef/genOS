import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from genos_cli import kernel
from genos_fixtures import link_dir

REPO = Path(__file__).resolve().parents[1]


class TestTransactionContainment(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        base = Path(self._tmp.name).resolve()
        self.root, self.outside = base / "root", base / "outside"
        self.root.mkdir()
        self.outside.mkdir()
        self.sentinel = self.outside / "s.txt"
        self.sentinel.write_bytes(b"ORIG")

    def refused(self, action):
        with self.assertRaisesRegex(kernel.GenosError, "outside"):
            with kernel.FileTransaction(self.root) as txn:
                txn.write_bytes(self.root / "first.txt", b"x")
                action(txn)
        self.assertEqual(self.sentinel.read_bytes(), b"ORIG")
        self.assertEqual([p.name for p in self.outside.iterdir()], ["s.txt"])
        self.assertFalse((self.root / "first.txt").exists())

    def test_linked_parent_directory_is_refused(self):
        link_dir(self.outside, self.root / "d")
        self.refused(lambda t: t.write_bytes(self.root / "d" / "s.txt", b"NEW"))
        self.refused(lambda t: t.write_bytes(self.root / "d" / "sub" / "new.txt", b"NEW"))
        self.refused(lambda t: t.unlink(self.root / "d" / "s.txt"))
        self.refused(lambda t: t.rmdir_if_empty(self.root / "d"))

    def test_traversal_is_refused(self):
        self.refused(lambda t: t.write_bytes(self.root / ".." / "outside" / "s.txt", b"NEW"))
        self.refused(lambda t: t.unlink(self.root / ".." / "outside" / "s.txt"))

    def test_final_symlink_leaving_the_root_is_refused(self):
        for name, target in (("f.txt", self.sentinel), ("dangling.txt", self.outside / "new.txt")):
            try:
                os.symlink(target, self.root / name)
            except OSError:
                self.skipTest("symlinks unavailable")
            self.refused(lambda t, name=name: t.write_bytes(self.root / name, b"NEW"))

    def test_final_symlink_inside_the_root_updates_the_real_file_and_keeps_the_link(self):
        real, link = self.root / "AGENTS.md", self.root / "CLAUDE.md"
        real.write_bytes(b"old")
        try:
            os.symlink("AGENTS.md", link)
        except OSError:
            self.skipTest("symlinks unavailable")
        with kernel.FileTransaction(self.root) as txn:
            txn.write_bytes(link, b"new")
        self.assertTrue(link.is_symlink())
        self.assertEqual(real.read_bytes(), b"new")


class TestAtomicWrite(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name).resolve()
        self.file = self.root / "a.txt"
        self.file.write_bytes(b"old")

    def test_destination_is_never_partially_written(self):
        seen = []
        real_replace = os.replace

        def spy(src, dst):
            seen.append((Path(dst).read_bytes(), Path(src).read_bytes()))
            real_replace(src, dst)

        with mock.patch.object(kernel.os, "replace", spy):
            with kernel.FileTransaction(self.root) as txn:
                txn.write_bytes(self.file, b"new")
        self.assertEqual(seen, [(b"old", b"new")])
        self.assertEqual([p.name for p in self.root.iterdir()], ["a.txt"])

    def test_failed_replace_keeps_the_original_and_leaves_no_temp_file(self):
        with mock.patch.object(kernel.os, "replace", side_effect=OSError("denied")):
            with self.assertRaisesRegex(OSError, "denied"):
                with kernel.FileTransaction(self.root) as txn:
                    txn.write_bytes(self.file, b"new")
        self.assertEqual(self.file.read_bytes(), b"old")
        self.assertEqual([p.name for p in self.root.iterdir()], ["a.txt"])

    @unittest.skipIf(hasattr(os, "geteuid") and os.geteuid() == 0, "root ignores the read-only bit")
    def test_read_only_destination_fails_cleanly_and_can_be_retried(self):
        self.file.chmod(0o444)
        with self.assertRaises(OSError):
            with kernel.FileTransaction(self.root) as txn:
                txn.write_bytes(self.file, b"new")
        self.assertEqual([p.name for p in self.root.iterdir()], ["a.txt"])
        self.file.chmod(0o666)
        with kernel.FileTransaction(self.root) as txn:
            txn.write_bytes(self.file, b"new")
        self.assertEqual(self.file.read_bytes(), b"new")

    @unittest.skipIf(os.name == "nt", "mode bits are POSIX-only")
    def test_mode_is_preserved(self):
        self.file.chmod(0o755)
        with kernel.FileTransaction(self.root) as txn:
            txn.write_bytes(self.file, b"new")
        self.assertEqual(self.file.stat().st_mode & 0o777, 0o755)


class TestKernel(unittest.TestCase):
    def test_source_checkout_kernel_is_repo_root(self):
        self.assertEqual(kernel.KERNEL, REPO)

    def test_framework_version_reads_agents_header(self):
        self.assertRegex(kernel.framework_version(REPO / "AGENTS.md"), r"^\d+(\.\d+)+$")

    def test_pointer_and_missing_files_have_no_version(self):
        with tempfile.TemporaryDirectory() as tmp:
            pointer = Path(tmp) / "AGENTS.md"
            pointer.write_text("Read and follow `genOS/AGENTS.md`.\n", encoding="utf-8")
            self.assertIsNone(kernel.framework_version(pointer))
            self.assertIsNone(kernel.framework_version(Path(tmp) / "missing.md"))

    def test_version_key_orders_numerically(self):
        self.assertLess(kernel.version_key("4.9"), kernel.version_key("4.10"))

    def test_kernel_files_lists_kernel_and_skips_bytecode(self):
        files = kernel.kernel_files(("AGENTS.md", "guides"))
        self.assertIn("AGENTS.md", files)
        self.assertIn("guides/scripts/doctor.py", files)
        self.assertEqual([f for f in files if "__pycache__" in f or f.endswith(".pyc")], [])

    def test_find_install_skips_pointer_and_finds_sidecar(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.assertIsNone(kernel.find_install(root))
            (root / "genOS").mkdir()
            (root / "genOS" / "AGENTS.md").write_text("> **Framework Version:** 4.0\n", encoding="utf-8")
            (root / "AGENTS.md").write_text("Read and follow `genOS/AGENTS.md`.\n", encoding="utf-8")
            self.assertEqual(kernel.find_install(root), root / "genOS")

    def test_load_script_imports_bundled_doctor(self):
        self.assertIsInstance(kernel.load_script("doctor").SCHEMA_VERSION, int)

    @unittest.skipIf(sys.version_info < (3, 11), "tomllib needs Python 3.11")
    def test_wheel_bundles_exactly_the_kernel_manifest(self):
        import tomllib

        data = tomllib.loads((REPO / "pyproject.toml").read_text(encoding="utf-8"))
        bundled = data["tool"]["hatch"]["build"]["targets"]["wheel"]["force-include"]
        self.assertEqual(set(bundled), {*kernel.KERNEL_PATHS, *kernel.DISCOVERY_PATHS, "CLAUDE.md"})
        self.assertEqual([k for k, v in bundled.items() if v != f"genos_cli/kernel/{k}"], [])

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
