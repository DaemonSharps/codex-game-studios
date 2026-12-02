from pathlib import Path
import tempfile
import unittest

from engine_reference import REFERENCES, effective_pages


class EngineReferenceTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="studio game ")
        self.addCleanup(temporary.cleanup)
        self.game = Path(temporary.name).resolve()
        self.local = self.game / ".game-studios/engine-reference/godot"

    def test_reads_shared_pages_without_writing_to_game(self):
        self.assertEqual(effective_pages(self.game, "godot", "VERSION.md"), [REFERENCES / "godot/VERSION.md"])
        self.assertEqual(list(self.game.iterdir()), [])

    def test_overrides_are_per_file_and_may_add_a_page(self):
        self.local.mkdir(parents=True)
        for name in ("VERSION.md", "Project notes.md"):
            (self.local / name).write_text("Game-specific", encoding="utf-8")
        selected = effective_pages(self.game, "godot")
        self.assertIn(self.local / "VERSION.md", selected)
        self.assertIn(self.local / "Project notes.md", selected)
        self.assertIn(REFERENCES / "godot/modules/physics.md", selected)
        self.assertNotIn(REFERENCES / "godot/VERSION.md", selected)
        for name in ("VERSION.md", "Project notes.md", "modules/physics.md"):
            self.assertIn(effective_pages(self.game, "godot", name)[0], selected)

    def test_rejects_missing_and_out_of_scope_pages(self):
        for name in ("absent.md", "../unity/VERSION.md", "/VERSION.md", "C:\\other.md"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                effective_pages(self.game, "godot", name)
