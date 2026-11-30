
import unittest

from example import check_scenario, local_relevance_adapter


class TestScenarioRubric(unittest.TestCase):
    def setUp(self):
        self.complete_scenario = {
            "asset": "Application server",
            "threat": "Attacker exploits an unpatched known vulnerability",
            "control": "Apply the security patch and verify the version",
            "residual_risk": "A new vulnerability may be discovered",
        }

    def test_complete_scenario_passes(self):
        result = check_scenario(
            self.complete_scenario, local_relevance_adapter
        )
        self.assertTrue(result["passed"])
        self.assertEqual(result["errors"], [])
        self.assertEqual(result["review_flags"], [])

    def test_missing_asset_fails(self):
        scenario = self.complete_scenario.copy()
        scenario["asset"] = ""

        result = check_scenario(scenario, local_relevance_adapter)

        self.assertFalse(result["passed"])
        self.assertIn("Missing or empty field: asset", result["errors"])

    def test_unrelated_control_is_flagged(self):
        scenario = self.complete_scenario.copy()
        scenario["control"] = "Provide annual employee phishing training"

        result = check_scenario(scenario, local_relevance_adapter)

        self.assertTrue(result["passed"])
        self.assertIn(
            "Control may not address the named threat.",
            result["review_flags"],
        )

    def test_missing_threat_fails(self):
        scenario = self.complete_scenario.copy()
        scenario["threat"] = " "

        result = check_scenario(scenario, local_relevance_adapter)

        self.assertFalse(result["passed"])

    def test_unknown_threat_requires_human_review(self):
        scenario = self.complete_scenario.copy()
        scenario["threat"] = "An unknown attack affects the server"

        result = check_scenario(scenario, local_relevance_adapter)

        self.assertTrue(result["passed"])
        self.assertTrue(result["review_flags"])

    def test_adapter_is_callable(self):
        self.assertTrue(callable(local_relevance_adapter))


if __name__ == "__main__":
    unittest.main()
