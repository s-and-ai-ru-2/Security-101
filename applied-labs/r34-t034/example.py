"""R34-T034 - security-scenario rubric checker (invariant and state trace).

Lesson: "5.3 End of module quiz.md" (Module 5: application security).

The checker runs in three named steps and records the intermediate state after
each one:
  1. fields    - which required fields are missing
  2. relation  - whether the control is related to the named threat
  3. verdict   - the final status
Invariant tested: the final status is fully determined by the recorded state:
  missing fields      -> "fail"
  else unrelated      -> "review"
  else                -> "pass"

SIMULATION: all scenarios are fictional AppSec examples. The checker only
verifies the stated structural rubric; human review judges the explanation.

Run:  python3 example.py
"""

from __future__ import annotations

import json

REQUIRED_FIELDS = ("asset", "threat", "control", "residual_risk")
PASS, FAIL, REVIEW = "pass", "fail", "review"

THREAT_CONTROLS = {
    "sql injection": {"parameterized queries", "input validation", "web application firewall"},
    "cross-site scripting": {"output encoding", "content security policy", "input validation"},
    "vulnerable dependency": {"software composition analysis", "dependency pinning", "patch management"},
}

SCENARIOS = [
    {"id": "S1-complete", "asset": "online shop login form", "threat": "sql injection",
     "control": "parameterized queries",
     "residual_risk": "stored procedures built with string concatenation may remain"},
    {"id": "S2-missing-asset", "asset": "", "threat": "cross-site scripting",
     "control": "output encoding", "residual_risk": "third-party widgets are not covered"},
    {"id": "S3-unrelated-control", "asset": "build pipeline", "threat": "vulnerable dependency",
     "control": "content security policy",
     "residual_risk": "a malicious package could still be installed"},
]


def check_with_trace(scenario: dict) -> tuple[str, list[dict]]:
    """Return (status, trace). ``trace`` holds a snapshot after every step."""
    trace = []

    missing = [f for f in REQUIRED_FIELDS if not str(scenario.get(f, "")).strip()]
    trace.append({"step": "fields", "missing": missing})

    if missing:
        related = None  # not evaluated - nothing to compare against
    else:
        allowed = THREAT_CONTROLS.get(scenario["threat"].strip().lower(), set())
        related = scenario["control"].strip().lower() in allowed
    trace.append({"step": "relation", "missing": missing, "related": related})

    if missing:
        status = FAIL
    elif not related:
        status = REVIEW
    else:
        status = PASS
    trace.append({"step": "verdict", "missing": missing, "related": related, "status": status})
    return status, trace


def invariant_holds(status: str, trace: list[dict]) -> bool:
    """Re-derive the status from the recorded state alone and compare."""
    if [t["step"] for t in trace] != ["fields", "relation", "verdict"]:
        return False
    last = trace[-1]
    derived = FAIL if last["missing"] else (REVIEW if not last["related"] else PASS)
    # state must only ever grow: earlier snapshots are prefixes of the last one
    consistent = all(trace[i]["missing"] == last["missing"] for i in range(3)) and \
        trace[1]["related"] == last["related"]
    return consistent and derived == status == last["status"]


FIXTURE = {"scenarios": SCENARIOS, "threat_controls": THREAT_CONTROLS}


if __name__ == "__main__":
    for s in SCENARIOS:
        status, trace = check_with_trace(s)
        print(json.dumps({"id": s["id"], "status": status, "invariant": invariant_holds(status, trace),
                          "trace": trace}))
