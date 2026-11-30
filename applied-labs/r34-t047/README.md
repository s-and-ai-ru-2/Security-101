# R34-T047: Security-scenario rubric checker (failure and recovery example)

Related lesson: [5.1 AppSec key concepts](../../5.1%20AppSec%20key%20concepts.md)

## What this shows
Each fictional scenario is written as four fields: asset, threat, control and
residual risk. A small checker verifies only the **structure** of a scenario:

- PASS: all four fields are present and the control fits the named threat.
- FAIL: a field is missing or blank (for example, no asset).
- REVIEW: the control is not recognised as related to the named threat, so a
  human must look at it.

Human review still judges the quality of the explanation. The checker never
decides whether an answer is good, only whether it is complete and consistent.

## Failure and recovery
Input that is not a scenario at all (for example None) raises a ScenarioError
with a clear message listing the required fields. The next valid scenario is
then checked normally, showing the checker recovers from bad input.

## Files
- example.py: the checker, a small threat-to-control lookup, and three
  made-up scenarios.
- test_example.py: normal, failure, review, boundary, invalid-input and
  recovery tests.

## How to run
Only the Python 3 standard library is needed.

    python3 applied-labs/r34-t047/example.py
    python3 -m unittest discover -s ./applied-labs/r34-t047 -p "test_*.py"

## Expected output of example.py
    complete_scenario -> PASS: all fields present and control matches the threat
    missing_asset -> FAIL: missing or empty field(s): asset
    unrelated_control -> REVIEW: control not recognised as related to the named threat; human review needed
    invalid input (None) -> ERROR: scenario must be a dict with fields: asset, threat, control, residual_risk
    recovery with next valid input -> PASS: all fields present and control matches the threat

## Limitations (this is a SIMULATION)
- All scenarios are fictional; no real systems, data or services are involved.
- The threat-to-control lookup is a tiny made-up table, not a complete or
  authoritative security reference.
- The checker cannot judge whether a control is actually effective.
- It makes no claim about real products, cloud services or hardware.
