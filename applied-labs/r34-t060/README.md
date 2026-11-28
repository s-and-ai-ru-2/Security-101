# Applied Lab R34-T060 — Security-scenario rubric checker

**Lesson:** 3.4 End of module quiz · Module 3: Networking Security  
**Task:** R34-T060 · Compare two approaches  
**Student:** Aditya Sharma (2601010012)

---

## What this lab does

This lab implements a **structural rubric checker** for fictional networking-security
scenarios. It illustrates the key idea from the lesson — that automated checks can
verify *structure* (all required fields present, control plausibly related to threat),
but *cannot* substitute for human judgement of explanation quality.

Three scenarios are encoded with four fields each:

| Field | Meaning |
|---|---|
| `asset` | The resource or value being protected |
| `threat` | The named adversarial action |
| `control` | The countermeasure applied |
| `residual_risk` | Risk remaining after the control |

The checker enforces:
- **Completeness** — all four fields must be non-empty.
- **Internal consistency** — the control must contain a keyword that the threat
  maps to in a local lookup table (see `THREAT_CONTROL_KEYWORDS` in `example.py`).

Human review remains necessary for the quality of explanations; the checker only
verifies the stated structural rubric.

---

## Comparison of two approaches

### Approach A — Direct implementation (`check_scenario`)

Calls helper functions that inspect the scenario dict field-by-field.
Can handle novel, unseen scenarios — it derives its result at runtime.

### Approach B — Expected-result table (`check_scenario_via_table`)

Looks up a pre-computed `{scenario_id: expected_outcome}` dict.
Identical inputs; identical outputs on the three fixture scenarios.
**Limitation:** cannot handle a scenario whose ID is not already in the table.

The test suite (`test_example.py::TestApproachComparison`) asserts that both
approaches return the same `complete` and `consistent` values for every fixture,
using identical inputs.

---

## Fixture scenarios

| ID | Name | Expected result |
|---|---|---|
| S1 | Port-scan reconnaissance | PASS — complete and consistent |
| S2 | Missing asset | FAIL — `complete=False` |
| S3 | Unrelated control | REVIEW — `consistent=False` |

---

## How to run

**Prerequisites:** Python 3 standard library. No model download, paid provider,
GPU or external service is required. All behaviour is simulated with local fixtures.

```bash
# From the repository root:

# Run the tests
python3 -m unittest discover -s ./applied-labs/r34-t060 -p "test_*.py" -v

# Run the CLI example (shows both approaches side-by-side)
python3 applied-labs/r34-t060/example.py
```

### Expected test output

```
Ran 17 tests in 0.000s
OK
```

The test runner exits non-zero if any assertion fails.

### Expected CLI output

```
============================================================
Approach A — Direct implementation
============================================================
  [PASS] S1: complete=True, consistent=True
  [FAIL/REVIEW] S2: complete=False, consistent=True
         ⚠  Missing required field: 'asset'
  [FAIL/REVIEW] S3: complete=True, consistent=False
         ⚠  Control 'Annual fire-drill evacuation procedure' is not related to
            threat 'Credential stuffing attack over HTTP login endpoint' — flagged for review
============================================================
Approach B — Expected-result table
============================================================
  [PASS] S1: complete=True, consistent=True
  [FAIL/REVIEW] S2: complete=False, consistent=True
  [FAIL/REVIEW] S3: complete=True, consistent=False

Both approaches use identical inputs (SCENARIOS fixture).
Simulation: relevance is checked by a local keyword table, not an AI model.
```

---

## Simulation / mock disclosure

Threat-to-control relevance is determined entirely by `THREAT_CONTROL_KEYWORDS`,
a plain Python dict in `example.py`. This is a deliberate simplification.
A production grading tool would use richer NLP or a classifier.
No claim is made about real hardware, cloud-service behaviour or trained-model performance.

---

## Files

| File | Purpose |
|---|---|
| `example.py` | Rubric checker — Approach A (direct) and Approach B (table) |
| `test_example.py` | Test suite — normal, boundary and failure scenarios |
| `README.md` | This file |

Evidence (inputs, expected vs actual, tool versions): `work/R34-T060/run_output.txt`
