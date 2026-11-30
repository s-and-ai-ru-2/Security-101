# R34-T033: security-scenario rubric — offline service adapter

Linked lesson: [1.4 Security practices and documentation.md](../../1.4%20Security%20practices%20and%20documentation.md) · Issue #28

> **Simulation:** all scenarios and services here are fictional and run locally. No model download, paid provider, GPU, cloud service or physical device is needed.

## How this illustrates the lesson
Lesson 1.4 explains that policies and standards define which controls are expected. The example looks up approved controls from a (fictional) standards register through a callable interface and uses it to check three fictional scenarios for asset, threat, control and residual-risk fields.

## Where the simplification stops
The register is a deterministic in-memory adapter (`LocalControlCatalog`). It does **not** establish real-service behaviour: authentication, network errors/timeouts, rate limits, pagination, how fresh the policy data is, or the real register's control names. The checker verifies structure only; humans judge the explanation.

## Contribution focus
The external dependency sits behind the `ControlCatalog` callable interface; `LocalControlCatalog` is the deterministic local adapter, and any callable (e.g. a test stub) can replace it.

## Run it (from the repository root, Python 3 standard library only)
```bash
python3 applied-labs/r34-t033/example.py
python3 -m unittest discover -s ./applied-labs/r34-t033 -p "test_*.py"
python3 applied-labs/r34-t033/run_checks.py   # fresh-process run + evidence in work/R34-T033/
```

`run_checks.py` runs the example and the test suite in fresh processes, then re-runs the suite with `R34_DELIBERATE_WRONG=1`, which injects a deliberately wrong expected result; that run must fail with a non-zero exit. Evidence (inputs, expected vs actual output, test logs, tool versions) is written to `work/R34-T033/`.

## Result
`Ran 8 tests in 0.001s` — tests exit `0`; deliberate-wrong run exit `1` (fails as intended).
