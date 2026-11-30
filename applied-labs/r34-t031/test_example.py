"""Tests for R34-T031. Run:
python3 -m unittest discover -s ./applied-labs/r34-t031 -p "test_*.py"

Set R34_DELIBERATE_WRONG=1 to inject a deliberately wrong expected value; the
suite must then fail (non-zero exit), proving the checks can catch a bad result.
"""

import os
import unittest

import example as ex


class RubricTests(unittest.TestCase):
    def test_complete_scenario_passes(self):
        self.assertEqual(ex.check_scenario(ex.SCENARIOS[0])["status"], ex.PASS)

    def test_scenario_without_asset_fails(self):
        result = ex.check_scenario(ex.SCENARIOS[1])
        self.assertEqual(result["status"], ex.FAIL)
        self.assertIn("missing asset", result["reasons"])

    def test_unrelated_control_flagged_for_review(self):
        self.assertEqual(ex.check_scenario(ex.SCENARIOS[2])["status"], ex.REVIEW)

    def test_missing_key_is_treated_like_empty(self):
        s = dict(ex.SCENARIOS[0]); del s["asset"]
        self.assertEqual(ex.check_scenario(s)["status"], ex.FAIL)

    def test_checker_is_structural_only(self):
        # A badly explained but well-formed answer still passes: humans judge prose.
        s = dict(ex.SCENARIOS[0], residual_risk="idk")
        self.assertEqual(ex.check_scenario(s)["status"], ex.PASS)


class CompareApproachesTests(unittest.TestCase):
    def test_direct_matches_expected_table_on_identical_inputs(self):
        expected = dict(ex.EXPECTED_RESULTS)
        if os.environ.get("R34_DELIBERATE_WRONG") == "1":
            expected["S1-complete"] = ex.FAIL  # deliberately wrong
        for row in ex.compare(expected=expected):
            with self.subTest(row=row["id"]):
                self.assertTrue(row["agree"], row)

    def test_table_covers_every_scenario(self):
        self.assertEqual({s["id"] for s in ex.SCENARIOS}, set(ex.EXPECTED_RESULTS))


if __name__ == "__main__":
    unittest.main()
