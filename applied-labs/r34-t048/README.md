# R34-T048: Security-scenario rubric (scenario assessment)

Related lesson: [3.4 End of module quiz](../../3.4%20End%20of%20module%20quiz.md)

## What this shows
Each fictional scenario is written as four fields: asset, threat, control and
residual risk. A small checker verifies only the **structure** of a scenario:

- PASS: all four fields are present and the control fits the named threat.
- FAIL: a field is missing or blank (for example, no asset).
- REVIEW: the control is not recognised as related to the named threat, so a
  human must look at it.

Human review still judges the quality of the explanation. The checker never
decides whether an answer is good, only whether it is complete and consistent.

## The three applied questions
Each question has an expected answer, a rationale and an executable check that
runs the real checker to get the actual answer.

1. Predict an output (Q1): a complete scenario with threat "Credential
   Stuffing" and control "Rate Limiting". Expected answer: PASS.
2. Diagnose a failure (Q2): a scenario whose asset is only spaces. Expected
   answer: FAIL: missing or empty field(s): asset.
3. Choose a boundary policy (Q3): a control that is not in the lookup table
   for the named threat. Expected policy: REVIEW, because the table is tiny
   and a human should decide.

## Files
- example.py: the checker, three fictional scenarios, and the three questions
  with their answers, rationales and checks.
- test_example.py: tests for the quiz structure, each answer, grading, the
  rubric rules and invalid input.

## How to run
Only the Python 3 standard library is needed.

    python3 applied-labs/r34-t048/example.py
    python3 -m unittest discover -s ./applied-labs/r34-t048 -p "test_*.py"

## Expected output of example.py
    Q1 (predict an output): expected 'PASS', actual 'PASS' -> MATCH
        Rationale: All four fields are filled in and 'rate limiting' is listed as a control for 'credential stuffing'.
    Q2 (diagnose a failure): expected 'FAIL: missing or empty field(s): asset', actual 'FAIL: missing or empty field(s): asset' -> MATCH
        Rationale: The asset field is only spaces, so it counts as empty and is reported as missing.
    Q3 (choose a boundary policy): expected 'REVIEW', actual 'REVIEW' -> MATCH
        Rationale: The lookup table is tiny, so an unlisted control is not proof of a mistake; a human should decide.

## Limitations (this is a SIMULATION)
- All scenarios are fictional; no real systems, data or services are involved.
- The threat-to-control lookup is a tiny made-up table, not a complete or
  authoritative security reference.
- The checker cannot judge whether a control is actually effective.
- It makes no claim about real products, cloud services or hardware.
