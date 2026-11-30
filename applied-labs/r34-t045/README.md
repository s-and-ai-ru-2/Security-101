# R34-T045: Infrastructure security scenario rubric

## Purpose

This offline example checks fictional infrastructure-security scenarios against a small structural rubric.

Each scenario must contain:
- `asset`: the infrastructure asset at risk
- `threat`: the named threat
- `control`: the proposed security control
- `residual_risk`: the risk remaining after the control

The checker rejects missing or empty fields. A deterministic local adapter checks a small set of threat/control keyword relationships. An unrelated control is flagged for human review; it is not automatically treated as a structurally invalid answer.

## Run

From the repository root:

`python3 applied-labs/r34-t045/example.py`

## Fixture and expected output

The three fictional fixtures are defined in `example.py`:
1. Unpatched application server: complete scenario, expected PASS.
2. Exposed cloud storage: missing asset, expected FAIL.
3. Vulnerable container package: unrelated employee-training control, expected REVIEW.

Expected output:

```text
Unpatched application server: PASS
Exposed cloud storage: FAIL
  Error: Missing or empty field: asset
Vulnerable container package: REVIEW
  Review: Control may not address the named threat.