from contextlib import redirect_stdout
import io
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import tomllib
import unittest

import setup_project


class ProjectSetupTests(unittest.TestCase):
    def make_directory(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        return Path(directory.name).resolve()

    def fixture(self):
        project = self.make_directory()
        profile = self.make_directory()
        package = profile / setup_project.PLUGIN_CACHE / "0.2.1"
        for path in setup_project.package_files(package, True).values():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b"packaged file\n")
        config = Path(".codex/config.toml")
        (package / config).write_bytes((setup_project.PACKAGE / config).read_bytes())
        role = package / ".codex/agents/qa.toml"
        role.parent.mkdir(parents=True)
        role.write_text('name = "qa"\n', encoding="utf-8")
        manifest = package / ".codex-plugin/plugin.json"
        manifest.parent.mkdir()
        manifest.write_text('{"version": "0.2.1"}', encoding="utf-8")
        return project, package, profile

    def run_setup(self, project, package, profile, *, apply=True, with_hooks=False):
        output = io.StringIO()
        with redirect_stdout(output):
            setup_project.setup(project, package, profile, apply=apply, with_hooks=with_hooks)
        return output.getvalue()

    def test_preview_does_not_write_to_project_or_profile(self):
        project, package, profile = self.fixture()
        output = self.run_setup(project, package, profile, apply=False)
        self.assertIn("Add: project.yaml", output)
        self.assertIn("Add: .codex/config.toml", output)
        self.assertIn("Link cached roles:", output)
        self.assertEqual([], list(project.iterdir()))
        self.assertFalse((profile / "agents").exists())

    def test_first_setup_uses_cached_roles_and_repeating_setup_is_a_no_op(self):
        project, package, profile = self.fixture()
        config = profile / "config.toml"
        config.write_bytes(b"# Personal settings\n")
        sources = setup_project.package_files(package, False)
        self.run_setup(project, package, profile)
        self.assertEqual(set(sources), {
            path.relative_to(project).as_posix() for path in project.rglob("*") if path.is_file()
        })
        link = profile / "agents" / setup_project.PLUGIN
        self.assertTrue((link / "qa.toml").samefile(package / ".codex/agents/qa.toml"))
        game_config = tomllib.loads((project / ".codex/config.toml").read_text(encoding="utf-8"))
        self.assertEqual({"agents": {"default_subagent_model": "gpt-6-luna"}}, game_config)
        self.assertEqual(b"# Personal settings\n", config.read_bytes())
        stamp = link.lstat().st_mtime_ns
        stamps = {relative: (project / relative).stat().st_mtime_ns for relative in sources}
        self.assertIn("0 new project files.", self.run_setup(project, package, profile))
        self.assertEqual(stamp, link.lstat().st_mtime_ns)
        self.assertEqual(stamps, {relative: (project / relative).stat().st_mtime_ns for relative in sources})

    def test_existing_paths_are_preserved_and_hooks_are_opt_in(self):
        project, package, profile = self.fixture()
        existing = {
            "AGENTS.md": b"Project rules\n",
            "scripts/codex/studio.py": b"Custom launcher\n",
            ".codex/config.toml": b'[agents]\ndefault_subagent_model = "other-model"\n',
            ".codex/agents/qa.toml": b'name = "project-qa"\n',
            ".codex/game-studios-runtime.json": b"Not a state file\n",
            ".codex/hooks.json": b"Custom hooks\n",
        }
        for relative, content in existing.items():
            path = project / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
        personal = profile / "agents" / setup_project.PLUGIN
        personal.mkdir(parents=True)
        (personal / "role.toml").write_bytes(b"Personal role")

        self.run_setup(project, package, profile)
        self.assertFalse((project / "scripts/codex/hooks.py").exists())
        self.run_setup(project, package, profile, with_hooks=True)
        for relative, content in existing.items():
            self.assertEqual(content, (project / relative).read_bytes())
        self.assertTrue((project / "scripts/codex/hooks.py").is_file())
        self.assertEqual(b"Personal role", (personal / "role.toml").read_bytes())
        self.assertEqual(b"packaged file\n", (project / "project.yaml").read_bytes())

    def test_creation_preserves_file_that_appeared_after_planning(self):
        path = self.make_directory() / "AGENTS.md"
        path.write_bytes(b"User file")
        setup_project.create_project_file(path, b"Bundled file")
        self.assertEqual(b"User file", path.read_bytes())

    def test_setup_does_not_write_through_a_project_directory_link(self):
        project, package, profile = self.fixture()
        external = self.make_directory()
        try:
            (project / "design").symlink_to(external, target_is_directory=True)
        except OSError as error:
            self.skipTest(f"Directory symlinks are unavailable: {error}")
        with self.assertRaisesRegex(ValueError, "through a link"):
            self.run_setup(project, package, profile)
        self.assertEqual([], list(external.iterdir()))
        self.assertFalse((profile / "agents").exists())

    def test_launcher_reads_shared_resources_from_the_codex_profile(self):
        project = self.make_directory()
        profile = self.make_directory() / "codex profile"
        cache = profile / "plugins/cache/codex-game-studios/codex-game-studios"
        for version in ("0.2.0", "0.2.9", "0.2.10"):
            helper = cache / version / ".codex/game-studios/hooks/yaml-helper.sh"
            helper.parent.mkdir(parents=True)
            helper.touch()
        local_helper = project / ".codex/game-studios/hooks/yaml-helper.sh"
        local_helper.parent.mkdir(parents=True)
        local_helper.touch()
        plugin_manifest = project / ".codex-plugin/plugin.json"
        plugin_manifest.parent.mkdir()
        plugin_manifest.write_text('{"name": "unrelated-plugin"}', encoding="utf-8")
        launcher = project / "scripts/codex/studio.py"
        launcher.parent.mkdir(parents=True)
        launcher.write_bytes((setup_project.PACKAGE / "scripts/codex/studio.py").read_bytes())
        result = subprocess.run(
            [sys.executable, str(launcher), "path", "hooks/yaml-helper.sh"], cwd=project,
            env={**os.environ, "CODEX_HOME": str(profile)}, capture_output=True,
            check=True, timeout=10,
        )
        expected = cache / "0.2.10/.codex/game-studios/hooks/yaml-helper.sh"
        self.assertEqual((expected.resolve().as_posix() + "\n").encode("utf-8"), result.stdout)
