import unittest
from example import Scenario, build_default_scenarios, evaluate_scenario, run_rubric_check


class TestSecurityRubric(unittest.TestCase):
    def test_complete_scenario_passes(self):
        scn = Scenario(
            scenario_id="SCN-1-COMPLETE",
            asset="Customer login portal",
            threat="Credential stuffing",
            control="Enforce phishing-resistant MFA and per-IP rate limiting",
            residual_risk="Low residual risk for targeted low-volume credential reuse",
        )
        result = evaluate_scenario(scn)
        self.assertEqual(result["status"], "pass")
        self.assertEqual(result["missing_fields"], [])

    def test_missing_asset_fails(self):
        scn = Scenario(
            scenario_id="SCN-2-MISSING-ASSET",
            asset=None,
            threat="SQL injection",
            control="Use parameterized queries across all search endpoints",
            residual_risk="Medium risk until missing asset scope is clarified",
        )
        result = evaluate_scenario(scn)
        self.assertEqual(result["status"], "fail")
        self.assertIn("asset", result["missing_fields"])

    def test_unrelated_control_flagged_for_review(self):
        scn = Scenario(
            scenario_id="SCN-3-UNRELATED-CONTROL",
            asset="Analytics report bucket",
            threat="Unauthorized S3 read",
            control="Add dark-mode UI toggle to the frontend navbar",
            residual_risk="High risk because control does not restrict bucket access",
        )
        result = evaluate_scenario(scn)
        self.assertEqual(result["status"], "flag_for_review")

    def test_exact_worked_fixture_regression(self):
        results = run_rubric_check(build_default_scenarios())
        statuses = [(r["scenario_id"], r["status"]) for r in results]
        expected = [
            ("SCN-1-COMPLETE", "pass"),
            ("SCN-2-MISSING-ASSET", "fail"),
            ("SCN-3-UNRELATED-CONTROL", "flag_for_review"),
        ]
        self.assertEqual(statuses, expected)
        with self.assertRaises(AssertionError):
            self.assertEqual(statuses[0][1], "fail")


if __name__ == "__main__":
    unittest.main()
