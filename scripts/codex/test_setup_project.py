from contextlib import redirect_stdout
import io
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import setup_project
from setup_project import File, STATE, setup


class ProjectSetupTests(unittest.TestCase):
    def make_project(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        return Path(directory.name).resolve()

    def run_setup(self, root, files, apply=True, **options):
        with redirect_stdout(io.StringIO()):
            return setup(root, files, apply=apply, **options)

    def test_preview_does_not_write(self):
        root = self.make_project()
        files = [File(".codex/agents/qa.toml", b"name = 'qa'\n", managed=True)]
        self.assertEqual(0, self.run_setup(root, files, apply=False))
        self.assertEqual([], list(root.iterdir()))

    def test_upgrade_keeps_project_config_and_ignores_checkout_line_endings(self):
        root = self.make_project()
        role = ".codex/agents/qa.toml"
        initial = [File(role, b"old role\n", True), File("project.yaml", b"default config\n", False)]
        self.assertEqual(0, self.run_setup(root, initial))
        (root / role).write_bytes(b"old role\r\n")
        (root / "project.yaml").write_bytes(b"custom config\n")
        updated = [File(role, b"new role\n", True), File("project.yaml", b"new default\n", False)]
        self.assertEqual(0, self.run_setup(root, updated))
        self.assertEqual(b"new role\n", (root / role).read_bytes())
        self.assertEqual(b"custom config\n", (root / "project.yaml").read_bytes())

    def test_package_excludes_shared_resources_and_private_files(self):
        package = self.make_project()
        private = {
            ".agents/skills/play/SKILL.md",
            ".codex/game-studios/agent-memory/private.md",
            ".codex/game-studios/docs/config-resolution.md",
            ".codex/game-studios/engines/engines.tsv",
            ".codex/game-studios/scripts/session-state.sh",
            ".codex/game-studios/studio-tests/templates/skill-test-spec.md",
            ".codex/agents/qa.toml",
            ".codex/agents/work-notes.txt",
            "resources/engine-reference/web/VERSION.md",
            "docs/engine-reference/web/VERSION.md",
        }
        published = {
            "LICENSE",
            *setup_project.PROJECT_FILES,
        }
        for relative in private | published | set(setup_project.SEED_FILES) | setup_project.OPTIONAL_HOOKS:
            path = package / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b"fixture")
        basic = {file.relative for file in setup_project.package_files(package, False)}
        hooks = {file.relative for file in setup_project.package_files(package, True)}
        self.assertTrue(basic.isdisjoint(private | setup_project.OPTIONAL_HOOKS))
        self.assertTrue(published - {"LICENSE"} <= basic)
        self.assertEqual(setup_project.OPTIONAL_HOOKS, hooks - basic)

    def test_upgrade_removes_only_unchanged_shared_copies(self):
        project = self.make_project()
        package = self.make_project()
        obsolete = ".codex/game-studios/docs/workflow.md"
        changed = ".codex/game-studios/docs/rules.md"
        replaced = ".codex/game-studios/docs/templates.md"
        unmanaged = ".codex/game-studios/docs/local-notes.md"
        retained = "scripts/codex/studio.py"
        for path in (obsolete, changed, replaced, unmanaged):
            source = package / path
            source.parent.mkdir(parents=True, exist_ok=True)
            source.write_bytes(b"new packaged content")
        previous = [
            File(path, b"old packaged content", True) for path in (obsolete, changed, replaced, retained)
        ]
        files = [File(retained, b"new launcher", True)]
        self.assertEqual(0, self.run_setup(project, previous, package=package))
        (project / changed).write_bytes(b"local edit")
        (project / replaced).unlink()
        (project / replaced).mkdir()
        (project / unmanaged).write_bytes(b"old packaged content")
        manifest = (project / STATE).read_bytes()

        self.assertEqual(0, self.run_setup(project, files, apply=False, package=package))
        self.assertEqual(b"old packaged content", (project / obsolete).read_bytes())
        self.assertEqual(manifest, (project / STATE).read_bytes())
        (project / retained).write_bytes(b"launcher conflict")
        self.assertEqual(1, self.run_setup(project, files, package=package))
        self.assertTrue((project / obsolete).is_file())
        self.assertEqual(manifest, (project / STATE).read_bytes())
        (project / retained).write_bytes(b"old packaged content")

        self.assertEqual(0, self.run_setup(project, files, package=package))
        self.assertFalse((project / obsolete).exists())
        self.assertEqual(b"local edit", (project / changed).read_bytes())
        self.assertTrue((project / replaced).is_dir())
        self.assertEqual(b"old packaged content", (project / unmanaged).read_bytes())
        self.assertEqual(b"new launcher", (project / retained).read_bytes())
        self.assertEqual({retained}, set(setup_project.read_state(project)))
        stamp = (project / STATE).stat().st_mtime_ns
        self.assertEqual(0, self.run_setup(project, files, package=package))
        self.assertEqual(stamp, (project / STATE).stat().st_mtime_ns)

    def cached_roles(self, profile, version):
        package = profile / setup_project.PLUGIN_CACHE / version
        role = package / setup_project.ROLES / "qa.toml"
        role.parent.mkdir(parents=True)
        role.write_text('name = "qa"\ndescription = "Studio QA"\n', encoding="utf-8")
        manifest = package / ".codex-plugin/plugin.json"
        manifest.parent.mkdir()
        manifest.write_text(f'{{"version": "{version}"}}', encoding="utf-8")
        return package

    def test_setup_registers_global_role_link_and_removes_legacy_copy(self):
        profile = self.make_project()
        config = profile / "config.toml"
        config.write_bytes(b"# user config\n[agents]\nmax_threads = 8\n")
        package = self.cached_roles(profile, "0.2.1")
        project = self.make_project()
        role = ".codex/agents/qa.toml"
        legacy = File(role, b"name = 'qa'\n", True)
        self.assertEqual(0, self.run_setup(project, [legacy], package=package))
        registration = setup_project.profile_roles(profile, package)
        options = {"package": package, "roles": registration}

        self.assertEqual(0, self.run_setup(project, [], apply=False, **options))
        self.assertFalse(registration.link.parent.exists())
        self.assertTrue((project / role).exists())
        self.assertEqual(0, self.run_setup(project, [], **options))
        self.assertEqual(registration.target, registration.link.resolve())
        self.assertTrue((registration.link / "qa.toml").samefile(package / role))
        self.assertFalse((project / ".codex/agents").exists())
        self.assertEqual(b"# user config\n[agents]\nmax_threads = 8\n", config.read_bytes())

        second_game = self.make_project()
        options["roles"] = setup_project.profile_roles(profile, package)
        stamp = registration.link.lstat().st_mtime_ns
        self.assertEqual(0, self.run_setup(second_game, [], **options))
        self.assertEqual(stamp, registration.link.lstat().st_mtime_ns)
        self.assertEqual([], list(second_game.iterdir()))

    def test_profile_link_refreshes_after_old_cache_is_removed(self):
        profile = self.make_project()
        old_package = self.cached_roles(profile, "0.2.1")
        old = setup_project.profile_roles(profile, old_package)
        setup_project.register_profile_roles(old)
        old.target.rename(old.target.with_name("previous"))
        new_package = self.cached_roles(profile, "0.2.2")
        refreshed = setup_project.profile_roles(profile, new_package)
        self.assertEqual(old.target, refreshed.previous)
        setup_project.register_profile_roles(refreshed)
        self.assertEqual(refreshed.target, refreshed.link.resolve())

    def test_profile_role_collision_by_name_leaves_personal_files_intact(self):
        profile = self.make_project()
        package = self.cached_roles(profile, "0.2.1")
        personal = profile / "agents/personal/unrelated-filename.toml"
        personal.parent.mkdir(parents=True)
        content = b'name = "qa"\ndescription = "Personal QA"\n'
        personal.write_bytes(content)
        with self.assertRaisesRegex(ValueError, "same names: qa"):
            setup_project.profile_roles(profile, package)
        self.assertEqual(content, personal.read_bytes())
        self.assertFalse((profile / "agents" / setup_project.PLUGIN).exists())
        personal.rename(profile / "personal.toml")
        (profile / "config.toml").write_text(
            '[agents.personal-alias]\nconfig_file = "personal.toml"\n', encoding="utf-8",
        )
        with self.assertRaisesRegex(ValueError, "same names: qa"):
            setup_project.profile_roles(profile, package)

    def test_launcher_reads_shared_resources_from_the_codex_profile(self):
        project = self.make_project()
        profile = self.make_project() / "codex profile"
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

    def test_setup_leaves_unlisted_project_paths_in_place(self):
        root = self.make_project()
        page = "docs/engine-reference/web/phaser.md"
        content = b"existing game notes"
        original_package = [File(page, content, True)]
        self.assertEqual(0, self.run_setup(root, original_package))
        empty = root / "studio-tests/empty"
        empty.mkdir(parents=True)
        files = [File(".codex/agents/qa.toml", b"name = 'qa'\n", True)]

        self.assertEqual(0, self.run_setup(root, files, apply=False))
        self.assertEqual(0, self.run_setup(root, files))
        self.assertEqual(0, self.run_setup(root, files))
        self.assertEqual(content, (root / page).read_bytes())
        self.assertTrue(empty.is_dir())
        self.assertFalse((root / ".game-studios").exists())

    def test_existing_project_instructions_remain_project_owned(self):
        root = self.make_project()
        (root / "AGENTS.md").write_text("Project rules")
        self.run_setup(root, [File("AGENTS.md", b"Studio rules", False)])
        self.assertEqual("Project rules", (root / "AGENTS.md").read_text())
        self.assertNotIn("AGENTS.md", setup_project.read_state(root))

    def test_symlink_to_other_directory_is_never_followed(self):
        root = self.make_project()
        unrelated = root / "game"
        unrelated.mkdir()
        try:
            (root / "runtime").symlink_to(unrelated, target_is_directory=True)
        except OSError as error:
            self.skipTest(f"Directory symlinks are unavailable: {error}")
        with self.assertRaisesRegex(ValueError, "link"):
            self.run_setup(root, [File("runtime/file.md", b"sample", True)])
        self.assertEqual([], list(unrelated.iterdir()))

    def test_conflict_prevents_any_writes(self):
        root = self.make_project()
        (root / "helper.py").write_bytes(b"user file\n")
        files = [File("new.md", b"new\n", True), File("helper.py", b"shipped helper\n", True)]
        self.assertEqual(1, self.run_setup(root, files))
        self.assertFalse((root / "new.md").exists())
        self.assertFalse((root / STATE).exists())
        self.assertEqual(b"user file\n", (root / "helper.py").read_bytes())

    def test_retry_recognizes_files_written_before_an_interruption(self):
        root = self.make_project()
        files = [File("a.md", b"a\n", True), File("b.md", b"b\n", True)]
        replace = setup_project.replace_file

        def fail_on_second_file(path, content):
            if path == root / "b.md":
                raise OSError("simulated interruption")
            replace(path, content)

        with patch("setup_project.replace_file", side_effect=fail_on_second_file):
            with self.assertRaises(OSError):
                self.run_setup(root, files)
        self.assertEqual(0, self.run_setup(root, files))
        self.assertEqual(0, self.run_setup(root, [File("a.md", b"updated\n", True)]))
        self.assertEqual(b"updated\n", (root / "a.md").read_bytes())
