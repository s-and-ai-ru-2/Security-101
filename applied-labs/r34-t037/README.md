# Applied Lab R34-T037: Local Risk-Management Rubric Checker

This local lab extends [1.3 Understanding risk management.md](../../1.3%20Understanding%20risk%20management.md) with three fictional scenarios encoded as `asset`, `threat`, `control`, and `residual_risk` fields, plus a deterministic structural rubric checker.

> **Simulation Notice:** `example.py` is a **deterministic local simulation** backed by `fixtures.json` and a static Python threat-control mapping. Human reviewers still judge the residual-risk explanation; this tool makes no claim about real hardware, cloud services, or trained AI models.

## Rubric Contract

- Complete scenario with a control mapped to the named threat → `"pass"`
- Scenario missing a required field (e.g., empty/missing `asset`) → `"fail"` (isolated with an explicit error explanation so subsequent valid scenarios recover cleanly)
- Complete scenario whose `control` is unrelated to the named `threat` → `"review"` (flagged for human review)

## Prerequisite Tools

- `python3` (Python 3.9+ standard library only; zero external dependencies)

## Exact Invocation

From the repository root:

```bash
python3 ./applied-labs/r34-t037/example.py
```

Run in strict mode (exits non-zero when any scenario fails):

```bash
python3 ./applied-labs/r34-t037/example.py --strict
```

## Regression Test Invocation

```bash
python3 -m unittest discover -s ./applied-labs/r34-t037 -p "test_*.py"
```
