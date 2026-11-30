"""Tests for R34-T033. Run:
python3 -m unittest discover -s ./applied-labs/r34-t033 -p "test_*.py"

Set R34_DELIBERATE_WRONG=1 to inject a deliberately wrong expectation; the suite
must then fail with a non-zero exit.
"""

import os
import unittest

import example as ex


class RubricWithLocalAdapterTests(unittest.TestCase):
    def setUp(self):
        self.catalog = ex.LocalControlCatalog(ex.STANDARDS_REGISTER)

    def test_complete_scenario_passes(self):
        expected = ex.FAIL if os.environ.get("R34_DELIBERATE_WRONG") == "1" else ex.PASS
        self.assertEqual(ex.check_scenario(ex.SCENARIOS[0], self.catalog)["status"], expected)

    def test_scenario_without_asset_fails(self):
        result = ex.check_scenario(ex.SCENARIOS[1], self.catalog)
        self.assertEqual(result["status"], ex.FAIL)
        self.assertIn("missing asset", result["reasons"])

    def test_missing_field_fails_before_calling_dependency(self):
        ex.check_scenario(ex.SCENARIOS[1], self.catalog)
        self.assertEqual(self.catalog.calls, [])

    def test_unrelated_control_flagged_for_review(self):
        self.assertEqual(ex.check_scenario(ex.SCENARIOS[2], self.catalog)["status"], ex.REVIEW)

    def test_unknown_threat_goes_to_review(self):
        s = dict(ex.SCENARIOS[0], threat="alien invasion")
        self.assertEqual(ex.check_scenario(s, self.catalog)["status"], ex.REVIEW)

    def test_adapter_is_deterministic(self):
        a = [ex.check_scenario(s, ex.LocalControlCatalog(ex.STANDARDS_REGISTER)) for s in ex.SCENARIOS]
        b = [ex.check_scenario(s, ex.LocalControlCatalog(ex.STANDARDS_REGISTER)) for s in ex.SCENARIOS]
        self.assertEqual(a, b)

    def test_any_callable_can_replace_the_adapter(self):
        stub = lambda threat: {"multi-factor authentication"}
        self.assertEqual(ex.check_scenario(ex.SCENARIOS[0], stub)["status"], ex.PASS)

    def test_adapter_returns_copy_not_internal_state(self):
        got = self.catalog("weak passwords"); got.add("anything")
        self.assertNotIn("anything", self.catalog("weak passwords"))


if __name__ == "__main__":
    unittest.main()
