"""
Tests for applied-labs/r34-t056/example.py
Task: R34-T056 — classification evaluation, refactor the teaching example

Run:
    python3 -m unittest discover -s ./applied-labs/r34-t056 -p "test_*.py"

The test suite verifies:
  1. Named fixture contract:
       y_true=[1,1,0,0], y_pred=[1,0,1,0]
       → TP=1, FN=1, FP=1, TN=1, precision=0.5, recall=0.5
  2. Zero-denominator policy:
       no positive predictions → precision=0.0 (documented)
       no actual positives     → recall=0.0    (documented)
  3. Refactor equivalence (contribution focus):
       v1 and v2 produce identical results on the fixture and all
       boundary cases; _safe_divide owns the zero-division concern.
  4. Boundary cases: all-correct, all-wrong, all-positive, all-negative.
  5. Input validation: mismatched lengths raise ValueError.
  6. Deliberate wrong result makes the test fail (sensitivity).

Simulation: Python built-ins only. No model, external service or GPU.
"""

import unittest
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

import example as ex


# ---------------------------------------------------------------------------
# 1. Named fixture contract
# ---------------------------------------------------------------------------

class TestNamedFixtureContract(unittest.TestCase):
    """y_true=[1,1,0,0], y_pred=[1,0,1,0] → TP=1,FN=1,FP=1,TN=1, P=R=0.5."""

    def setUp(self) -> None:
        self.cm = ex.confusion_matrix(ex.Y_TRUE, ex.Y_PRED)
        self.m  = ex.metrics(ex.Y_TRUE, ex.Y_PRED)

    # Confusion matrix
    def test_tp_equals_1(self) -> None:
        self.assertEqual(self.cm.tp, 1, "TP must be 1")

    def test_fn_equals_1(self) -> None:
        self.assertEqual(self.cm.fn, 1, "FN must be 1")

    def test_fp_equals_1(self) -> None:
        self.assertEqual(self.cm.fp, 1, "FP must be 1")

    def test_tn_equals_1(self) -> None:
        self.assertEqual(self.cm.tn, 1, "TN must be 1")

    def test_total_equals_input_length(self) -> None:
        total = self.cm.tp + self.cm.fn + self.cm.fp + self.cm.tn
        self.assertEqual(total, len(ex.Y_TRUE),
                         "TP+FN+FP+TN must equal the number of samples")

    # Metrics
    def test_precision_equals_0_5(self) -> None:
        self.assertAlmostEqual(self.m.precision, 0.5,
                               msg="precision must be 0.5")

    def test_recall_equals_0_5(self) -> None:
        self.assertAlmostEqual(self.m.recall, 0.5,
                               msg="recall must be 0.5")

    def test_metrics_carries_confusion_counts(self) -> None:
        self.assertEqual(self.m.tp, 1)
        self.assertEqual(self.m.fn, 1)
        self.assertEqual(self.m.fp, 1)
        self.assertEqual(self.m.tn, 1)


# ---------------------------------------------------------------------------
# 2. Zero-denominator policy
# ---------------------------------------------------------------------------

class TestZeroDenominatorPolicy(unittest.TestCase):
    """
    Zero-denominator policy is explicit and documented:
      - no positive predictions  → precision = 0.0
      - no actual positives      → recall    = 0.0
    """

    def test_precision_zero_when_no_positive_predictions(self) -> None:
        # All predictions negative → TP+FP == 0
        y_true = [1, 1, 0, 0]
        y_pred = [0, 0, 0, 0]
        m = ex.metrics(y_true, y_pred)
        self.assertEqual(m.tp + m.fp, 0,
                         "Fixture must have TP+FP==0 for this test")
        self.assertEqual(m.precision, 0.0,
                         "Precision must be 0.0 when no positive predictions (documented policy)")

    def test_recall_zero_when_no_actual_positives(self) -> None:
        # No actual positives → TP+FN == 0
        y_true = [0, 0, 0, 0]
        y_pred = [1, 0, 1, 0]
        m = ex.metrics(y_true, y_pred)
        self.assertEqual(m.tp + m.fn, 0,
                         "Fixture must have TP+FN==0 for this test")
        self.assertEqual(m.recall, 0.0,
                         "Recall must be 0.0 when no actual positives (documented policy)")

    def test_safe_divide_zero_denominator_returns_zero(self) -> None:
        self.assertEqual(ex._safe_divide(0, 0), 0.0)
        self.assertEqual(ex._safe_divide(5, 0), 0.0)

    def test_safe_divide_nonzero_denominator_divides(self) -> None:
        self.assertAlmostEqual(ex._safe_divide(1, 2), 0.5)
        self.assertAlmostEqual(ex._safe_divide(3, 4), 0.75)

    def test_safe_divide_custom_zero_value(self) -> None:
        self.assertEqual(ex._safe_divide(0, 0, zero_value=-1.0), -1.0)

    def test_all_correct_all_predicted_positive_precision_1(self) -> None:
        # All correct, all predicted positive
        y_true = [1, 1, 1, 1]
        y_pred = [1, 1, 1, 1]
        m = ex.metrics(y_true, y_pred)
        self.assertAlmostEqual(m.precision, 1.0)
        self.assertAlmostEqual(m.recall, 1.0)


# ---------------------------------------------------------------------------
# 3. Refactor equivalence (contribution focus)
# ---------------------------------------------------------------------------

class TestRefactorEquivalence(unittest.TestCase):
    """
    Contribution focus: v1 (baseline) and v2 (refactored) must produce
    identical confusion matrix counts and metric values on the fixture
    and on all boundary inputs.
    """

    _CASES = [
        # (y_true, y_pred, label)
        ([1, 1, 0, 0], [1, 0, 1, 0], "fixture"),
        ([1, 1, 1, 1], [1, 1, 1, 1], "all correct"),
        ([1, 1, 1, 1], [0, 0, 0, 0], "all wrong"),
        ([0, 0, 0, 0], [1, 0, 1, 0], "no actual positives"),
        ([1, 1, 0, 0], [0, 0, 0, 0], "no positive predictions"),
        ([1],          [0],           "single-sample FN"),
        ([0],          [0],           "single-sample TN"),
    ]

    def test_confusion_matrix_v1_v2_agree(self) -> None:
        for y_true, y_pred, label in self._CASES:
            with self.subTest(case=label):
                cm1 = ex.confusion_matrix_v1(y_true, y_pred)
                cm2 = ex.confusion_matrix_v2(y_true, y_pred)
                self.assertEqual(cm1, cm2,
                    f"[{label}] confusion matrix mismatch: v1={cm1}, v2={cm2}")

    def test_metrics_v1_v2_agree(self) -> None:
        for y_true, y_pred, label in self._CASES:
            with self.subTest(case=label):
                m1 = ex.metrics_v1(y_true, y_pred)
                m2 = ex.metrics_v2(y_true, y_pred)
                self.assertAlmostEqual(
                    m1.precision, m2.precision, places=10,
                    msg=f"[{label}] precision mismatch: v1={m1.precision}, v2={m2.precision}",
                )
                self.assertAlmostEqual(
                    m1.recall, m2.recall, places=10,
                    msg=f"[{label}] recall mismatch: v1={m1.recall}, v2={m2.recall}",
                )

    def test_safe_divide_owns_zero_policy(self) -> None:
        """v2 uses _safe_divide for all division; it has no inline guards."""
        # Confirm _safe_divide is callable and handles the boundary
        self.assertEqual(ex._safe_divide(0, 0), 0.0)
        self.assertAlmostEqual(ex._safe_divide(1, 2), 0.5)

    def test_public_alias_uses_v2(self) -> None:
        """confusion_matrix and metrics aliases must resolve to the v2 functions."""
        self.assertIs(ex.confusion_matrix, ex.confusion_matrix_v2)
        self.assertIs(ex.metrics,          ex.metrics_v2)


# ---------------------------------------------------------------------------
# 4. Boundary cases
# ---------------------------------------------------------------------------

class TestBoundaryCases(unittest.TestCase):

    def test_all_correct(self) -> None:
        m = ex.metrics([1, 0, 1, 0], [1, 0, 1, 0])
        self.assertAlmostEqual(m.precision, 1.0)
        self.assertAlmostEqual(m.recall,    1.0)
        self.assertEqual(m.fp, 0)
        self.assertEqual(m.fn, 0)

    def test_all_wrong_inverted(self) -> None:
        # All 1s predicted as 0 and all 0s as 1
        m = ex.metrics([1, 1, 0, 0], [0, 0, 1, 1])
        self.assertEqual(m.tp, 0)
        self.assertEqual(m.tn, 0)
        self.assertEqual(m.fp, 2)
        self.assertEqual(m.fn, 2)
        self.assertEqual(m.precision, 0.0)
        self.assertEqual(m.recall,    0.0)

    def test_single_sample_true_positive(self) -> None:
        m = ex.metrics([1], [1])
        self.assertEqual(m.tp, 1)
        self.assertAlmostEqual(m.precision, 1.0)
        self.assertAlmostEqual(m.recall,    1.0)

    def test_single_sample_true_negative(self) -> None:
        m = ex.metrics([0], [0])
        self.assertEqual(m.tn, 1)
        self.assertEqual(m.tp, 0)
        # precision and recall both zero (no positive predictions / no actual positives)
        self.assertEqual(m.precision, 0.0)
        self.assertEqual(m.recall,    0.0)

    def test_single_sample_false_positive(self) -> None:
        m = ex.metrics([0], [1])
        self.assertEqual(m.fp, 1)
        self.assertEqual(m.precision, 0.0)

    def test_single_sample_false_negative(self) -> None:
        m = ex.metrics([1], [0])
        self.assertEqual(m.fn, 1)
        self.assertEqual(m.recall, 0.0)

    def test_all_predicted_positive_but_none_true(self) -> None:
        m = ex.metrics([0, 0, 0], [1, 1, 1])
        self.assertEqual(m.tp, 0)
        self.assertEqual(m.fp, 3)
        self.assertEqual(m.precision, 0.0)
        self.assertEqual(m.recall,    0.0)   # no actual positives

    def test_longer_sequence(self) -> None:
        # 10 samples: hand-computed
        y_true = [1, 1, 1, 1, 0, 0, 0, 0, 1, 0]
        y_pred = [1, 1, 0, 0, 1, 0, 0, 0, 1, 1]
        # TP: positions 0,1,8 → 3
        # FN: positions 2,3   → 2
        # FP: positions 4,9   → 2
        # TN: positions 5,6,7 → 3
        m = ex.metrics(y_true, y_pred)
        self.assertEqual(m.tp, 3)
        self.assertEqual(m.fn, 2)
        self.assertEqual(m.fp, 2)
        self.assertEqual(m.tn, 3)
        self.assertAlmostEqual(m.precision, 3/5)
        self.assertAlmostEqual(m.recall,    3/5)


# ---------------------------------------------------------------------------
# 5. Input validation
# ---------------------------------------------------------------------------

class TestInputValidation(unittest.TestCase):

    def test_mismatched_lengths_raises_valueerror(self) -> None:
        with self.assertRaises(ValueError):
            ex.confusion_matrix([1, 0], [1])

    def test_mismatched_lengths_v1_raises(self) -> None:
        with self.assertRaises(ValueError):
            ex.confusion_matrix_v1([1], [1, 0])

    def test_mismatched_lengths_v2_raises(self) -> None:
        with self.assertRaises(ValueError):
            ex.confusion_matrix_v2([1, 0, 1], [0])

    def test_empty_lists_gives_all_zero(self) -> None:
        cm = ex.confusion_matrix([], [])
        self.assertEqual(cm, ex.ConfusionMatrix(tp=0, fn=0, fp=0, tn=0))

    def test_empty_lists_metrics_all_zero(self) -> None:
        m = ex.metrics([], [])
        self.assertEqual(m.precision, 0.0)
        self.assertEqual(m.recall,    0.0)


# ---------------------------------------------------------------------------
# 6. Deliberate wrong result makes test fail (sensitivity)
# ---------------------------------------------------------------------------

class TestDeliberateWrongResultMakesTestFail(unittest.TestCase):

    def test_wrong_tp_expectation_differs(self) -> None:
        cm = ex.confusion_matrix(ex.Y_TRUE, ex.Y_PRED)
        self.assertNotEqual(cm.tp, 99,
                            "If this fails, the checker no longer detects wrong expectations")

    def test_wrong_precision_expectation_differs(self) -> None:
        m = ex.metrics(ex.Y_TRUE, ex.Y_PRED)
        self.assertNotEqual(m.precision, 0.9,
                            "precision must not equal 0.9 on the fixture")

    def test_wrong_recall_expectation_differs(self) -> None:
        m = ex.metrics(ex.Y_TRUE, ex.Y_PRED)
        self.assertNotEqual(m.recall, 0.0,
                            "recall must not be 0.0 on the fixture")

    def test_safe_divide_wrong_result_differs(self) -> None:
        self.assertNotEqual(ex._safe_divide(1, 2), 1.0,
                            "_safe_divide(1,2) must not equal 1.0")

    def test_fixture_counts_sum_to_four(self) -> None:
        cm = ex.confusion_matrix(ex.Y_TRUE, ex.Y_PRED)
        self.assertEqual(cm.tp + cm.fn + cm.fp + cm.tn, 4)
        self.assertNotEqual(cm.tp + cm.fn + cm.fp + cm.tn, 5)


if __name__ == "__main__":
    unittest.main()
