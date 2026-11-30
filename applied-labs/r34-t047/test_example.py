import unittest

from example import (
    FAIL,
    PASS,
    REVIEW,
    SCENARIOS,
    ScenarioError,
    check_scenario,
)


def good_scenario():
    return {
        "asset": "customer database",
        "threat": "SQL injection",
        "control": "parameterized queries",
        "residual_risk": "misconfigured permissions could still expose some records",
    }


class TestScenarioRubric(unittest.TestCase):
    # ----- Normal case -----
    def test_complete_scenario_passes(self):
        status, _ = check_scenario(good_scenario())
        self.assertEqual(status, PASS)

    # ----- Failure cases: missing data -----
    def test_missing_asset_fails(self):
        scenario = good_scenario()
        scenario["asset"] = ""
        status, reason = check_scenario(scenario)
        self.assertEqual(status, FAIL)
        self.assertIn("asset", reason)

    def test_blank_asset_fails(self):
        scenario = good_scenario()
        scenario["asset"] = "   "
        status, _ = check_scenario(scenario)
        self.assertEqual(status, FAIL)

    def test_multiple_missing_fields_are_listed(self):
        status, reason = check_scenario({"asset": "", "threat": "sql injection"})
        self.assertEqual(status, FAIL)
        for field in ("asset", "control", "residual_risk"):
            self.assertIn(field, reason)

    # ----- Flagged for human review -----
    def test_unrelated_control_flagged_for_review(self):
        scenario = good_scenario()
        scenario["control"] = "output encoding"
        status, _ = check_scenario(scenario)
        self.assertEqual(status, REVIEW)

    def test_unknown_threat_flagged_for_review(self):
        scenario = good_scenario()
        scenario["threat"] = "alien invasion"
        status, _ = check_scenario(scenario)
        self.assertEqual(status, REVIEW)

    # ----- Boundary case -----
    def test_case_and_extra_spaces_are_ignored(self):
        scenario = good_scenario()
        scenario["threat"] = "  SQL Injection "
        scenario["control"] = " Parameterized Queries "
        status, _ = check_scenario(scenario)
        self.assertEqual(status, PASS)

    # ----- Invalid input and recovery -----
    def test_invalid_input_raises_clear_error(self):
        for bad in (None, "just text", 42, []):
            with self.subTest(bad=bad):
                with self.assertRaises(ScenarioError) as context:
                    check_scenario(bad)
                self.assertIn("asset", str(context.exception))

    def test_recovery_after_invalid_input(self):
        with self.assertRaises(ScenarioError):
            check_scenario(None)
        status, _ = check_scenario(good_scenario())  # next valid input works
        self.assertEqual(status, PASS)

    # ----- The three built-in scenarios -----
    def test_builtin_scenarios_give_expected_results(self):
        expected = {
            "complete_scenario": PASS,
            "missing_asset": FAIL,
            "unrelated_control": REVIEW,
        }
        for name, status in expected.items():
            with self.subTest(name=name):
                self.assertEqual(check_scenario(SCENARIOS[name])[0], status)


if __name__ == "__main__":
    unittest.main()
