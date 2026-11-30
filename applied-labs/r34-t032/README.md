# R34-T032: capability negotiation — boundary-case lesson extension

Linked lesson: [2.2 IAM zero trust architecture.md](../../2.2%20IAM%20zero%20trust%20architecture.md) · Issue #27

> **Simulation:** all scenarios and services here are fictional and run locally. No model download, paid provider, GPU, cloud service or physical device is needed.

## How this illustrates the lesson
Identity-as-perimeter and least privilege: a session may use only the capabilities that both client and server declare (their intersection), and every call is verified against that set before it is dispatched.

## Where the simplification stops
This is an in-memory model of the idea. It has no real identity provider, tokens, network protocol or policy engine, and capability names are a fixed set of three strings.

## Contribution focus
Boundary cases: smallest valid (`{tools}`×`{tools}`), identical sets, empty intersection, one side empty, and invalid input (unknown name → `ValueError`, list instead of set → `TypeError`). Boundary decision: a call is allowed **iff** its exact (case-sensitive) name is in `client ∩ server`.

## Run it (from the repository root, Python 3 standard library only)
```bash
python3 applied-labs/r34-t032/example.py
python3 -m unittest discover -s ./applied-labs/r34-t032 -p "test_*.py"
python3 applied-labs/r34-t032/run_checks.py   # fresh-process run + evidence in work/R34-T032/
```

`run_checks.py` runs the example and the test suite in fresh processes, then re-runs the suite with `R34_DELIBERATE_WRONG=1`, which injects a deliberately wrong expected result; that run must fail with a non-zero exit. Evidence (inputs, expected vs actual output, test logs, tool versions) is written to `work/R34-T032/`.

## Result
`Ran 7 tests in 0.001s` — tests exit `0`; deliberate-wrong run exit `1` (fails as intended).
