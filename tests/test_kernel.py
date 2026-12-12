import sys
import tempfile
import unittest
from pathlib import Path

from genos_cli import kernel

REPO = Path(__file__).resolve().parents[1]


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
