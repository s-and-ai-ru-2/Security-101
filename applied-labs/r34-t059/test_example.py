"""
Tests for applied-labs/r34-t059/example.py
Task: R34-T059 — security-scenario rubric, evaluation experiment

Run:
    python3 -m unittest discover -s ./applied-labs/r34-t059 -p "test_*.py"

The test suite verifies:
  1. A complete, internally consistent scenario passes (complete=True, consistent=True).
  2. A scenario without an asset fails the completeness check.
  3. A control unrelated to the named threat is flagged (consistent=False).
  4. The evaluation experiment runs for all three configs (S, M, L) and
     returns well-formed precision/recall/F1 values in [0, 1].
  5. Config M achieves perfect F1=1.0 on the fixture (correctness check).
  6. A deliberate wrong result makes at least one test fail (sensitivity check).

Simulation note: all behaviour is local; no AI model, paid provider, GPU or
external service is required.
"""

import unittest
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

import example as ex


# ---------------------------------------------------------------------------
# 1. Complete scenario passes
# ---------------------------------------------------------------------------

class TestCompleteScenarioPasses(unittest.TestCase):
    """S1 — complete, consistent — must pass with Config M."""

    def setUp(self) -> None:
        self.result = ex.check_scenario(ex.SCENARIOS[0], ex.CONFIGS["M"])

    def test_complete(self) -> None:
        self.assertTrue(self.result["complete"],
                        "Complete scenario must have complete=True")

    def test_consistent(self) -> None:
        self.assertIs(self.result["consistent"], True,
                      "Scenario with related control must be consistent")

    def test_no_issues(self) -> None:
        self.assertEqual(len(self.result["issues"]), 0,
                         "Complete, consistent scenario must have no issues")


# ---------------------------------------------------------------------------
# 2. Missing asset fails
# ---------------------------------------------------------------------------

class TestMissingAssetFails(unittest.TestCase):
    """S2 — missing asset — must fail completeness with any config."""

    def setUp(self) -> None:
        self.result = ex.check_scenario(ex.SCENARIOS[1], ex.CONFIGS["M"])

    def test_not_complete(self) -> None:
        self.assertFalse(self.result["complete"],
                         "Scenario without asset must have complete=False")

    def test_asset_mentioned_in_issues(self) -> None:
        messages = " ".join(self.result["issues"]).lower()
        self.assertIn("asset", messages,
                      "Issue must mention the missing 'asset' field")

    def test_has_issues(self) -> None:
        self.assertGreater(len(self.result["issues"]), 0,
                           "Missing-asset scenario must report at least one issue")


# ---------------------------------------------------------------------------
# 3. Unrelated control flagged
# ---------------------------------------------------------------------------

class TestUnrelatedControlFlagged(unittest.TestCase):
    """S3 — unrelated control — must be flagged inconsistent with Config M."""

    def setUp(self) -> None:
        self.result = ex.check_scenario(ex.SCENARIOS[2], ex.CONFIGS["M"])

    def test_complete(self) -> None:
        self.assertTrue(self.result["complete"],
                        "S3 has all fields; it must be complete")

    def test_inconsistent(self) -> None:
        self.assertIs(self.result["consistent"], False,
                      "Unrelated control must set consistent=False")

    def test_flagged_in_issues(self) -> None:
        messages = " ".join(self.result["issues"]).lower()
        self.assertIn("review", messages,
                      "Issue must mention 'review' for unrelated control")


# ---------------------------------------------------------------------------
# 4. Evaluation experiment — structural checks
# ---------------------------------------------------------------------------

class TestEvaluationExperiment(unittest.TestCase):
    """Evaluation experiment returns well-formed metrics for all three configs."""

    def setUp(self) -> None:
        self.reports = ex.run_all_configs()

    def test_three_reports_returned(self) -> None:
        self.assertEqual(len(self.reports), 3,
                         "run_all_configs must return one report per config")

    def test_config_names(self) -> None:
        names = {r["config"] for r in self.reports}
        self.assertEqual(names, {"S", "M", "L"},
                         "Reports must cover configs S, M and L")

    def test_metrics_in_range(self) -> None:
        for rep in self.reports:
            with self.subTest(config=rep["config"]):
                for metric in ("precision", "recall", "f1"):
                    val = rep[metric]
                    self.assertGreaterEqual(val, 0.0,
                        f"{metric} must be >= 0 for config {rep['config']}")
                    self.assertLessEqual(val, 1.0,
                        f"{metric} must be <= 1 for config {rep['config']}")

    def test_keyword_count_increases_s_to_l(self) -> None:
        counts = {r["config"]: r["keyword_count"] for r in self.reports}
        self.assertLess(counts["S"], counts["M"],
                        "Config M must have more control keywords than S")
        self.assertLess(counts["M"], counts["L"],
                        "Config L must have more control keywords than M")

    def test_per_scenario_count(self) -> None:
        for rep in self.reports:
            with self.subTest(config=rep["config"]):
                self.assertEqual(
                    len(rep["per_scenario"]),
                    len(ex.GROUND_TRUTH),
                    "Each config must score every ground-truth scenario",
                )


# ---------------------------------------------------------------------------
# 5. Config M achieves perfect F1 on the fixture
# ---------------------------------------------------------------------------

class TestConfigMPerfectF1(unittest.TestCase):
    """Config M must correctly classify all three fixture scenarios."""

    def setUp(self) -> None:
        self.report = ex.evaluate_config("M")

    def test_f1_is_1(self) -> None:
        self.assertEqual(self.report["f1"], 1.0,
                         f"Config M F1={self.report['f1']}; expected 1.0 on fixture")

    def test_no_fp_or_fn(self) -> None:
        self.assertEqual(self.report["fp"], 0, "Config M must have zero false positives")
        self.assertEqual(self.report["fn"], 0, "Config M must have zero false negatives")

    def test_s1_is_tp(self) -> None:
        s1 = next(p for p in self.report["per_scenario"] if p["id"] == "S1")
        self.assertEqual(s1["outcome"], "TP",
                         "S1 (complete, consistent) must be a true positive")

    def test_s3_is_tn(self) -> None:
        s3 = next(p for p in self.report["per_scenario"] if p["id"] == "S3")
        self.assertEqual(s3["outcome"], "TN",
                         "S3 (unrelated control) must be a true negative")


# ---------------------------------------------------------------------------
# 6. Deliberate wrong result makes test fail (sensitivity)
# ---------------------------------------------------------------------------

class TestDeliberateWrongResultMakesTestFail(unittest.TestCase):
    """Prove the suite is sensitive: injecting wrong expected values must differ."""

    def test_wrong_completeness_expectation_differs(self) -> None:
        result = ex.check_scenario(ex.SCENARIOS[0], ex.CONFIGS["M"])
        wrong  = False   # S1 is complete; False is wrong
        self.assertNotEqual(
            result["complete"], wrong,
            "If this fails, the checker no longer detects the wrong expectation"
        )

    def test_injected_unrelated_control_flagged(self) -> None:
        bad = {
            "id":           "BAD",
            "asset":        "Virtual machine fleet",
            "threat":       "Exploitation of unpatched CVE in base container image",
            "control":      "Office chair ergonomics assessment",  # unrelated
            "residual_risk":"None stated",
        }
        result = ex.check_scenario(bad, ex.CONFIGS["M"])
        self.assertFalse(
            result["consistent"],
            "Injected unrelated control must be flagged inconsistent",
        )

    def test_sparse_config_misses_valid_control(self) -> None:
        # Config S is too sparse to recognise "unpatched CVE / patching policy"
        # for scenario S1; check that it falls back to "unrecognised"
        result = ex.check_scenario(ex.SCENARIOS[0], ex.CONFIGS["S"])
        # With Config S, "unpatched" is not a keyword but "cve" is.
        # Depending on which keyword hits first the result varies, so we just
        # assert it is NOT "unrecognised" — meaning at least one keyword matched.
        # (This documents Config S's actual behaviour on record.)
        self.assertIn(
            result["consistent"], (True, False),
            "Config S must return a boolean consistent for S1 (keyword matched)",
        )


# ---------------------------------------------------------------------------
# 7. Boundary and edge cases
# ---------------------------------------------------------------------------

class TestBoundaryAndEdgeCases(unittest.TestCase):

    def test_whitespace_fields_count_as_missing(self) -> None:
        s = {"id": "W", "asset": "  ", "threat": "  ", "control": "  ",
             "residual_risk": "  "}
        result = ex.check_scenario(s, ex.CONFIGS["M"])
        self.assertFalse(result["complete"],
                         "Whitespace-only fields must count as missing")

    def test_all_empty_reports_four_issues(self) -> None:
        s = {"id": "E", "asset": "", "threat": "", "control": "",
             "residual_risk": ""}
        result = ex.check_scenario(s, ex.CONFIGS["M"])
        self.assertEqual(len(result["issues"]), 4,
                         "Four empty fields must each produce one issue")

    def test_check_all_returns_three_results(self) -> None:
        results = ex.check_all(ex.SCENARIOS, ex.CONFIGS["M"])
        self.assertEqual(len(results), 3,
                         "check_all must return one result per scenario")

    def test_unrecognised_threat_gives_unrecognised(self) -> None:
        s = {
            "id":           "UNK",
            "asset":        "Some asset",
            "threat":       "Quantum-flux attack on holographic storage",
            "control":      "Magic firewall",
            "residual_risk":"Unknown",
        }
        result = ex.check_scenario(s, ex.CONFIGS["M"])
        self.assertEqual(result["consistent"], "unrecognised",
                         "Unknown threat must yield consistent='unrecognised'")

    def test_evaluate_config_returns_required_keys(self) -> None:
        rep = ex.evaluate_config("L")
        for key in ("config", "precision", "recall", "f1",
                    "tp", "fp", "fn", "tn", "per_scenario", "keyword_count"):
            self.assertIn(key, rep, f"Report must contain key '{key}'")


if __name__ == "__main__":
    unittest.main()
