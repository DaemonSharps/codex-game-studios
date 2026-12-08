"""Tests for active package discovery and safe resource lookup."""

import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from scripts.codex import studio


class StudioLauncherTests(unittest.TestCase):
    def make_package(self, root: Path):
        (root / ".codex-plugin").mkdir()
        (root / "scripts/codex").mkdir(parents=True)
        (root / ".codex-plugin/plugin.json").write_text(json.dumps({"name": studio.PLUGIN_NAME}), encoding="utf-8")
        (root / studio.LAUNCHER).write_text("# launcher", encoding="utf-8")

    def test_selects_package_without_yaml_helper_sentinel(self):
        with tempfile.TemporaryDirectory() as temporary:
            package = Path(temporary)
            self.make_package(package)
            self.assertFalse((package / "resources/studio/hooks/yaml-helper.sh").exists())
            with patch.object(studio, "LAUNCHER_ROOT", package):
                self.assertEqual(studio.select_package(None), package)

    def test_selects_explicit_installed_package(self):
        with tempfile.TemporaryDirectory() as temporary:
            package = Path(temporary)
            self.make_package(package)
            self.assertEqual(studio.select_package(package), package)

    def test_resource_lookup_rejects_parent_traversal(self):
        with tempfile.TemporaryDirectory() as temporary:
            runtime = Path(temporary)
            with self.assertRaisesRegex(RuntimeError, "relative"):
                studio.resource_path(runtime, Path("../outside"))

    def test_resource_lookup_requires_existing_path(self):
        with tempfile.TemporaryDirectory() as temporary:
            runtime = Path(temporary)
            with self.assertRaisesRegex(RuntimeError, "missing or outside"):
                studio.resource_path(runtime, Path("missing"))


if __name__ == "__main__":
    unittest.main()
