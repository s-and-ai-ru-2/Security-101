"""
Tests for applied-labs/r34-t060/example.py
Task: R34-T060 — security-scenario rubric, compare two approaches

Run:
    python3 -m unittest discover -s ./applied-labs/r34-t060 -p "test_*.py"

The test suite verifies:
  1. A complete, internally consistent scenario passes (complete=True, consistent=True).
  2. A scenario without an asset fails the completeness check.
  3. A control unrelated to the named threat is flagged for review (consistent=False).
  4. Approach A and Approach B produce identical complete/consistent outcomes
     for all three fixture scenarios (contribution focus: compare two approaches).
  5. A deliberate wrong result makes at least one test fail (checked via
     a sub-test that asserts the wrong outcome and expects it to differ
     from the actual result — this proves the suite is sensitive).

Simulation note: threat-to-control relevance is determined by a local
keyword table inside example.py, not by an AI model or external service.
"""

import unittest
import sys
import os

# Allow running from repository root or from the lab directory.
sys.path.insert(0, os.path.dirname(__file__))

import example as ex


class TestCompleteScenarioPasses(unittest.TestCase):
    """S1 — complete, consistent scenario — must pass."""

    def setUp(self) -> None:
        self.result = ex.check_scenario(ex.SCENARIOS[0])  # S1

    def test_complete(self) -> None:
        self.assertTrue(self.result["complete"],
                        "Complete scenario must have complete=True")

    def test_consistent(self) -> None:
        self.assertIs(self.result["consistent"], True,
                      "Complete scenario with related control must be consistent")

    def test_no_issues(self) -> None:
        self.assertEqual(len(self.result["issues"]), 0,
                         "Complete scenario must have no issues")


class TestMissingAssetFails(unittest.TestCase):
    """S2 — missing asset field — must fail completeness."""

    def setUp(self) -> None:
        self.result = ex.check_scenario(ex.SCENARIOS[1])  # S2

    def test_not_complete(self) -> None:
        self.assertFalse(self.result["complete"],
                         "Scenario without asset must have complete=False")

    def test_asset_issue_reported(self) -> None:
        messages = " ".join(self.result["issues"]).lower()
        self.assertIn("asset", messages,
                      "Issue message must mention the missing 'asset' field")

    def test_has_issues(self) -> None:
        self.assertGreater(len(self.result["issues"]), 0,
                           "Scenario without asset must report at least one issue")


class TestUnrelatedControlFlaggedForReview(unittest.TestCase):
    """S3 — control unrelated to threat — must be flagged (consistent=False)."""

    def setUp(self) -> None:
        self.result = ex.check_scenario(ex.SCENARIOS[2])  # S3

    def test_complete(self) -> None:
        self.assertTrue(self.result["complete"],
                        "S3 has all fields; it must be complete")

    def test_inconsistent(self) -> None:
        self.assertIs(self.result["consistent"], False,
                      "Unrelated control must set consistent=False")

    def test_flagged_in_issues(self) -> None:
        messages = " ".join(self.result["issues"]).lower()
        self.assertIn("review", messages,
                      "Issue message must mention 'review' for unrelated control")


class TestApproachComparison(unittest.TestCase):
    """
    Contribution focus: Approach A (direct) vs Approach B (table) must agree
    on 'complete' and 'consistent' for every fixture scenario.
    """

    def test_approaches_agree_for_all_scenarios(self) -> None:
        for scenario in ex.SCENARIOS:
            with self.subTest(scenario_id=scenario["id"]):
                result_a = ex.check_scenario(scenario)
                result_b = ex.check_scenario_via_table(scenario)
                self.assertEqual(
                    result_a["complete"],
                    result_b["complete"],
                    f"[{scenario['id']}] complete mismatch: "
                    f"A={result_a['complete']}, B={result_b['complete']}",
                )
                self.assertEqual(
                    result_a["consistent"],
                    result_b["consistent"],
                    f"[{scenario['id']}] consistent mismatch: "
                    f"A={result_a['consistent']}, B={result_b['consistent']}",
                )

    def test_table_raises_for_unknown_id(self) -> None:
        unknown = {"id": "UNKNOWN", "asset": "x", "threat": "y",
                   "control": "z", "residual_risk": "r"}
        with self.assertRaises(KeyError):
            ex.check_scenario_via_table(unknown)


class TestDeliberateWrongResultMakesTestFail(unittest.TestCase):
    """
    Demonstrate test sensitivity: a deliberately wrong expected value must
    differ from the actual result, confirming the suite would catch regressions.
    """

    def test_wrong_expectation_differs_from_actual(self) -> None:
        # S1 is complete=True; a wrong expectation of False must NOT match.
        result = ex.check_scenario(ex.SCENARIOS[0])
        wrong_expectation = False
        self.assertNotEqual(
            result["complete"],
            wrong_expectation,
            "If this assertion fails the checker no longer detects the "
            "wrong expected value — the test suite would be insensitive.",
        )

    def test_wrong_control_relevance_detected(self) -> None:
        # Inject a scenario with an unrelated control; checker must flag it.
        bad_scenario = {
            "id": "BAD",
            "asset": "Web server",
            "threat": "Credential stuffing attack over HTTP login endpoint",
            "control": "Replace office carpet",   # completely unrelated
            "residual_risk": "None stated",
        }
        result = ex.check_scenario(bad_scenario)
        self.assertFalse(
            result["consistent"],
            "Injected scenario with unrelated control must be flagged inconsistent",
        )


class TestBoundaryAndEdgeCases(unittest.TestCase):
    """Boundary and failure scenarios."""

    def test_all_fields_whitespace_counts_as_missing(self) -> None:
        s = {"id": "W", "asset": "   ", "threat": "  ", "control": "  ",
             "residual_risk": "  "}
        result = ex.check_scenario(s)
        self.assertFalse(result["complete"],
                         "Whitespace-only fields must count as missing")

    def test_empty_scenario_reports_all_missing_fields(self) -> None:
        s = {"id": "EMPTY", "asset": "", "threat": "", "control": "",
             "residual_risk": ""}
        result = ex.check_scenario(s)
        self.assertFalse(result["complete"])
        self.assertEqual(len(result["issues"]), 4,
                         "Four empty fields must each produce one issue")

    def test_check_all_returns_three_results(self) -> None:
        results = ex.check_all_scenarios()
        self.assertEqual(len(results), 3,
                         "check_all_scenarios must return one result per fixture")

    def test_unrecognised_threat_gives_unrecognised_consistent(self) -> None:
        s = {
            "id": "UNK",
            "asset": "Some asset",
            "threat": "Quantum tunnelling attack",   # not in keyword table
            "control": "Magic shield",
            "residual_risk": "Unknown",
        }
        result = ex.check_scenario(s)
        self.assertEqual(
            result["consistent"], "unrecognised",
            "Unknown threat must yield consistent='unrecognised'",
        )


if __name__ == "__main__":
    unittest.main()
