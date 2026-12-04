from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[2]
SKILLS = {
    "run-qa-cycle": ROOT / "skills/run-qa-cycle/SKILL.md",
    "release-checklist": ROOT / "skills/release-checklist/SKILL.md",
    "launch-checklist": ROOT / "skills/launch-checklist/SKILL.md",
    "release-game": ROOT / "skills/release-game/SKILL.md",
    "day-one-patch": ROOT / "skills/day-one-patch/SKILL.md",
}
CONTRACTS = {
    "run-qa-cycle": ROOT / "resources/studio/studio-tests/skills/team/run-qa-cycle.md",
    "release-game": ROOT / "resources/studio/studio-tests/skills/team/release-game.md",
    "release-checklist": ROOT / "resources/studio/studio-tests/skills/utility/release-checklist.md",
    "launch-checklist": ROOT / "resources/studio/studio-tests/skills/utility/launch-checklist.md",
    "day-one-patch": ROOT / "resources/studio/studio-tests/skills/utility/day-one-patch.md",
}

class QualityReleaseStageContractTests(unittest.TestCase):
    def test_quality_and_release_workflows_use_only_explicit_shared_stage(self):
        for name, path in {**SKILLS, **CONTRACTS}.items():
            with self.subTest(file=name):
                content = path.read_text(encoding="utf-8")
                self.assertNotIn("fallback `production/stage.txt`", content)
                self.assertRegex(content.lower(), r"unset|not set|stage is unset")
                self.assertRegex(content.lower(), r"invalid|unknown")
                self.assertRegex(content.lower(), r"ignored|ignore")
                self.assertIn("project.yaml", content)

    def test_stage_documents_use_project_yaml_as_the_only_configured_source(self):
        examples = {
            "config-resolution": ROOT / "resources/studio/docs/config-resolution.md",
            "adoption-plan": ROOT / "resources/studio/docs/templates/adoption-plan.md",
            "project-stage-report": ROOT / "resources/studio/docs/templates/project-stage-report.md",
            "gate-contract": ROOT / "resources/studio/studio-tests/skills/gate/check-stage-readiness.md",
        }
        for name, path in examples.items():
            with self.subTest(file=name):
                content = path.read_text(encoding="utf-8")
                self.assertNotIn("production/stage.txt", content)

    def test_quality_and_release_skills_do_not_require_legacy_file_detection(self):
        for name, path in SKILLS.items():
            with self.subTest(file=name):
                content = path.read_text(encoding="utf-8").lower()
                self.assertNotIn("if `production/stage.txt` exists", content)

    def test_stage_invalid_value_lists_all_seven_canonical_stages(self):
        expected = "(`Concept`, `Systems Design`, `Technical Setup`, `Pre-Production`, `Production`, `Polish`, `Release`)"
        for name in ("run-qa-cycle", "release-game", "day-one-patch"):
            with self.subTest(skill=name):
                content = SKILLS[name].read_text(encoding="utf-8")
                self.assertIn(expected, content)

    def test_release_and_day_one_patch_require_release_gate_evidence(self):
        release = SKILLS["release-game"].read_text(encoding="utf-8")
        patch = SKILLS["day-one-patch"].read_text(encoding="utf-8")
        for content in (release, patch):
            self.assertIn("check-stage-readiness release", content)
            self.assertIn("project.yaml", content)
            self.assertIn("NOT ASSESSED", content)
        self.assertIn("project.stage", release)
        self.assertIn("project.stage", patch)
        self.assertIn("stage-gate record", release)
        self.assertIn("gate record", patch.lower())
        self.assertIn("patch record", patch.lower())
