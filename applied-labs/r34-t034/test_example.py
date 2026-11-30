"""Tests for R34-T034. Run:
python3 -m unittest discover -s ./applied-labs/r34-t034 -p "test_*.py"

Set R34_DELIBERATE_WRONG=1 to inject a deliberately wrong expectation; the suite
must then fail with a non-zero exit.
"""

import os
import unittest

import example as ex


class RubricTraceTests(unittest.TestCase):
    def test_complete_scenario_passes(self):
        expected = ex.REVIEW if os.environ.get("R34_DELIBERATE_WRONG") == "1" else ex.PASS
        self.assertEqual(ex.check_with_trace(ex.SCENARIOS[0])[0], expected)

    def test_scenario_without_asset_fails(self):
        status, trace = ex.check_with_trace(ex.SCENARIOS[1])
        self.assertEqual(status, ex.FAIL)
        self.assertEqual(trace[0]["missing"], ["asset"])
        self.assertIsNone(trace[1]["related"])

    def test_unrelated_control_flagged_for_review(self):
        status, trace = ex.check_with_trace(ex.SCENARIOS[2])
        self.assertEqual(status, ex.REVIEW)
        self.assertFalse(trace[1]["related"])

    def test_trace_has_one_snapshot_per_step(self):
        _, trace = ex.check_with_trace(ex.SCENARIOS[0])
        self.assertEqual([t["step"] for t in trace], ["fields", "relation", "verdict"])

    def test_invariant_holds_for_every_fixture_scenario(self):
        for s in ex.SCENARIOS:
            with self.subTest(s=s["id"]):
                self.assertTrue(ex.invariant_holds(*ex.check_with_trace(s)))

    def test_invariant_detects_tampered_final_status(self):
        status, trace = ex.check_with_trace(ex.SCENARIOS[1])
        self.assertFalse(ex.invariant_holds(ex.PASS, trace))

    def test_invariant_detects_tampered_intermediate_state(self):
        status, trace = ex.check_with_trace(ex.SCENARIOS[2])
        trace[1] = dict(trace[1], related=True)
        self.assertFalse(ex.invariant_holds(status, trace))


if __name__ == "__main__":
    unittest.main()
