# R34-T031: security-scenario rubric — compare two approaches

Linked lesson: [1.7 End of module quiz.md](../../1.7%20End%20of%20module%20quiz.md) · Issue #26

> **Simulation:** all scenarios and services here are fictional and run locally. No model download, paid provider, GPU, cloud service or physical device is needed.

## How this illustrates the lesson
Module 1's quiz checks whether a learner can connect an asset, a threat, a control and the risk that remains. The example encodes three fictional quiz-style answers in exactly those four fields and checks them with a rubric, then compares the rule-based checker with an independently written expected-result table on the same inputs.

## Where the simplification stops
The rubric is structural only: it confirms fields are present and that the control appears in a small threat→control list. It cannot tell whether an explanation is correct or well argued — that stays with a human reviewer — and the threat→control list is deliberately tiny.

## Contribution focus
Compare two approaches: `check_scenario` (direct implementation) vs `EXPECTED_RESULTS` (explicit hand-written table), using identical inputs; every row must agree.

## Run it (from the repository root, Python 3 standard library only)
```bash
python3 applied-labs/r34-t031/example.py
python3 -m unittest discover -s ./applied-labs/r34-t031 -p "test_*.py"
python3 applied-labs/r34-t031/run_checks.py   # fresh-process run + evidence in work/R34-T031/
```

`run_checks.py` runs the example and the test suite in fresh processes, then re-runs the suite with `R34_DELIBERATE_WRONG=1`, which injects a deliberately wrong expected result; that run must fail with a non-zero exit. Evidence (inputs, expected vs actual output, test logs, tool versions) is written to `work/R34-T031/`.

## Result
`Ran 7 tests in 0.001s` — tests exit `0`; deliberate-wrong run exit `1` (fails as intended).
