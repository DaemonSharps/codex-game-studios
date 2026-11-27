from contextlib import redirect_stdout
import io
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
