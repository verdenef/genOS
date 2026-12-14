import io
import json
import sys
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest.mock import patch

SCRIPTS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS_DIR))

import install_agent  # noqa: E402


SHA = "a" * 40
SHA2 = "b" * 40

SAMPLE_UPSTREAM_MD = """---
name: Frontend Developer
description: Expert UI builder: handles React, "quotes", and performance
color: cyan
---

# Frontend Developer Agent Personality

Always keep components modular.
"""


class TestInstallAgent(unittest.TestCase):
    def test_normalize_agent_ref_formats(self):
        rel, slug, url = install_agent.normalize_agent_ref("engineering/engineering-frontend-developer.md")
        self.assertEqual(rel, "engineering/engineering-frontend-developer.md")
        self.assertEqual(slug, "engineering-frontend-developer")
        self.assertEqual(
            url,
            "https://raw.githubusercontent.com/msitarzewski/agency-agents/main/engineering/engineering-frontend-developer.md",
        )

        rel2, slug2, url2 = install_agent.normalize_agent_ref(
            "https://github.com/msitarzewski/agency-agents/blob/main/game-development/game-designer.md"
        )
        self.assertEqual(rel2, "game-development/game-designer.md")
        self.assertEqual(slug2, "game-designer")
        self.assertEqual(
            url2,
            "https://raw.githubusercontent.com/msitarzewski/agency-agents/main/game-development/game-designer.md",
        )

        rel3, slug3, _ = install_agent.normalize_agent_ref("design/design-ui-designer")
        self.assertEqual(rel3, "design/design-ui-designer.md")
        self.assertEqual(slug3, "design-ui-designer")

        # Test URL with query string and fragment
        rel4, slug4, url4 = install_agent.normalize_agent_ref(
            "https://raw.githubusercontent.com/msitarzewski/agency-agents/main/design/ui.md?plain=1#L5"
        )
        self.assertEqual(rel4, "design/ui.md")
        self.assertEqual(slug4, "ui")
        self.assertEqual(
            url4,
            "https://raw.githubusercontent.com/msitarzewski/agency-agents/main/design/ui.md",
        )

    def test_normalize_rejects_traversal_and_foreign_urls(self):
        with self.assertRaises(ValueError):
            install_agent.normalize_agent_ref("../secrets.md")
        with self.assertRaises(ValueError):
            install_agent.normalize_agent_ref("https://example.com/malicious.md")

    def test_parse_upstream_agent_preserves_body_and_extracts_description(self):
        desc, body = install_agent.parse_upstream_agent(SAMPLE_UPSTREAM_MD)
        self.assertEqual(desc, 'Expert UI builder: handles React, "quotes", and performance')
        self.assertTrue(body.startswith("# Frontend Developer Agent Personality"))
        self.assertIn("Always keep components modular.", body)

    def test_parse_upstream_agent_missing_frontmatter_fallback(self):
        desc, body = install_agent.parse_upstream_agent("# Plain Persona\n\nFollow rules.\n")
        self.assertEqual(desc, install_agent.DEFAULT_DESCRIPTION)
        self.assertTrue(body.startswith("# Plain Persona"))

    def test_detect_repo_root_standalone_and_nested(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()  # runner TEMP may be an 8.3 short path
            # Standalone genOS repo at root (even if named genOS, has .git)
            standalone_git_dir = root / "genOS"
            standalone_git_script_dir = standalone_git_dir / "guides" / "scripts"
            standalone_git_script_dir.mkdir(parents=True)
            (standalone_git_dir / "AGENTS.md").write_text("# kernel", encoding="utf-8")
            (standalone_git_dir / ".git").mkdir()
            self.assertEqual(install_agent.detect_repo_root(standalone_git_script_dir), standalone_git_dir)

            # Nested inside <project>/genOS/
            project = root / "my-game"
            nested_script_dir = project / "genOS" / "guides" / "scripts"
            nested_script_dir.mkdir(parents=True)
            (project / "genOS" / "AGENTS.md").write_text("# kernel", encoding="utf-8")
            self.assertEqual(install_agent.detect_repo_root(nested_script_dir), project)

    def test_install_agent_writes_both_targets_and_respects_force(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo_root = Path(tmp)
            result = install_agent.install_agent(
                "engineering/engineering-frontend-developer.md",
                repo_root=repo_root,
                force=False,
                fetcher=self._fake_fetcher(),
            )
            skill_path = repo_root / ".agents" / "skills" / "engineering-frontend-developer" / "SKILL.md"
            rule_path = repo_root / ".cursor" / "rules" / "engineering-frontend-developer.mdc"
            self.assertTrue(skill_path.exists())
            self.assertTrue(rule_path.exists())
            self.assertEqual(result["status"], "installed")

            skill_text = skill_path.read_text(encoding="utf-8")
            self.assertIn("name: engineering-frontend-developer\n", skill_text)
            self.assertIn(
                'description: "Expert UI builder: handles React, \\"quotes\\", and performance"\n',
                skill_text,
            )
            self.assertIn("# Frontend Developer Agent Personality", skill_text)

            rule_text = rule_path.read_text(encoding="utf-8")
            self.assertIn('globs: ""\n', rule_text)
            self.assertIn("alwaysApply: false\n", rule_text)
            self.assertIn("Always keep components modular.", rule_text)

            # Existing custom file is preserved when force=False
            marked_edit = rule_path.read_text(encoding="utf-8") + "\ncustom local edit"
            rule_path.write_text(marked_edit, encoding="utf-8")
            res_skip = install_agent.install_agent(
                "engineering/engineering-frontend-developer.md",
                repo_root=repo_root,
                force=False,
                fetcher=self._fake_fetcher(),
            )
            self.assertEqual(res_skip["status"], "skipped")
            self.assertEqual(rule_path.read_text(encoding="utf-8"), marked_edit)

            # Force overwrites cleanly
            res_force = install_agent.install_agent(
                "engineering/engineering-frontend-developer.md",
                repo_root=repo_root,
                force=True,
                fetcher=self._fake_fetcher(),
            )
            self.assertEqual(res_force["status"], "installed")
            self.assertIn("# Frontend Developer Agent Personality", rule_path.read_text(encoding="utf-8"))

    def test_install_agent_writes_nothing_on_http_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo_root = Path(tmp)

            def failing_fetch(url):
                if "/commits/" in url:
                    return json.dumps({"sha": SHA})
                raise urllib.error.HTTPError(url, 404, "Not Found", {}, io.BytesIO(b""))

            with self.assertRaises(urllib.error.HTTPError) as ctx:
                install_agent.install_agent(
                    "engineering/does-not-exist.md",
                    repo_root=repo_root,
                    fetcher=failing_fetch,
                )
            ctx.exception.close()
            self.assertFalse((repo_root / ".agents").exists())
            self.assertFalse((repo_root / ".cursor").exists())

    def test_list_catalog_filters_meta_docs_and_applies_query(self):
        fake_tree = json.dumps({
            "tree": [
                {"path": "README.md", "type": "blob"},
                {"path": "CONTRIBUTING.md", "type": "blob"},
                {"path": "engineering/engineering-frontend-developer.md", "type": "blob"},
                {"path": "game-development/game-designer.md", "type": "blob"},
                {"path": "docs/guide.md", "type": "blob"},
            ]
        })
        all_agents = install_agent.list_catalog(fetcher=lambda _u: fake_tree)
        self.assertEqual(
            all_agents,
            ["engineering/engineering-frontend-developer.md", "game-development/game-designer.md"],
        )
        filtered = install_agent.list_catalog(query="frontend", fetcher=lambda _u: fake_tree)
        self.assertEqual(filtered, ["engineering/engineering-frontend-developer.md"])

    def test_list_catalog_raises_on_missing_tree_key(self):
        bad_response = json.dumps({"message": "API rate limit exceeded"})
        with self.assertRaises(ValueError):
            install_agent.list_catalog(fetcher=lambda _u: bad_response)

    def test_main_list_catches_value_error_and_prints_stderr(self):
        stderr_capture = io.StringIO()
        with patch("install_agent.resolve_ref", return_value=SHA), patch(
            "install_agent.list_catalog",
            side_effect=ValueError("Invalid catalog response from GitHub API: rate limit"),
        ), patch("sys.stderr", stderr_capture):
            exit_code = install_agent.main(["--list"])
        self.assertEqual(exit_code, 1)
        self.assertIn("ERROR: Could not fetch catalog", stderr_capture.getvalue())
        self.assertIn("rate limit", stderr_capture.getvalue())

    def test_normalize_agent_ref_supports_tree_urls(self):
        rel, slug, url = install_agent.normalize_agent_ref(
            "https://github.com/msitarzewski/agency-agents/tree/main/engineering/backend-architect.md"
        )
        self.assertEqual(rel, "engineering/backend-architect.md")
        self.assertEqual(slug, "backend-architect")
        self.assertEqual(
            url,
            "https://raw.githubusercontent.com/msitarzewski/agency-agents/main/engineering/backend-architect.md",
        )

    def test_parse_upstream_agent_handles_utf8_bom(self):
        bom_text = "\ufeff" + SAMPLE_UPSTREAM_MD
        desc, body = install_agent.parse_upstream_agent(bom_text)
        self.assertEqual(desc, 'Expert UI builder: handles React, "quotes", and performance')
        self.assertTrue(body.startswith("# Frontend Developer Agent Personality"))
        self.assertIn("Always keep components modular.", body)

    def test_installed_files_carry_provenance_marker(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo_root = Path(tmp)
            install_agent.install_agent(
                "engineering/engineering-frontend-developer.md",
                repo_root=repo_root,
                fetcher=self._fake_fetcher(),
            )
            marker = f"<!-- genos:agency-agent source=msitarzewski/agency-agents/engineering/engineering-frontend-developer.md@{SHA} -->"
            skill_text = (repo_root / ".agents" / "skills" / "engineering-frontend-developer" / "SKILL.md").read_text(encoding="utf-8")
            rule_text = (repo_root / ".cursor" / "rules" / "engineering-frontend-developer.mdc").read_text(encoding="utf-8")
            self.assertTrue(skill_text.startswith("---\nname: engineering-frontend-developer\n"))
            self.assertIn(marker, skill_text)
            self.assertIn(marker, rule_text)

    def _fake_fetcher(self, calls=None):
        def fetch(url):
            if calls is not None:
                calls.append(url)
            if url.endswith("/commits/main"):
                return json.dumps({"sha": SHA})
            return SAMPLE_UPSTREAM_MD
        return fetch

    def test_resolve_ref_calls_commits_api_and_returns_sha(self):
        calls = []
        sha = install_agent.resolve_ref("main", fetcher=self._fake_fetcher(calls))
        self.assertEqual(sha, SHA)
        self.assertEqual(calls, ["https://api.github.com/repos/msitarzewski/agency-agents/commits/main"])

    def test_resolve_ref_returns_full_sha_without_fetch(self):
        def boom(_url):
            raise AssertionError("no fetch expected")
        self.assertEqual(install_agent.resolve_ref(SHA2, fetcher=boom), SHA2)

    def test_resolve_ref_failure_is_a_clear_value_error(self):
        with self.assertRaises(ValueError) as ctx:
            install_agent.resolve_ref("nope", fetcher=lambda _u: json.dumps({"message": "No commit found"}))
        self.assertIn("nope", str(ctx.exception))
        self.assertIn("No commit found", str(ctx.exception))

    def test_install_agent_fetches_from_resolved_sha(self):
        with tempfile.TemporaryDirectory() as tmp:
            calls = []
            install_agent.install_agent(
                "engineering/engineering-frontend-developer.md",
                repo_root=Path(tmp),
                ref="main",
                fetcher=self._fake_fetcher(calls),
            )
            self.assertIn(
                f"https://raw.githubusercontent.com/msitarzewski/agency-agents/{SHA}/engineering/engineering-frontend-developer.md",
                calls,
            )
            self.assertNotIn("/main/engineering", "".join(calls))

    def test_install_agent_with_sha_ref_skips_resolution(self):
        with tempfile.TemporaryDirectory() as tmp:
            calls = []
            install_agent.install_agent(
                "engineering/x.md",
                repo_root=Path(tmp),
                ref=SHA2,
                fetcher=self._fake_fetcher(calls),
            )
            self.assertEqual(
                calls, [f"https://raw.githubusercontent.com/msitarzewski/agency-agents/{SHA2}/engineering/x.md"]
            )
            skill = (Path(tmp) / ".agents" / "skills" / "x" / "SKILL.md").read_text(encoding="utf-8")
            self.assertIn(f"source=msitarzewski/agency-agents/engineering/x.md@{SHA2} -->", skill)

    def test_old_marker_without_sha_is_still_project_installed(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo_root = Path(tmp)
            old = repo_root / ".agents" / "skills" / "engineering-frontend-developer" / "SKILL.md"
            old.parent.mkdir(parents=True)
            old.write_text(
                "---\nname: x\n---\n\n<!-- genos:agency-agent source=msitarzewski/agency-agents/engineering/engineering-frontend-developer.md -->\n\nold\n",
                encoding="utf-8",
            )
            res = install_agent.install_agent(
                "engineering/engineering-frontend-developer.md",
                repo_root=repo_root,
                force=True,
                fetcher=self._fake_fetcher(),
            )
            self.assertEqual(res["status"], "installed")
            self.assertIn(f"@{SHA} -->", old.read_text(encoding="utf-8"))

    def test_list_catalog_uses_tree_at_ref(self):
        calls = []

        def fetch(url):
            calls.append(url)
            return json.dumps({"tree": [{"path": "engineering/a.md", "type": "blob"}]})

        self.assertEqual(install_agent.list_catalog(ref=SHA2, fetcher=fetch), ["engineering/a.md"])
        self.assertEqual(
            calls,
            [f"https://api.github.com/repos/msitarzewski/agency-agents/git/trees/{SHA2}?recursive=1"],
        )

    def test_main_passes_ref_through(self):
        with patch("install_agent.install_agent") as inst:
            inst.return_value = {"status": "installed", "slug": "x", "skill": "s", "rule": "r"}
            code = install_agent.main(["--root", ".", "--ref", SHA2, "engineering/x"])
        self.assertEqual(code, 0)
        self.assertEqual(inst.call_args.kwargs["ref"], SHA2)

    def test_main_resolves_default_ref_once_for_all_agents(self):
        with patch("install_agent.resolve_ref", return_value=SHA) as res, patch("install_agent.install_agent") as inst:
            inst.return_value = {"status": "installed", "slug": "x", "skill": "s", "rule": "r"}
            install_agent.main(["--root", ".", "engineering/x", "engineering/y"])
        res.assert_called_once_with("main")
        self.assertEqual([c.kwargs["ref"] for c in inst.call_args_list], [SHA, SHA])

    def test_two_agents_with_main_make_one_commits_api_call(self):
        with tempfile.TemporaryDirectory() as tmp:
            calls = []
            fake = self._fake_fetcher(calls)

            def urlopen(req, timeout=None):
                return io.BytesIO(fake(req.full_url).encode("utf-8"))

            with patch("urllib.request.urlopen", side_effect=urlopen):
                code = install_agent.main(["--root", tmp, "engineering/x", "engineering/y"])
            self.assertEqual(code, 0)
            self.assertEqual(len([u for u in calls if "/commits/" in u]), 1)

    def test_resolve_ref_http_error_names_ref_and_status(self):
        def fetch(url):
            raise urllib.error.HTTPError(url, 422, "Unprocessable Entity", {}, io.BytesIO(b""))

        with self.assertRaises(ValueError) as ctx:
            install_agent.resolve_ref("nope", fetcher=fetch)
        self.assertIn("'nope'", str(ctx.exception))
        self.assertIn("422", str(ctx.exception))

    def test_main_reports_ref_resolution_failure(self):
        stderr_capture = io.StringIO()
        with patch("install_agent.resolve_ref", side_effect=ValueError("Could not resolve ref 'zz'")), patch("sys.stderr", stderr_capture):
            code = install_agent.main(["--root", ".", "--ref", "zz", "engineering/x"])
        self.assertEqual(code, 1)
        self.assertIn("Could not resolve ref", stderr_capture.getvalue())

    def test_refuses_to_overwrite_core_skill_even_with_force(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo_root = Path(tmp)
            core = repo_root / ".agents" / "skills" / "ponytail" / "SKILL.md"
            core.parent.mkdir(parents=True)
            core.write_text("---\nname: ponytail\n---\n\nCore rules.\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                install_agent.install_agent(
                    "engineering/ponytail.md",
                    repo_root=repo_root,
                    force=True,
                    fetcher=lambda _url: SAMPLE_UPSTREAM_MD,
                )
            self.assertEqual(core.read_text(encoding="utf-8"), "---\nname: ponytail\n---\n\nCore rules.\n")
            self.assertFalse((repo_root / ".cursor" / "rules" / "ponytail.mdc").exists())

    def test_fetch_text_decodes_utf8_bom(self):
        mock_resp = io.BytesIO(b"\xef\xbb\xbf# Hello BOM")
        with patch("urllib.request.urlopen") as mock_urlopen:
            mock_urlopen.return_value.__enter__.return_value = mock_resp
            text = install_agent.fetch_text("https://example.com/file.md")
            self.assertEqual(text, "# Hello BOM")

    def test_cross_category_slug_collision_is_rejected_with_or_without_force(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo_root = Path(tmp)
            res1 = install_agent.install_agent(
                "engineering/backend-architect.md",
                repo_root=repo_root,
                force=False,
                fetcher=self._fake_fetcher(),
            )
            self.assertEqual(res1["status"], "installed")
            skill_path = repo_root / ".agents" / "skills" / "backend-architect" / "SKILL.md"
            original = skill_path.read_text(encoding="utf-8")

            for force in (False, True):
                with self.subTest(force=force):
                    with self.assertRaisesRegex(ValueError, "engineering/backend-architect.md"):
                        install_agent.install_agent(
                            "design/backend-architect.md",
                            repo_root=repo_root,
                            force=force,
                            fetcher=self._fake_fetcher(),
                        )
                    self.assertEqual(skill_path.read_text(encoding="utf-8"), original)

    def test_core_skill_collision_is_rejected_even_when_force_is_false_and_both_files_exist(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo_root = Path(tmp)
            core_skill = repo_root / ".agents" / "skills" / "ponytail" / "SKILL.md"
            core_rule = repo_root / ".cursor" / "rules" / "ponytail.mdc"
            core_skill.parent.mkdir(parents=True)
            core_rule.parent.mkdir(parents=True)
            core_skill.write_text("---\nname: ponytail\n---\n\nCore skill.\n", encoding="utf-8")
            core_rule.write_text("---\ndescription: core\n---\n\nCore rule.\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "not an installed Agency agent"):
                install_agent.install_agent(
                    "engineering/ponytail.md",
                    repo_root=repo_root,
                    force=False,
                    fetcher=self._fake_fetcher(),
                )
            self.assertIn("Core skill.", core_skill.read_text(encoding="utf-8"))

    def test_standalone_core_cursor_rule_collision_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo_root = Path(tmp)
            core_rule = repo_root / ".cursor" / "rules" / "genos.mdc"
            core_rule.parent.mkdir(parents=True)
            core_rule.write_text("---\ndescription: genOS kernel\n---\n", encoding="utf-8")
            for force in (False, True):
                with self.subTest(force=force):
                    with self.assertRaisesRegex(ValueError, "not an installed Agency agent"):
                        install_agent.install_agent(
                            "engineering/genos.md",
                            repo_root=repo_root,
                            force=force,
                            fetcher=self._fake_fetcher(),
                        )
            self.assertFalse((repo_root / ".agents" / "skills" / "genos" / "SKILL.md").exists())

    def test_unmarked_rule_with_marked_skill_is_rejected_under_force(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo_root = Path(tmp)
            install_agent.install_agent(
                "engineering/backend-architect.md", repo_root=repo_root, fetcher=self._fake_fetcher()
            )
            rule_path = repo_root / ".cursor" / "rules" / "backend-architect.mdc"
            rule_path.write_bytes(b"---\ndescription: core rule\n---\n\nCore rule.\n")
            original = rule_path.read_bytes()
            skill_path = repo_root / ".agents" / "skills" / "backend-architect" / "SKILL.md"
            skill_before = skill_path.read_bytes()
            with self.assertRaisesRegex(ValueError, "not an installed Agency agent"):
                install_agent.install_agent(
                    "engineering/backend-architect.md",
                    repo_root=repo_root,
                    force=True,
                    fetcher=self._fake_fetcher(),
                )
            self.assertEqual(rule_path.read_bytes(), original)
            self.assertEqual(skill_path.read_bytes(), skill_before)

    def test_unmarked_skill_error_does_not_invite_blind_deletion(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo_root = Path(tmp)
            core_skill = repo_root / ".agents" / "skills" / "ponytail" / "SKILL.md"
            core_skill.parent.mkdir(parents=True)
            core_skill.write_text("---\nname: ponytail\n---\n\nCore skill.\n", encoding="utf-8")
            with self.assertRaises(ValueError) as ctx:
                install_agent.install_agent(
                    "engineering/ponytail.md", repo_root=repo_root, fetcher=self._fake_fetcher()
                )
            msg = str(ctx.exception)
            self.assertNotIn("if you really want to reinstall", msg)
            self.assertIn("cannot be installed under that slug", msg)
            self.assertIn("pre-3.3", msg)

    def test_normalize_strips_leading_dot_slash(self):
        rel, slug, _ = install_agent.normalize_agent_ref("./engineering/backend-architect.md")
        self.assertEqual(rel, "engineering/backend-architect.md")
        self.assertEqual(slug, "backend-architect")
        rel2, _, _ = install_agent.normalize_agent_ref(".\\engineering\\backend-architect.md")
        self.assertEqual(rel2, "engineering/backend-architect.md")

    def test_reinstall_via_dot_slash_ref_is_not_a_collision(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo_root = Path(tmp)
            install_agent.install_agent(
                "engineering/backend-architect.md", repo_root=repo_root, fetcher=self._fake_fetcher()
            )
            res = install_agent.install_agent(
                "./engineering/backend-architect.md", repo_root=repo_root, fetcher=self._fake_fetcher()
            )
            self.assertEqual(res["status"], "skipped")

    def test_provenance_source_table(self):
        src = "msitarzewski/agency-agents/engineering/x.md"
        cases = {
            "sha": (f"<!-- genos:agency-agent source={src}@{'a' * 40} -->\n\nbody", src),
            "no_sha": (f"<!-- genos:agency-agent source={src} -->\n\nbody", src),
            "crlf": (f"---\r\nname: x\r\n---\r\n\r\n<!-- genos:agency-agent source={src}@{'a' * 40} -->\r\n\r\nbody", src),
            "bom": (f"﻿<!-- genos:agency-agent source={src} -->\n", src),
            "no_space_close": (f"<!-- genos:agency-agent source={src}-->\n", src),
            "no_source": ("<!-- genos:agency-agent -->\n", ""),
            "absent": ("just text\n", None),
        }
        for name, (text, expected) in cases.items():
            with self.subTest(name):
                self.assertEqual(install_agent._provenance_source(text), expected)


if __name__ == "__main__":
    unittest.main()
