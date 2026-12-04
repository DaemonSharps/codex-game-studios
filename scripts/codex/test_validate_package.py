import tempfile
import unittest
from pathlib import Path
import struct
from unittest.mock import patch

from scripts.codex import validate_package


def tiny_png(width=48, height=48):
    return b"\x89PNG\r\n\x1a\n" + struct.pack(">I", 13) + b"IHDR" + struct.pack(">II", width, height) + b"\x08\x06\x00\x00\x00"


class ValidatePackageTests(unittest.TestCase):
    def test_accepts_the_approved_plugin_listing(self):
        plugin = {
            "name": "codex-game-studios",
            "author": {"name": "DaemonSharps"},
            "interface": {
                "displayName": "Codex Game Studios",
                "shortDescription": "Build and playtest games",
                "longDescription": "A guided local game development workflow.",
                "developerName": "DaemonSharps",
                "category": "Developer Tools",
                "capabilities": [
                    "Prototype browser games", "Plan game systems", "Implement game features",
                    "Review code and test evidence", "Prepare game releases",
                ],
                "websiteURL": "https://github.com/DaemonSharps/codex-game-studios",
                "supportURL": "https://github.com/DaemonSharps/codex-game-studios/issues",
                "defaultPrompt": [
                    "Help me turn my game idea into a playable browser prototype.",
                    "I want to start making a game. Help me choose an engine and set up the project.",
                    "Review this game project and suggest the next step.",
                ],
                "brandColor": "#030F38",
                "brandColorDark": "#57F9E5",
                "composerIcon": "./assets/icon.png",
                "logo": "./assets/icon.png",
            },
        }
        marketplace = {"plugins": [{"name": "codex-game-studios", "category": "Developer Tools"}]}
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "assets").mkdir()
            (root / "assets/icon.png").write_bytes(tiny_png())
            validate_package.validate_listing(plugin, marketplace, root)
            import copy
            for field, value in (("capabilities", []), ("capabilities", ["Unapproved capability"]),
                                 ("capabilities", ["x" * 121]), ("defaultPrompt", ["Unapproved prompt"]),
                                 ("defaultPrompt", ["x" * 129])):
                with self.subTest(field=field, value=value):
                    candidate = copy.deepcopy(plugin)
                    candidate["interface"][field] = value
                    with self.assertRaisesRegex(ValueError, field):
                        validate_package.validate_listing(candidate, marketplace, root)

    def test_rejects_invalid_listing_values_and_missing_icons(self):
        plugin = {
            "name": "codex-game-studios",
            "author": {"name": "DaemonSharps"},
            "interface": {
                "displayName": "Codex Game Studios",
                "shortDescription": "Build and playtest games",
                "longDescription": "Description",
                "developerName": "DaemonSharps",
                "category": "Developer Tools",
                "capabilities": [
                    "Prototype browser games", "Plan game systems", "Implement game features",
                    "Review code and test evidence", "Prepare game releases",
                ],
                "websiteURL": "https://github.com/DaemonSharps/codex-game-studios",
                "supportURL": "https://github.com/DaemonSharps/codex-game-studios/issues",
                "defaultPrompt": [
                    "Help me turn my game idea into a playable browser prototype.",
                    "I want to start making a game. Help me choose an engine and set up the project.",
                    "Review this game project and suggest the next step.",
                ],
                "brandColor": "#030F38",
                "brandColorDark": "#57F9E5",
                "composerIcon": "./assets/icon.png",
                "logo": "./assets/icon.png",
            },
        }
        marketplace = {"plugins": [{"name": "codex-game-studios", "category": "Developer Tools"}]}
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "assets").mkdir()
            (root / "assets/icon.png").write_bytes(tiny_png())
            invalid_values = [
                ("interface.category", lambda p: p["interface"].update(category="Development")),
                ("shortDescription", lambda p: p["interface"].update(shortDescription="x" * 31)),
                ("defaultPrompt", lambda p: p["interface"].update(defaultPrompt=["x" * 129])),
                ("contrast", lambda p: p["interface"].update(brandColor="#FFFFFF")),
                ("https", lambda p: p["interface"].update(websiteURL="http://example.com")),
                ("author.name", lambda p: p.pop("author")),
            ]
            for expected, mutate in invalid_values:
                with self.subTest(expected=expected):
                    import copy
                    candidate = copy.deepcopy(plugin)
                    mutate(candidate)
                    with self.assertRaisesRegex(ValueError, expected):
                        validate_package.validate_listing(candidate, marketplace, root)
            (root / "assets/icon.png").unlink()
            with self.assertRaisesRegex(ValueError, "icon"):
                validate_package.validate_listing(plugin, marketplace, root)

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
