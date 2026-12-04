from contextlib import redirect_stdout
import io
from pathlib import Path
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
        package = self.make_directory()
        for path in setup_project.package_files(package, True).values():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b"packaged file\n")
        for component in setup_project.COMPONENT_FILES.values():
            for source in component.values():
                path = package / source
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(f"component: {source}\n".encode())
        config = Path(".codex/config.toml")
        (package / config).write_bytes((setup_project.PACKAGE / config).read_bytes())
        agent_template = setup_project.PROJECT_TEMPLATES["AGENTS.md"]
        (package / agent_template).write_bytes((setup_project.PACKAGE / agent_template).read_bytes())
        return project, package

    def run_setup(self, project, package, *, apply=True, with_hooks=False):
        output = io.StringIO()
        with redirect_stdout(output):
            setup_project.setup(project, package, apply=apply, with_hooks=with_hooks)
        return output.getvalue()

    def test_preview_does_not_write_to_project_or_profile(self):
        project, package = self.fixture()
        output = self.run_setup(project, package, apply=False)
        self.assertIn("Add: project.yaml", output)
        self.assertIn("Add: .codex/config.toml", output)
        self.assertEqual([], list(project.iterdir()))

    def test_first_setup_creates_only_project_files_and_repeat_is_a_no_op(self):
        project, package = self.fixture()
        sources = setup_project.package_files(package, False)
        self.run_setup(project, package)
        self.assertEqual(set(sources), {
            path.relative_to(project).as_posix() for path in project.rglob("*") if path.is_file()
        })
        self.assertFalse((project / "scripts/codex/studio.py").exists())
        self.assertFalse((project / ".codex/game-studios").exists())
        self.assertFalse((project / ".codex/game-studios-LICENSE").exists())
        project_agents = (project / "AGENTS.md").read_text(encoding="utf-8")
        self.assertIn("Technology Stack", project_agents)
        self.assertNotIn("## Agent skills", project_agents)
        self.assertNotIn("DaemonSharps/codex-game-studios", project_agents)
        self.assertIn("prefer built-in agents", project_agents)
        self.assertIn("only when no project config already exists", project_agents)
        game_config = tomllib.loads((project / ".codex/config.toml").read_text(encoding="utf-8"))
        self.assertEqual({"agents": {"default_subagent_model": "gpt-6-luna"}}, game_config)
        stamps = {relative: (project / relative).stat().st_mtime_ns for relative in sources}
        self.assertIn("0 new project files.", self.run_setup(project, package))
        self.assertEqual(stamps, {relative: (project / relative).stat().st_mtime_ns for relative in sources})

    def test_existing_paths_are_preserved_and_hooks_are_opt_in(self):
        project, package = self.fixture()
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
        self.run_setup(project, package)
        self.assertFalse((project / "scripts/codex/hooks.py").exists())
        self.run_setup(project, package, with_hooks=True)
        for relative, content in existing.items():
            self.assertEqual(content, (project / relative).read_bytes())
        self.assertTrue((project / "scripts/codex/hooks.py").is_file())
        self.assertEqual(b"packaged file\n", (project / "project.yaml").read_bytes())

    def test_creation_preserves_file_that_appeared_after_planning(self):
        path = self.make_directory() / "AGENTS.md"
        path.write_bytes(b"User file")
        self.assertFalse(setup_project.create_project_file(path, b"Bundled file"))
        self.assertEqual(b"User file", path.read_bytes())

    def test_creation_publishes_a_complete_file_atomically(self):
        path = self.make_directory() / "AGENTS.md"
        content = b"Complete project instructions\n"
        self.assertTrue(setup_project.create_project_file(path, content))
        self.assertEqual(content, path.read_bytes())
        self.assertEqual([path], list(path.parent.glob("AGENTS.md")))
        self.assertEqual([], list(path.parent.glob(".cgs-*")))

    def test_godot_parse_check_component_has_preview_and_no_profile_side_effects(self):
        project, package = self.fixture()
        destination = project / ".codex/game-studios/scripts/godot-parse-check.gd"
        source = package / ".codex/game-studios/scripts/godot-parse-check.gd"
        output = io.StringIO()
        with redirect_stdout(output):
            setup_project.setup(project, package, apply=False, component="godot-parse-check")
        self.assertIn("1 new project files.", output.getvalue())
        self.assertIn("Add: .codex/game-studios/scripts/godot-parse-check.gd", output.getvalue())
        self.assertFalse(destination.exists())
        self.assertFalse((project / "scripts/codex/studio.py").exists())

        with redirect_stdout(io.StringIO()):
            setup_project.setup(project, package, apply=True, component="godot-parse-check")
        self.assertEqual(source.read_bytes(), destination.read_bytes())
        output = io.StringIO()
        with redirect_stdout(output):
            setup_project.setup(project, package, apply=True, component="godot-parse-check")
        self.assertIn("0 new project files.", output.getvalue())
        self.assertEqual(source.read_bytes(), destination.read_bytes())

    def test_godot_component_preserves_an_existing_project_check(self):
        project, package = self.fixture()
        destination = project / ".codex/game-studios/scripts/godot-parse-check.gd"
        destination.parent.mkdir(parents=True)
        destination.write_bytes(b"Project-owned parse check")
        with redirect_stdout(io.StringIO()):
            setup_project.setup(project, package, apply=True, component="godot-parse-check")
        self.assertEqual(b"Project-owned parse check", destination.read_bytes())

    def test_studio_tests_component_is_project_local_and_preserves_catalog(self):
        project, package = self.fixture()
        destination = project / ".codex/game-studios/studio-tests/catalog.yaml"
        source = package / ".codex/game-studios/studio-tests/catalog.yaml"
        output = io.StringIO()
        with redirect_stdout(output):
            setup_project.setup(project, package, apply=False, component="studio-tests")
        self.assertIn("Add: .codex/game-studios/studio-tests/catalog.yaml", output.getvalue())
        self.assertFalse(destination.exists())

        with redirect_stdout(io.StringIO()):
            setup_project.setup(project, package, apply=True, component="studio-tests")
        self.assertEqual(source.read_bytes(), destination.read_bytes())
        destination.write_text("project catalog\n", encoding="utf-8")
        with redirect_stdout(io.StringIO()):
            setup_project.setup(project, package, apply=True, component="studio-tests")
        self.assertEqual("project catalog\n", destination.read_text(encoding="utf-8"))

    def test_setup_does_not_write_through_a_project_directory_link(self):
        project, package = self.fixture()
        external = self.make_directory()
        try:
            (project / "design").symlink_to(external, target_is_directory=True)
        except OSError as error:
            self.skipTest(f"Directory symlinks are unavailable: {error}")
        with self.assertRaisesRegex(ValueError, "through a link"):
            self.run_setup(project, package)
        self.assertEqual([], list(external.iterdir()))
