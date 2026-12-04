from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[2]
NEXT_STEP = ROOT / ".agents/skills/next-step/SKILL.md"
HELP_ALIAS = ROOT / ".agents/skills/help/SKILL.md"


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

    def test_legacy_help_name_still_forwards_to_next_step(self):
        alias = HELP_ALIAS.read_text(encoding="utf-8")
        self.assertIn("name: help", alias)
        self.assertIn("forwards to `$next-step`", alias)


if __name__ == "__main__":
    unittest.main()
