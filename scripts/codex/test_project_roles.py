from pathlib import Path
import os
import subprocess
import sys
import tempfile
import unittest

import project_roles


class ProjectRoleInstallTests(unittest.TestCase):
    def setUp(self):
        scratch = Path(__file__).resolve().parents[2] / ".scratch" / "project-role-tests"
        scratch.mkdir(parents=True, exist_ok=True)
        temporary = tempfile.TemporaryDirectory(dir=scratch)
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.plugin = self.root / "plugin with spaces"
        self.game = self.root / "game with spaces"
        self.other_game = self.root / "other game"
        self.role_source = self.plugin / ".codex/agents"
        self.role_source.mkdir(parents=True)
        self.game.mkdir()
        self.other_game.mkdir()
        self.write_role("qa-tester")
        self.write_role("game-designer")

    def write_role(self, name, *, instructions=None):
        content = instructions or f'Write instructions for {name}.'
        role = self.role_source / f"{name}.toml"
        role.write_text(
            f'name = "{name}"\n'
            f'description = "Instructions for {name}."\n'
            f'developer_instructions = "{content}"\n',
            encoding="utf-8",
        )
        return role

    def test_lists_role_definitions_from_the_package(self):
        self.assertEqual(
            ["game-designer", "qa-tester"],
            project_roles.available_role_names(self.plugin),
        )

    def test_preview_lists_selected_roles_without_writing_to_either_game(self):
        plan = project_roles.install_project_roles(
            self.plugin,
            self.game,
            ["qa-tester"],
        )

        self.assertEqual(["qa-tester"], [entry.name for entry in plan])
        self.assertEqual(["create"], [entry.action for entry in plan])
        self.assertFalse((self.game / ".codex").exists())
        self.assertFalse((self.other_game / ".codex").exists())

    def test_apply_installs_only_selected_role_into_selected_game(self):
        plan = project_roles.install_project_roles(
            self.plugin,
            self.game,
            ["qa-tester"],
            apply=True,
        )

        installed = self.game / ".codex/agents/qa-tester.toml"
        self.assertTrue(installed.is_file())
        self.assertEqual("created", plan[0].action)
        self.assertEqual((self.role_source / "qa-tester.toml").read_bytes(), installed.read_bytes())
        self.assertFalse((self.game / ".codex/agents/game-designer.toml").exists())
        self.assertFalse((self.other_game / ".codex").exists())

    def test_repeated_apply_keeps_identical_project_role(self):
        project_roles.install_project_roles(self.plugin, self.game, ["qa-tester"], apply=True)
        installed = self.game / ".codex/agents/qa-tester.toml"
        before = installed.read_bytes()

        result = project_roles.install_project_roles(self.plugin, self.game, ["qa-tester"], apply=True)

        self.assertEqual("kept", result[0].action)
        self.assertEqual(before, installed.read_bytes())

    def test_preview_reports_role_conflict_and_apply_preserves_user_file(self):
        existing = self.game / ".codex/agents/qa-tester.toml"
        existing.parent.mkdir(parents=True)
        existing.write_text('name = "qa-tester"\ndescription = "Project role"\n', encoding="utf-8")

        preview = project_roles.install_project_roles(self.plugin, self.game, ["qa-tester"])

        self.assertEqual("conflict", preview[0].action)
        with self.assertRaisesRegex(ValueError, "qa-tester"):
            project_roles.install_project_roles(self.plugin, self.game, ["qa-tester"], apply=True)
        self.assertEqual('name = "qa-tester"\ndescription = "Project role"\n', existing.read_text(encoding="utf-8"))

    def test_invalid_selection_fails_before_creating_project_configuration(self):
        with self.assertRaisesRegex(ValueError, "Unknown packaged Studio role"):
            project_roles.install_project_roles(self.plugin, self.game, ["missing-role"], apply=True)
        self.assertFalse((self.game / ".codex").exists())

    def test_cli_previews_and_applies_project_role_files(self):
        script = Path(project_roles.__file__).resolve()
        environment = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
        command = [
            sys.executable,
            "-B",
            str(script),
            "install",
            "--plugin-root",
            str(self.plugin),
            "--project",
            str(self.game),
            "--roles",
            "qa-tester",
        ]

        preview = subprocess.run(command, env=environment, capture_output=True, text=True, check=True)
        self.assertIn("Preview complete", preview.stdout)
        self.assertFalse((self.game / ".codex").exists())

        applied = subprocess.run(command + ["--apply"], env=environment, capture_output=True, text=True, check=True)
        self.assertIn("Created project role: qa-tester", applied.stdout)
        self.assertTrue((self.game / ".codex/agents/qa-tester.toml").is_file())

    def test_role_inspection_distinguishes_project_and_legacy_profile_definitions(self):
        profile = self.root / "profile"
        legacy = profile / "agents/codex-game-studios/qa-tester.toml"
        legacy.parent.mkdir(parents=True)
        legacy.write_text("# old profile definition\n", encoding="utf-8")
        project_roles.install_project_roles(self.plugin, self.game, ["qa-tester"], apply=True)
        project = self.game.resolve() / ".codex/agents/qa-tester.toml"

        result = subprocess.run(
            [sys.executable, "-B", str(project_roles.__file__), "inspect", "--project", str(self.game), "--roles", "qa-tester"],
            env={**os.environ, "CODEX_HOME": str(profile)}, capture_output=True, text=True, check=True,
        )

        self.assertIn(f"Project role qa-tester: {project}", result.stdout)
        self.assertIn(f"Legacy profile role qa-tester: {legacy.resolve()}", result.stdout)
        self.assertEqual("# old profile definition\n", legacy.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
