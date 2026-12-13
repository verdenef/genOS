"""Every profile's recommended agent exists in the live Agency catalog (GENOS_LIVE=1; network)."""
import os, re, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "guides" / "scripts"))
import install_agent  # noqa: E402

SOURCE_RE = re.compile(r'^\s*source:\s*"([^"]+)"', re.MULTILINE)


@unittest.skipUnless(os.environ.get("GENOS_LIVE") == "1", "live catalog check; set GENOS_LIVE=1")
class TestProfilesLive(unittest.TestCase):
    def test_profile_sources_exist_in_catalog(self):
        sha = install_agent.resolve_ref("main")
        print(f"\ncatalog commit: {sha}")
        catalog = set(install_agent.list_catalog("", ref=sha))  # full rel paths incl. .md
        checked, missing = 0, []
        for profile in sorted((ROOT / "profiles").glob("*/profile.yaml")):
            for url in SOURCE_RE.findall(profile.read_text(encoding="utf-8")):
                checked += 1
                rel = install_agent.normalize_agent_ref(url)[0]
                if rel not in catalog:
                    missing.append(f"{profile.parent.name}: {rel}")
        print(f"sources checked: {checked}")
        self.assertGreater(checked, 0, "no profile sources found; SOURCE_RE matched nothing")
        self.assertEqual(missing, [])
