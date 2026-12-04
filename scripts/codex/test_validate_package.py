import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.codex import validate_package


class ValidatePackageTests(unittest.TestCase):
    def test_rejects_legacy_dot_agents_skills_directory(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / ".agents/skills").mkdir(parents=True)
            with self.assertRaisesRegex(ValueError, r"\.agents/skills"):
                validate_package.validate_skill_locations(root)

    def test_rejects_unsupported_nested_policy_field(self):
        with tempfile.TemporaryDirectory() as temporary:
            metadata = Path(temporary) / "openai.yaml"
            metadata.write_text(
                "interface:\n  display_name: Demo\n  short_description: Demo skill\n"
                "policy:\n  allow_implicit_invocation: false\n  legacy_role: true\n",
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "policy must contain only"):
                validate_package.validate_skill_metadata(metadata)

    def test_rejects_broken_local_skill_link(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            skill = root / "skills/demo"
            skill.mkdir(parents=True)
            document = skill / "SKILL.md"
            document.write_text(
                "---\nname: demo\ndescription: Demo\n---\n[missing](./missing.md)\n",
                encoding="utf-8",
            )
            with patch.object(validate_package, "ROOT", root):
                with self.assertRaisesRegex(ValueError, "Broken local skill link"):
                    validate_package.validate_skill_links(document)


if __name__ == "__main__":
    unittest.main()
