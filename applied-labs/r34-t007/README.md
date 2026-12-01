# R34-T007: Common cybersecurity threats

## Purpose
This local, fictional example demonstrates the relationship between a cybersecurity threat, affected asset, control and residual risk.

The checker validates required fields and uses a small local keyword mapping to flag potentially unrelated controls. Human review is required to judge explanations and control rationale.

## Run

From the repository root:

    python3 ./applied-labs/r34-t007/example.py

Run tests:

    python3 -m unittest discover -s ./applied-labs/r34-t007 -p "test_*.py"

## Fictional scenarios and expected output

1. Fake password reset: phishing targeting an employee email account, protected by multi-factor authentication. Expected: PASS.
2. Unprotected customer records: ransomware scenario with a missing asset. Expected: FAIL.
3. Unsafe database input: SQL injection scenario with security awareness training as the control. Expected: REVIEW.

Expected output:

    Fake password reset: PASS
    Unprotected customer records: FAIL
    Unsafe database input: REVIEW

## Limitations

These are local mock fixtures. No real network, cloud service, hardware, scanner, credentials or trained model is used. The keyword mapping is illustrative, not a security standard. The checker does not prove that controls are deployed or effective. Human review must assess the scenario explanations.
