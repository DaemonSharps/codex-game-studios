from contextlib import redirect_stdout
import errno
import io
import json
from pathlib import Path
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

    def run_setup(self, root, files, apply=True):
        with redirect_stdout(io.StringIO()):
            return setup(root, files, apply=apply)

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

    def test_package_excludes_plugin_skills_and_private_runtime_files(self):
        package = self.make_project()
        for directory in setup_project.MANAGED_DIRECTORIES:
            (package / directory).mkdir(parents=True)
        private = {
            ".agents/skills/play/SKILL.md",
            ".codex/game-studios/agent-memory/private.md",
            ".codex/agents/work-notes.txt",
            "resources/engine-reference/web/VERSION.md",
            "docs/engine-reference/web/VERSION.md",
        }
        published = {
            "LICENSE", "scripts/codex/studio.py", "docs/COLLABORATIVE-DESIGN-PRINCIPLE.md",
            ".codex/agents/qa.toml", ".codex/game-studios/docs/config-resolution.md",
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

    def reference_fixture(self, root):
        marker = json.loads(Path(setup_project.__file__).with_name("v0.2-engine-reference.json").read_text())["runtime_marker"]
        relative = "docs/engine-reference/web/phaser.md"
        source = root / relative
        source.parent.mkdir(parents=True)
        source.write_bytes(b"edited game page\r\n")
        default = setup_project.digest(b"stock")
        lookup = patch("setup_project.read_v01_index", return_value={"defaults": {relative: default}})
        lookup.start()
        self.addCleanup(lookup.stop)
        state = {path: [checksum] for path, checksum in marker.items()}
        state[relative] = [default]
        setup_project.save_state(root, state)
        return source, root / ".game-studios/engine-reference/web/phaser.md"

    def test_reference_preview_conflicts_and_retry_after_copy(self):
        root = self.make_project()
        source, destination = self.reference_fixture(root)
        unknown = source.parent / "notes.md"
        unknown.write_text("our notes")
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            self.assertEqual(0, setup(root, [], apply=False))
        self.assertIn("Move project reference:", stdout.getvalue())
        self.assertIn("notes.md", stdout.getvalue())
        self.assertFalse(destination.exists())
        destination.parent.mkdir(parents=True)
        destination.write_bytes(b"different override")
        self.assertEqual(1, self.run_setup(root, [File("new.md", b"new", True)]))
        self.assertFalse((root / "new.md").exists())
        self.assertEqual(b"different override", destination.read_bytes())
        destination.unlink()

        original_unlink = Path.unlink
        def interrupt(path, *args, **kwargs):
            if path == source:
                raise OSError("interrupted after publishing the override")
            original_unlink(path, *args, **kwargs)
        with patch.object(Path, "unlink", interrupt), self.assertRaises(OSError):
            self.run_setup(root, [])
        self.assertEqual(source.read_bytes(), destination.read_bytes())
        self.assertEqual(0, self.run_setup(root, []))
        self.assertFalse(source.exists())
        self.assertEqual(b"edited game page\r\n", destination.read_bytes())
        self.assertEqual("our notes", unknown.read_text())
        self.assertNotIn(".game-studios/engine-reference/web/phaser.md", setup_project.read_state(root))

    def test_known_untracked_custom_page_is_left_in_previous_native_install(self):
        root = self.make_project()
        source, destination = self.reference_fixture(root)
        state = setup_project.read_state(root)
        del state[source.relative_to(root).as_posix()]
        setup_project.save_state(root, state)
        self.assertEqual(0, self.run_setup(root, []))
        self.assertEqual(b"edited game page\r\n", source.read_bytes())
        self.assertFalse(destination.exists())
        source.write_bytes(b"stock")
        self.assertEqual(0, self.run_setup(root, []))
        self.assertFalse(source.exists())

    def test_new_install_keeps_a_game_owned_reference_on_repeated_setup(self):
        root = self.make_project()
        relative = "docs/engine-reference/web/phaser.md"
        source = root / relative
        source.parent.mkdir(parents=True)
        source.write_bytes(b"stock")
        published = {relative: setup_project.digest(b"stock")}
        marker = json.loads(Path(setup_project.__file__).with_name("v0.2-engine-reference.json").read_text())["runtime_marker"]
        files = []
        for path, previous in marker.items():
            current = (setup_project.PACKAGE / path).read_bytes()
            self.assertNotEqual(previous, setup_project.digest(current))
            files.append(File(path, current, True))
        with patch("setup_project.read_v01_index", return_value={"defaults": published}):
            self.assertEqual(0, self.run_setup(root, files))
            self.assertEqual(0, self.run_setup(root, files))
        self.assertEqual(b"stock", source.read_bytes())

    def test_reference_move_rejects_symlink_and_supports_media_without_links(self):
        root = self.make_project()
        source, destination = self.reference_fixture(root)
        outside = self.make_project()
        try:
            (root / ".game-studios").symlink_to(outside, target_is_directory=True)
        except OSError:
            self.skipTest("directory symlinks are unavailable")
        with self.assertRaisesRegex(ValueError, "link"):
            self.run_setup(root, [])
        self.assertTrue(source.is_file())
        self.assertEqual([], list(outside.iterdir()))
        (root / ".game-studios").unlink()
        with patch("setup_project.os.link", side_effect=OSError(errno.EOPNOTSUPP, "no hard links")):
            self.assertEqual(0, self.run_setup(root, []))
        self.assertEqual(b"edited game page\r\n", destination.read_bytes())
        self.assertFalse(source.exists())

    def test_existing_project_instructions_remain_project_owned(self):
        root = self.make_project()
        (root / "AGENTS.md").write_text("Project rules")
        self.run_setup(root, [File("AGENTS.md", b"Studio rules", False)])
        self.assertEqual("Project rules", (root / "AGENTS.md").read_text())
        self.assertNotIn("AGENTS.md", setup_project.read_state(root))

    def test_v01_migration_removes_only_verified_files_and_can_resume(self):
        root = self.make_project()
        old = root / ".previous"
        old.mkdir()
        unchanged = old / "original.md"
        unchanged.write_bytes(b"shipped content")
        custom = old / "edited.md"
        custom.write_bytes(b"edited")
        local = old / "local.md"
        local.write_bytes(b"private")
        old_guide = root / "OLD.md"
        old_guide.write_bytes(b"modified instructions")
        (root / "AGENTS.md").write_bytes(b"project instructions")
        index = {
            "runtime_marker": setup_project.digest(b"old config docs"),
            "test_instructions": setup_project.digest(b"old test instructions"),
            "instructions": {".": setup_project.digest(b"default instructions")},
            "preferences": setup_project.digest(b"default prefs"),
            "defaults": {},
        }
        original = {
            ".previous/docs/config-resolution.md": [index["runtime_marker"]],
            "studio-tests/OLD.md": [index["test_instructions"]],
            ".previous/original.md": [setup_project.digest(unchanged.read_bytes())],
            ".previous/edited.md": [setup_project.digest(b"original")],
        }
        index["managed_signatures"] = [
            setup_project.release_signature(path, hashes[0]) for path, hashes in original.items()
        ]
        load_index = patch("setup_project.read_v01_index", return_value=index)
        load_index.start()
        self.addCleanup(load_index.stop)
        # Even a hand-edited installation manifest cannot enroll a local file
        # for removal if that path and digest were never in the release.
        original[".previous/local.md"] = [setup_project.digest(local.read_bytes())]
        setup_project.save_state(root, original)

        files = [File("AGENTS.md", b"studio rules", False), File(".codex/agents/qa.toml", b"role", True)]
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            self.assertEqual(0, setup(root, files, apply=False))
        self.assertTrue(unchanged.exists())
        self.assertIn("Remove: .previous/original.md", stdout.getvalue())
        for relative in (".previous/edited.md", ".previous/local.md", "OLD.md"):
            self.assertIn(relative, stdout.getvalue())

        save = setup_project.save_state

        def fail_final_state(project, state):
            if ".previous/original.md" not in state:
                raise OSError("interrupted after removals")
            save(project, state)

        with patch("setup_project.save_state", side_effect=fail_final_state):
            with self.assertRaises(OSError):
                self.run_setup(root, files)
        self.assertFalse(unchanged.exists())
        self.assertEqual(0, self.run_setup(root, files))
        self.assertEqual(b"edited", custom.read_bytes())
        self.assertEqual(b"private", local.read_bytes())
        self.assertEqual(b"modified instructions", old_guide.read_bytes())
        self.assertEqual(b"project instructions", (root / "AGENTS.md").read_bytes())
        self.assertEqual({".codex/agents/qa.toml", ".previous/local.md"}, set(setup_project.read_state(root)))

    def test_relocated_release_marker_does_not_authorize_another_directory(self):
        root = self.make_project()
        unrelated = root / ".private"
        unrelated.mkdir()
        target = unrelated / "local.md"
        target.write_bytes(b"private")
        setup_project.save_state(root, {
            ".private/docs/config-resolution.md": [setup_project.read_v01_index()["runtime_marker"]],
            ".private/local.md": [setup_project.digest(target.read_bytes())],
        })
        self.assertEqual(0, self.run_setup(root, []))
        self.assertEqual(b"private", target.read_bytes())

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
