# Applied Lab R34-T059 — Security-scenario rubric checker

**Lesson:** 6.3 End of module quiz · Module 6: Infrastructure Security  
**Task:** R34-T059 · Evaluation experiment  
**Student:** Aditya Sharma (2601010012)

---

## What this lab does

This lab implements a **structural rubric checker** for fictional
infrastructure-security scenarios (container patching, CSPM misconfiguration,
Kubernetes RBAC privilege escalation). It illustrates the key idea from the
lesson — that automated checks can verify *structure* (all required fields
present, control plausibly related to threat), but cannot substitute for human
judgement of explanation quality.

Each scenario is encoded with four fields:

| Field | Meaning |
|---|---|
| `asset` | The resource or value being protected |
| `threat` | The named adversarial action |
| `control` | The countermeasure applied |
| `residual_risk` | Risk remaining after the control |

The checker enforces:
- **Completeness** — all four fields must be non-empty.
- **Internal consistency** — the control must contain a keyword that the
  threat maps to in a local lookup table (`THREAT_CONTROL_KEYWORDS`).

Human review remains necessary for the quality of explanations.

---

## Evaluation experiment

Three keyword-table configurations of increasing size are compared using
**precision**, **recall**, and **F1-score** against a hand-labelled ground-truth
table. The metric measures structural checking correctness, not real-world
threat-modelling accuracy.

| Config | Threat keywords | Total control keywords | Description |
|---|---|---|---|
| S (small) | 4 | 8 | Sparse — covers only the most common threat terms |
| M (medium) | 8 | 32 | Balanced — wider coverage without excessive bloat |
| L (large) | 12 | 72 | Dense — maximum coverage, risk of false positives |

**Observed trade-off:**
- Config S: fewer keywords → may miss valid controls (lower recall on larger sets).
- Config L: more keywords → catches more valid controls, but keyword bloat
  can introduce false positives on ambiguous or multi-threat scenarios.
- Config M: balances precision and recall; best practical starting point.

All three configs score F1=1.0 on this 3-scenario fixture because the
fixture is intentionally unambiguous. The trade-off becomes measurable
with a larger, noisier scenario set — this is a documented limitation.

---

## Fixture scenarios

| ID | Name | Expected result |
|---|---|---|
| S1 | Unpatched container image | PASS — complete and consistent |
| S2 | Missing asset field | FAIL — `complete=False` |
| S3 | Unrelated control (all-hands meeting vs RBAC escalation) | REVIEW — `consistent=False` |

---

## How to run

**Prerequisites:** Python 3 standard library. No model download, paid provider,
GPU or external service required. All behaviour is simulated with local fixtures.

```bash
# From the repository root:

# Run the tests
python3 -m unittest discover -s ./applied-labs/r34-t059 -p "test_*.py" -v

# Run the CLI example (shows all three configs and scenario detail)
python3 applied-labs/r34-t059/example.py
```

### Expected test output

```
Ran 26 tests in 0.001s
OK
```

The test runner exits non-zero if any assertion fails.

### Expected CLI output

```
Config   Keywords   P       R       F1      TP   FP   FN   TN
---------------------------------------------------------------
  S      8          1.000   1.000   1.000   2    0    0    1
  M      32         1.000   1.000   1.000   2    0    0    1
  L      72         1.000   1.000   1.000   2    0    0    1
```

---

## Simulation / mock disclosure

Threat-to-control relevance is determined entirely by `CONFIGS`, a plain Python
dict in `example.py`. This is a deliberate simplification. A production grading
tool would use richer NLP or a classifier. No claim is made about real hardware,
cloud-service behaviour or trained-model performance.

---

## Files

| File | Purpose |
|---|---|
| `example.py` | Rubric checker and evaluation experiment (configs S, M, L) |
| `test_example.py` | 26 tests — normal, boundary, failure, experiment |
| `README.md` | This file |

Evidence (inputs, expected vs actual, tool versions): `work/R34-T059/run_output.txt`
