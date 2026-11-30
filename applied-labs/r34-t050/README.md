# R34-T050: Security-scenario rubric (runnable concept example)

Related lesson: [2.4 End of module quiz](../../2.4%20End%20of%20module%20quiz.md)

## What this shows
Each fictional scenario is written as four fields: asset, threat, control and
residual risk. A small checker verifies only the **structure** of a scenario:

- PASS: all four fields are present and the control fits the named threat.
- FAIL: a field is missing or blank (for example, no asset).
- REVIEW: the control is not recognised as related to the named threat, so a
  human must look at it.

Human review still judges the quality of the explanation. The checker never
decides whether an answer is good, only whether it is complete and consistent.

## How each input and output connects to the lesson concept
Inputs:

| Input         | Lesson concept                                              |
|---------------|-------------------------------------------------------------|
| asset         | what is being protected (scenario evidence must name it)    |
| threat        | what could go wrong for that asset                          |
| control       | the measure that reduces the threat (control rationale)     |
| residual_risk | the risk that remains after the control is applied          |

Outputs:

| Output | Meaning                                                                          |
|--------|----------------------------------------------------------------------------------|
| PASS   | structure is complete and consistent; a human still judges the explanation       |
| FAIL   | required evidence is missing, so the scenario cannot be assessed                 |
| REVIEW | structure is complete but the control is not recognised for the threat; a human decides |

These descriptions live in FIELD_CONCEPTS and STATUS_CONCEPTS in example.py,
and the tests check that every input and output has one.

## The three fictional scenarios
1. complete_scenario: admin console, excessive privileges, least privilege.
   Result: PASS.
2. missing_asset: no asset given. Result: FAIL.
3. unrelated_control: credential stuffing handled with least privilege, which
   is not in the lookup table for that threat. Result: REVIEW.

## Limit of automated grading
The checker looks at structure only. A scenario with a poor explanation (for
example, a residual risk of "blah blah") still passes, and a test shows this.
That is why a human reviewer judges the explanation.

## Files
- example.py: the checker, the lookup table, the concept descriptions and the
  three scenarios.
- test_example.py: tests for the three rules, boundary cases, invalid input,
  the structure-only limit and the concept descriptions.

## How to run
Only the Python 3 standard library is needed.

    python3 applied-labs/r34-t050/example.py
    python3 -m unittest discover -s ./applied-labs/r34-t050 -p "test_*.py"

## Expected output of example.py
    Inputs and the lesson concept each one represents:
      asset: what is being protected (scenario evidence must name it)
      threat: what could go wrong for that asset
      control: the measure that reduces the threat (control rationale)
      residual_risk: the risk that remains after the control is applied

    Outputs and what each one means:
      PASS: structure is complete and consistent; a human still judges the explanation
      FAIL: required evidence is missing, so the scenario cannot be assessed
      REVIEW: structure is complete but the control is not recognised for the threat; a human decides

    Scenario results:
    complete_scenario -> PASS: all fields present and control matches the threat
      meaning: structure is complete and consistent; a human still judges the explanation
    missing_asset -> FAIL: missing or empty field(s): asset
      meaning: required evidence is missing, so the scenario cannot be assessed
    unrelated_control -> REVIEW: control not recognised as related to the named threat; human review needed
      meaning: structure is complete but the control is not recognised for the threat; a human decides

## Limitations (this is a SIMULATION)
- All scenarios are fictional; no real systems, data or services are involved.
- The threat-to-control lookup is a tiny made-up table, not a complete or
  authoritative security reference.
- The checker cannot judge whether a control is actually effective.
- It makes no claim about real products, cloud services or hardware.
