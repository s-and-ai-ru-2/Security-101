# R34-T034: security-scenario rubric — invariant and state trace

Linked lesson: [5.3 End of module quiz.md](../../5.3%20End%20of%20module%20quiz.md) · Issue #29

> **Simulation:** all scenarios and services here are fictional and run locally. No model download, paid provider, GPU, cloud service or physical device is needed.

## How this illustrates the lesson
Module 5 (application security) quiz answers are modelled as three fictional scenarios (SQL injection, XSS, vulnerable dependency) with asset, threat, control and residual-risk fields and checked with a structural rubric.

## Where the simplification stops
The rubric only checks structure and a small threat→control list; it does not test real applications or judge the written reasoning, which stays with a human reviewer.

## Contribution focus
The checker records its state after each step (`fields` → `relation` → `verdict`); `invariant_holds` re-derives the final status from the recorded state and the tests show tampering with either the trace or the final status is detected.

## Run it (from the repository root, Python 3 standard library only)
```bash
python3 applied-labs/r34-t034/example.py
python3 -m unittest discover -s ./applied-labs/r34-t034 -p "test_*.py"
python3 applied-labs/r34-t034/run_checks.py   # fresh-process run + evidence in work/R34-T034/
```

`run_checks.py` runs the example and the test suite in fresh processes, then re-runs the suite with `R34_DELIBERATE_WRONG=1`, which injects a deliberately wrong expected result; that run must fail with a non-zero exit. Evidence (inputs, expected vs actual output, test logs, tool versions) is written to `work/R34-T034/`.

## Result
`Ran 7 tests in 0.001s` — tests exit `0`; deliberate-wrong run exit `1` (fails as intended).
