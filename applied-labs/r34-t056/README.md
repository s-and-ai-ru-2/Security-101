# Applied Lab R34-T056 — Classification evaluation: refactor the teaching example

**Lesson:** 7.1 Data security key concepts · Module 7: Data Security  
**Task:** R34-T056 · Refactor the teaching example  
**Student:** Aditya Sharma (2601010012)

---

## What this lab does

This lab computes a **confusion matrix, precision and recall** for a binary
classifier using fixed predicted and true labels. It connects to the lesson
by showing how a data-classification model (like a DLP classifier that labels
files as "confidential" vs "public") can be evaluated structurally — measuring
not just accuracy, but the trade-off between false positives and false negatives.

The zero-denominator policy is **explicit and documented**:
- `precision = 0.0` when `TP + FP == 0` (no positive predictions made).
- `recall    = 0.0` when `TP + FN == 0` (no actual positives in the dataset).

---

## Contract

**Fixture:**

```
y_true = [1, 1, 0, 0]
y_pred = [1, 0, 1, 0]
```

| Metric | Value |
|---|---|
| TP | 1 |
| FN | 1 |
| FP | 1 |
| TN | 1 |
| Precision | 0.5 |
| Recall | 0.5 |

**Zero-denominator case** (`y_pred = [0,0,0,0]`): `precision = 0.0`

---

## Refactor: extracted responsibility (contribution focus)

### Version 1 — Baseline (monolithic)

`metrics_v1()` contains **inline denominator guards** in every caller:

```python
precision = cm.tp / (cm.tp + cm.fp) if (cm.tp + cm.fp) > 0 else 0.0
recall    = cm.tp / (cm.tp + cm.fn) if (cm.tp + cm.fn) > 0 else 0.0
```

The zero-division concern is duplicated every time a metric is computed.

### Version 2 — Refactored (extracted `_safe_divide`)

`_safe_divide(numerator, denominator, zero_value=0.0)` owns the entire
zero-denominator policy. `metrics_v2()` delegates all division to it:

```python
precision = _safe_divide(cm.tp, cm.tp + cm.fp)
recall    = _safe_divide(cm.tp, cm.tp + cm.fn)
```

No inline guards remain. The responsibility has a name, lives in one place,
and is independently testable.

### Equivalence proof

`test_example.TestRefactorEquivalence` asserts that `confusion_matrix_v1`/`v2`
and `metrics_v1`/`v2` return identical values on the fixture and six additional
boundary cases. The public aliases `confusion_matrix` and `metrics` resolve to
the v2 functions.

---

## How to run

**Prerequisites:** Python 3 standard library. No `pip install`, model download,
GPU or external service required.

```bash
# From the repository root:

# Run the tests
python3 -m unittest discover -s ./applied-labs/r34-t056 -p "test_*.py" -v

# Run the CLI example
python3 applied-labs/r34-t056/example.py
```

### Expected test output

```
Ran 36 tests in 0.001s
OK
```

The test runner exits non-zero if any assertion fails.

### Expected CLI output

```
  y_true = [1, 1, 0, 0]
  y_pred = [1, 0, 1, 0]

  Confusion matrix:  TP=1  FN=1  FP=1  TN=1
  Precision:         0.500
  Recall:            0.500

  Zero-denominator policy (y_pred all-zero):
    y_pred = [0, 0, 0, 0]
    TP+FP  = 0  → precision = 0.000  (documented: 0.0)

  v1 == v2 on fixture: True
```

---

## Simulation / mock disclosure

All computation uses Python built-ins only (`+`, `/`, `zip`, `NamedTuple`).
No model, external API, paid provider, GPU or physical device is involved.
Results describe the fixture only; no claim is made about any real classifier,
cloud service, or trained-model performance.

---

## Scope and limitations

- Binary classification only (positive class = 1, negative class = 0).
- Precision and recall are computed with the zero-to-zero policy above;
  other conventions (e.g. returning `NaN`) are not implemented.
- Multi-class metrics (macro/micro F1, ROC-AUC) are out of scope.
- Human judgement is needed to decide which metric matters for a real DLP
  deployment (e.g. high recall may matter more than high precision when
  false negatives risk data exposure).

---

## Files

| File | Purpose |
|---|---|
| `example.py` | Confusion matrix + metrics; v1 baseline; v2 refactor with `_safe_divide` |
| `test_example.py` | 36 tests — fixture contract, zero-denominator, equivalence, boundary, validation, sensitivity |
| `README.md` | This file |

Evidence (inputs, expected vs actual, tool versions): `work/R34-T056/run_output.txt`
