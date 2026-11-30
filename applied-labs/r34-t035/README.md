# R34-T035: capability negotiation — refactor the teaching example

Linked lesson: [4.2 SecOps zero trust architecture.md](../../4.2%20SecOps%20zero%20trust%20architecture.md) · Issue #30

> **Simulation:** all scenarios and services here are fictional and run locally. No model download, paid provider, GPU, cloud service or physical device is needed.

## How this illustrates the lesson
SecOps zero trust: every request is checked against what was negotiated (client ∩ server capabilities) before it runs, and every allow/deny decision is recorded so it can be centrally logged and reviewed.

## Where the simplification stops
In-memory only. The audit log is a Python list, not a SIEM or log pipeline, and there is no real network protocol or server.

## Contribution focus
A correct `BaselineSession` first; then one named responsibility — the gate decision plus its audit record — is extracted into `CapabilityGate` (`RefactoredSession`). Tests prove before/after equivalence on every fixture case (negotiated set, outcomes, dispatched calls and audit log).

## Run it (from the repository root, Python 3 standard library only)
```bash
python3 applied-labs/r34-t035/example.py
python3 -m unittest discover -s ./applied-labs/r34-t035 -p "test_*.py"
python3 applied-labs/r34-t035/run_checks.py   # fresh-process run + evidence in work/R34-T035/
```

`run_checks.py` runs the example and the test suite in fresh processes, then re-runs the suite with `R34_DELIBERATE_WRONG=1`, which injects a deliberately wrong expected result; that run must fail with a non-zero exit. Evidence (inputs, expected vs actual output, test logs, tool versions) is written to `work/R34-T035/`.

## Result
`Ran 5 tests in 0.001s` — tests exit `0`; deliberate-wrong run exit `1` (fails as intended).
