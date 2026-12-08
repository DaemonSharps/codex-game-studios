"""Behavioral and structural tests for the package validator."""

import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from scripts.codex import validate_package


class ValidatePackageTests(unittest.TestCase):
    def test_package_has_exactly_four_skills_and_four_engine_workflows(self):
        self.assertEqual(validate_package.validate_package(validate_package.ROOT), 4)

    def test_rejects_broken_local_skill_link(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            document = root / "skills/demo/SKILL.md"
            document.parent.mkdir(parents=True)
            document.write_text("[missing](./missing.md)\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Broken local skill link"):
                validate_package.validate_skill_links(document, root)

    def test_rejects_link_escaping_package(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            document = root / "skills/demo/SKILL.md"
            document.parent.mkdir(parents=True)
            document.write_text("[outside](../../../outside.md)\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Broken local skill link"):
                validate_package.validate_skill_links(document, root)

    def test_discovery_does_not_depend_on_deleted_yaml_helper(self):
        from scripts.codex import studio
        with patch.object(studio, "LAUNCHER_ROOT", Path("/package")):
            with patch.object(studio, "is_studio_package", return_value=True) as detect:
                selected = studio.select_package(None)
                self.assertEqual(selected, Path("/package"))
                detect.assert_called_once_with(Path("/package"))


if __name__ == "__main__":
    unittest.main()
