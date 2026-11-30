"""R34-T031 - security-scenario rubric checker (compare two approaches).

Lesson: "1.7 End of module quiz.md" (Module 1: basic security concepts).

SIMULATION: every scenario below is fictional. The checker only verifies the
stated *structural* rubric (are the fields present, does the control address the
named threat). It does not judge whether the written explanation is good - that
remains a human reviewer's job.

Two approaches are compared on identical inputs:
  * ``check_scenario``      - the direct rule-based implementation.
  * ``EXPECTED_RESULTS``    - an explicit, hand-written expected-result table that
                              is maintained independently of the code.

Run:  python3 example.py
"""

from __future__ import annotations

import json

REQUIRED_FIELDS = ("asset", "threat", "control", "residual_risk")

# Which controls are considered relevant for each threat (Module 1 vocabulary).
THREAT_CONTROLS = {
    "phishing": {"security awareness training", "email filtering", "multi-factor authentication"},
    "ransomware": {"offline backups", "patch management", "endpoint protection"},
    "data leak": {"encryption", "access control", "data loss prevention"},
}

PASS, FAIL, REVIEW = "pass", "fail", "review"

# Three fictional scenarios tied to the Module 1 quiz topics.
SCENARIOS = [
    {
        "id": "S1-complete",
        "asset": "finance team mailboxes",
        "threat": "phishing",
        "control": "multi-factor authentication",
        "residual_risk": "a user may still approve a fraudulent MFA prompt",
    },
    {
        "id": "S2-missing-asset",
        "asset": "",
        "threat": "ransomware",
        "control": "offline backups",
        "residual_risk": "restore may take a full working day",
    },
    {
        "id": "S3-unrelated-control",
        "asset": "customer database",
        "threat": "data leak",
        "control": "security awareness training",
        "residual_risk": "an insider could still export records",
    },
]


def check_scenario(scenario: dict) -> dict:
    """Direct implementation: apply the structural rubric to one scenario."""
    missing = [f for f in REQUIRED_FIELDS if not str(scenario.get(f, "")).strip()]
    if missing:
        return {"id": scenario.get("id"), "status": FAIL, "reasons": [f"missing {f}" for f in missing]}

    threat = scenario["threat"].strip().lower()
    control = scenario["control"].strip().lower()
    allowed = THREAT_CONTROLS.get(threat)
    if allowed is None:
        return {"id": scenario.get("id"), "status": REVIEW, "reasons": [f"unknown threat '{threat}'"]}
    if control not in allowed:
        return {
            "id": scenario.get("id"),
            "status": REVIEW,
            "reasons": [f"control '{control}' is not related to threat '{threat}'"],
        }
    return {"id": scenario.get("id"), "status": PASS, "reasons": []}


# Independent approach: an explicit expected-result table written by hand.
EXPECTED_RESULTS = {
    "S1-complete": PASS,
    "S2-missing-asset": FAIL,
    "S3-unrelated-control": REVIEW,
}


def compare(scenarios=SCENARIOS, expected=EXPECTED_RESULTS) -> list[dict]:
    """Run both approaches on identical inputs and report agreement per row."""
    rows = []
    for s in scenarios:
        actual = check_scenario(s)["status"]
        rows.append({"id": s["id"], "expected": expected[s["id"]], "actual": actual,
                     "agree": expected[s["id"]] == actual})
    return rows


# Inputs recorded as evidence by run_checks.py.
FIXTURE = {"scenarios": SCENARIOS, "expected_results": EXPECTED_RESULTS, "threat_controls": THREAT_CONTROLS}


if __name__ == "__main__":
    for row in compare():
        print(json.dumps(row))
