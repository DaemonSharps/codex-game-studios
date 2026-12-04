from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[2]
NEXT_STEP = ROOT / "skills/next-step/SKILL.md"
HELP_ALIAS = ROOT / "skills/help"


class NextStepRoutingContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.skill = NEXT_STEP.read_text(encoding="utf-8")

    def test_workflow_selects_route_before_phase_catalog(self):
        route = self.skill.index("## Select the Route")
        catalog = self.skill.index("## Step 1: Read the Catalog")
        self.assertLess(route, catalog)
        routing_instructions = " ".join(self.skill[route:catalog].split())
        self.assertIn("At `minimal`, skip Steps 1 and 2", routing_instructions)
        self.assertIn("do not read the phase", routing_instructions)
        self.assertIn("At `standard` or", routing_instructions)

    def test_studio_route_still_uses_phase_catalog_and_artifact_results(self):
        routing = self.skill[self.skill.index("## Select the Route"):self.skill.index("## Step 1: Read the Catalog")]
        self.assertIn("At `standard` or", routing)
        self.assertIn("authoritative list of all", self.skill)
        self.assertIn("artifact-check.sh --phase [current-phase]", self.skill)
        self.assertIn("artifact-check.sh --path minimal", self.skill)

    def test_installed_skill_inventory_runs_only_when_requested(self):
        inventory = self.skill[self.skill.index("## Additional Skills (only on request)"):self.skill.index("## Step 2: Determine the Current Stage")]
        self.assertIn("explicitly asks", inventory)
        self.assertIn("Do not enumerate skill", inventory)
        self.assertNotIn("## Step 1b:", self.skill)

    def test_duplicate_help_entry_point_is_removed(self):
        self.assertFalse(HELP_ALIAS.exists())

    def test_unset_stage_routes_empty_and_substantive_projects_differently(self):
        routing = self.skill[self.skill.index("## Stage-Unset Entry Route"):self.skill.index("## Step 3: Read Session Context")]
        self.assertIn("stage is unset", routing)
        self.assertIn("meaningful content", routing)
        self.assertIn("$audit-existing-game", routing)
        self.assertIn("$prototype", routing)
        self.assertIn("empty", routing)
        self.assertIn("zero-byte", routing)

    def test_explicit_concept_remains_authoritative_when_artifacts_disagree(self):
        routing = self.skill[self.skill.index("## Stage-Unset Entry Route"):self.skill.index("## Step 3: Read Session Context")]
        self.assertIn("explicitly `Concept`", routing)
        self.assertIn("disagreement", routing)
        self.assertIn("do not send the user", routing)

    def test_route_never_reads_legacy_stage_file(self):
        self.assertNotIn("production/stage.txt", self.skill)

    def test_skill_test_scenarios_cover_the_four_approved_routes(self):
        contract = (ROOT / "resources/studio/studio-tests/skills/utility/next-step.md").read_text(encoding="utf-8")
        for scenario in ("Empty project, stage unset", "Existing game with code", "Existing game with documents only", "Explicit `project.stage: Concept`"):
            self.assertIn(scenario, contract)


class EntrySkillStageRoutingContractTests(unittest.TestCase):
    def test_start_keeps_existing_work_route_without_setting_stage_from_inference(self):
        text = (ROOT / "skills/start/SKILL.md").read_text(encoding="utf-8")
        self.assertNotIn("production/stage.txt", text)
        self.assertIn("project.stage", text)
        self.assertIn("$assess-project-stage", text)
        self.assertIn("Keep an unset stage unset", text)
        self.assertIn("zero-byte or whitespace-only installer files", text)

    def test_assessment_keeps_inferred_stage_distinct_from_configured_stage(self):
        text = (ROOT / "skills/assess-project-stage/SKILL.md").read_text(encoding="utf-8")
        self.assertNotIn("production/stage.txt", text)
        self.assertIn("artifact heuristics", text)
        self.assertIn("never writes an inferred stage", text)


class AuditExistingGameStageContractTests(unittest.TestCase):
    def test_detection_uses_only_project_yaml_and_keeps_fresh_projects_out_of_audit(self):
        text = (ROOT / "skills/audit-existing-game/references/1-detect.md").read_text(encoding="utf-8")
        self.assertNotIn("production/stage.txt", text)
        self.assertIn("Fresh", text)


if __name__ == "__main__":
    unittest.main()
