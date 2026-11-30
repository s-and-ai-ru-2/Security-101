import unittest

from example import (
    FAIL,
    FIELD_CONCEPTS,
    PASS,
    REQUIRED_FIELDS,
    REVIEW,
    SCENARIOS,
    STATUS_CONCEPTS,
    ScenarioError,
    check_scenario,
)


def good_scenario():
    return {
        "asset": "admin console",
        "threat": "excessive privileges",
        "control": "least privilege",
        "residual_risk": "a compromised admin account could still change settings",
    }


class TestRubric(unittest.TestCase):
    # ----- The three rules from the task -----
    def test_complete_scenario_passes(self):
        status, _ = check_scenario(good_scenario())
        self.assertEqual(status, PASS)

    def test_missing_asset_fails(self):
        scenario = good_scenario()
        scenario["asset"] = ""
        status, reason = check_scenario(scenario)
        self.assertEqual(status, FAIL)
        self.assertIn("asset", reason)

    def test_unrelated_control_flagged_for_review(self):
        scenario = good_scenario()
        scenario["control"] = "secure cookies"  # real control, wrong threat
        status, _ = check_scenario(scenario)
        self.assertEqual(status, REVIEW)

    # ----- Boundary cases -----
    def test_blank_asset_fails(self):
        scenario = good_scenario()
        scenario["asset"] = "   "
        self.assertEqual(check_scenario(scenario)[0], FAIL)

    def test_missing_key_fails_and_is_named(self):
        scenario = good_scenario()
        del scenario["residual_risk"]
        status, reason = check_scenario(scenario)
        self.assertEqual(status, FAIL)
        self.assertIn("residual_risk", reason)

    def test_unknown_threat_flagged_for_review(self):
        scenario = good_scenario()
        scenario["threat"] = "alien invasion"
        self.assertEqual(check_scenario(scenario)[0], REVIEW)

    def test_case_and_extra_spaces_are_ignored(self):
        scenario = good_scenario()
        scenario["threat"] = "  Excessive Privileges "
        scenario["control"] = " LEAST PRIVILEGE "
        self.assertEqual(check_scenario(scenario)[0], PASS)

    # ----- Failure case: invalid input -----
    def test_invalid_input_raises_clear_error(self):
        for bad in (None, "just text", 42, []):
            with self.subTest(bad=bad):
                with self.assertRaises(ScenarioError) as context:
                    check_scenario(bad)
                self.assertIn("asset", str(context.exception))

    # ----- Limit of automated grading -----
    def test_checker_checks_structure_only(self):
        scenario = good_scenario()
        scenario["residual_risk"] = "blah blah"  # poor explanation, still well-formed
        self.assertEqual(check_scenario(scenario)[0], PASS)

    # ----- Every public input and output is tied to a lesson concept -----
    def test_every_input_field_has_a_concept(self):
        self.assertEqual(set(FIELD_CONCEPTS), set(REQUIRED_FIELDS))
        for text in FIELD_CONCEPTS.values():
            self.assertTrue(text.strip())

    def test_every_output_status_has_a_concept(self):
        self.assertEqual(set(STATUS_CONCEPTS), {PASS, FAIL, REVIEW})
        for text in STATUS_CONCEPTS.values():
            self.assertTrue(text.strip())

    # ----- The three built-in scenarios -----
    def test_builtin_scenarios_give_expected_results(self):
        expected = {
            "complete_scenario": PASS,
            "missing_asset": FAIL,
            "unrelated_control": REVIEW,
        }
        self.assertEqual(set(SCENARIOS), set(expected))
        for name, status in expected.items():
            with self.subTest(name=name):
                self.assertEqual(check_scenario(SCENARIOS[name])[0], status)


if __name__ == "__main__":
    unittest.main()
