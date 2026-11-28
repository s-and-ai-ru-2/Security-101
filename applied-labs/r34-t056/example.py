"""
Applied Lab R34-T056 — Classification evaluation: refactor the teaching example
Lesson: 7.1 Data security key concepts (Module 7: Data Security)

This module computes a confusion matrix, precision and recall for a binary
classifier using fixed predicted and true labels.  It illustrates how a
data-classification model's accuracy can be measured — a concept directly
relevant to DLP and data-classification tooling described in the lesson.

Contract
--------
  y_true = [1, 1, 0, 0]
  y_pred = [1, 0, 1, 0]

  TP=1, FN=1, FP=1, TN=1
  precision = TP / (TP + FP) = 1/2 = 0.5
  recall    = TP / (TP + FN) = 1/2 = 0.5

  Zero-denominator policy (documented):
    precision = 0.0 when (TP + FP) == 0  (no positive predictions)
    recall    = 0.0 when (TP + FN) == 0  (no actual positives)

Refactor focus (R34-T056)
--------------------------
Version 1 — Baseline (monolithic):
  confusion_matrix_v1() and metrics_v1() implement the full contract in a
  single flat function each, with inline denominator guards.

Version 2 — Refactored (extracted responsibility):
  _safe_divide() is extracted as a named, tested helper that owns the
  zero-denominator policy.  confusion_matrix_v2() and metrics_v2() delegate
  all division to _safe_divide(), removing duplicated guard logic.

Both versions expose the same public interface and are proved equivalent on
the fixture in test_example.py::TestRefactorEquivalence.

Simulation note: all computation uses Python built-ins only.  No model
download, paid provider, GPU or external service is involved.  This is a
local fixture — results describe the fixture, not any real classifier.
"""

from __future__ import annotations

from typing import NamedTuple

# ---------------------------------------------------------------------------
# Shared types
# ---------------------------------------------------------------------------

class ConfusionMatrix(NamedTuple):
    tp: int   # True Positive
    fn: int   # False Negative
    fp: int   # False Positive
    tn: int   # True Negative


class Metrics(NamedTuple):
    precision: float
    recall:    float
    tp: int
    fn: int
    fp: int
    tn: int


# ---------------------------------------------------------------------------
# Fixture
# ---------------------------------------------------------------------------

Y_TRUE = [1, 1, 0, 0]
Y_PRED = [1, 0, 1, 0]

# ---------------------------------------------------------------------------
# Version 1 — Baseline (monolithic, inline denominator guards)
# ---------------------------------------------------------------------------

def confusion_matrix_v1(
    y_true: list[int],
    y_pred: list[int],
) -> ConfusionMatrix:
    """
    Version 1 baseline: compute TP, FN, FP, TN by iterating over label pairs.
    Positive class is 1; negative class is 0.
    """
    if len(y_true) != len(y_pred):
        raise ValueError(
            f"y_true and y_pred must have the same length "
            f"(got {len(y_true)} vs {len(y_pred)})"
        )
    tp = fn = fp = tn = 0
    for true, pred in zip(y_true, y_pred):
        if true == 1 and pred == 1:
            tp += 1
        elif true == 1 and pred == 0:
            fn += 1
        elif true == 0 and pred == 1:
            fp += 1
        else:
            tn += 1
    return ConfusionMatrix(tp=tp, fn=fn, fp=fp, tn=tn)


def metrics_v1(
    y_true: list[int],
    y_pred: list[int],
) -> Metrics:
    """
    Version 1 baseline: compute precision and recall with inline zero-division guards.

    Zero-denominator policy:
      precision = 0.0 when TP + FP == 0 (no positive predictions made).
      recall    = 0.0 when TP + FN == 0 (no actual positives in y_true).
    """
    cm = confusion_matrix_v1(y_true, y_pred)
    # Inline guard — duplicated pattern that v2 will extract
    precision = cm.tp / (cm.tp + cm.fp) if (cm.tp + cm.fp) > 0 else 0.0
    recall    = cm.tp / (cm.tp + cm.fn) if (cm.tp + cm.fn) > 0 else 0.0
    return Metrics(
        precision=precision,
        recall=recall,
        tp=cm.tp, fn=cm.fn, fp=cm.fp, tn=cm.tn,
    )


# ---------------------------------------------------------------------------
# Version 2 — Refactored: extracted _safe_divide responsibility
# ---------------------------------------------------------------------------

def _safe_divide(numerator: int, denominator: int, zero_value: float = 0.0) -> float:
    """
    Named responsibility: divide numerator by denominator.

    When denominator == 0, return *zero_value* instead of raising ZeroDivisionError.
    This is the documented zero-denominator policy for precision and recall:
      - precision zero_value = 0.0  (no positive predictions → precision undefined → 0)
      - recall    zero_value = 0.0  (no actual positives    → recall    undefined → 0)

    This helper owns the entire zero-division concern; callers contain no guards.
    """
    if denominator == 0:
        return zero_value
    return numerator / denominator


def confusion_matrix_v2(
    y_true: list[int],
    y_pred: list[int],
) -> ConfusionMatrix:
    """
    Version 2 refactored: identical logic to confusion_matrix_v1.
    (The confusion matrix never divides; this version exists for symmetry
    and to confirm the interface is unchanged after the refactor.)
    """
    if len(y_true) != len(y_pred):
        raise ValueError(
            f"y_true and y_pred must have the same length "
            f"(got {len(y_true)} vs {len(y_pred)})"
        )
    tp = fn = fp = tn = 0
    for true, pred in zip(y_true, y_pred):
        if true == 1 and pred == 1:
            tp += 1
        elif true == 1 and pred == 0:
            fn += 1
        elif true == 0 and pred == 1:
            fp += 1
        else:
            tn += 1
    return ConfusionMatrix(tp=tp, fn=fn, fp=fp, tn=tn)


def metrics_v2(
    y_true: list[int],
    y_pred: list[int],
) -> Metrics:
    """
    Version 2 refactored: delegates all division to _safe_divide().
    No inline guards — the zero-denominator responsibility is centralised.
    Same public interface and identical results as metrics_v1().
    """
    cm = confusion_matrix_v2(y_true, y_pred)
    precision = _safe_divide(cm.tp, cm.tp + cm.fp)
    recall    = _safe_divide(cm.tp, cm.tp + cm.fn)
    return Metrics(
        precision=precision,
        recall=recall,
        tp=cm.tp, fn=cm.fn, fp=cm.fp, tn=cm.tn,
    )


# ---------------------------------------------------------------------------
# Convenience aliases (use v2 as the canonical public API)
# ---------------------------------------------------------------------------

confusion_matrix = confusion_matrix_v2
metrics          = metrics_v2


# ---------------------------------------------------------------------------
# CLI entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print("=" * 65)
    print("Classification evaluation — refactor teaching example (R34-T056)")
    print("Lesson: 7.1 Data security key concepts")
    print("=" * 65)
    print()
    print(f"  y_true = {Y_TRUE}")
    print(f"  y_pred = {Y_PRED}")
    print()

    cm = confusion_matrix(Y_TRUE, Y_PRED)
    m  = metrics(Y_TRUE, Y_PRED)

    print(f"  Confusion matrix:  TP={cm.tp}  FN={cm.fn}  FP={cm.fp}  TN={cm.tn}")
    print(f"  Precision:         {m.precision:.3f}")
    print(f"  Recall:            {m.recall:.3f}")
    print()

    # Zero-denominator policy demo
    all_neg_pred = [0, 0, 0, 0]
    m_no_pos = metrics(Y_TRUE, all_neg_pred)
    print(f"  Zero-denominator policy (y_pred all-zero):")
    print(f"    y_pred = {all_neg_pred}")
    print(f"    TP+FP  = {m_no_pos.tp + m_no_pos.fp}  → precision = {m_no_pos.precision:.3f}  (documented: 0.0)")
    print()

    # Refactor equivalence
    m1 = metrics_v1(Y_TRUE, Y_PRED)
    m2 = metrics_v2(Y_TRUE, Y_PRED)
    match = (m1.precision == m2.precision and m1.recall == m2.recall
             and m1.tp == m2.tp and m1.fn == m2.fn
             and m1.fp == m2.fp and m1.tn == m2.tn)
    print(f"  v1 == v2 on fixture: {match}")
    print()
    print("Simulation: Python built-ins only. No model, external service or GPU.")
