"""Applied quiz questions about a security-scenario rubric checker (simulation).

The checker verifies STRUCTURE only. A human still judges the explanation.
Each quiz question has an expected answer, a rationale and an executable
check that computes the real answer by running the checker.
"""

REQUIRED_FIELDS = ("asset", "threat", "control", "residual_risk")

PASS, FAIL, REVIEW = "PASS", "FAIL", "REVIEW"

# Small made-up lookup: which controls are accepted for which threat.
THREAT_CONTROLS = {
    "sql injection": {"parameterized queries", "input validation"},
    "cross-site scripting": {"output encoding", "content security policy"},
    "credential stuffing": {"multi-factor authentication", "rate limiting"},
}


class ScenarioError(ValueError):
    """Raised when the input is not a scenario at all (invalid input)."""


def check_scenario(scenario):
    """Return (status, reason) for one scenario."""
    if not isinstance(scenario, dict):
        raise ScenarioError(
            "scenario must be a dict with fields: " + ", ".join(REQUIRED_FIELDS)
        )

    missing = []
    for field in REQUIRED_FIELDS:
        value = scenario.get(field)
        if not isinstance(value, str) or not value.strip():
            missing.append(field)
    if missing:
        return FAIL, "missing or empty field(s): " + ", ".join(missing)

    threat = scenario["threat"].strip().lower()
    control = scenario["control"].strip().lower()
    allowed = THREAT_CONTROLS.get(threat)
    if allowed is None or control not in allowed:
        return REVIEW, (
            "control not recognised as related to the named threat; "
            "human review needed"
        )

    return PASS, "all fields present and control matches the threat"


# ---------- Three fictional scenarios, one per quiz question ----------
Q1_SCENARIO = {
    "asset": "payment API",
    "threat": "Credential Stuffing",
    "control": "Rate Limiting",
    "residual_risk": "attackers may slow their attempts to stay under the limit",
}

Q2_SCENARIO = {
    "asset": "   ",
    "threat": "SQL injection",
    "control": "parameterized queries",
    "residual_risk": "misconfigured permissions could still expose some records",
}

Q3_SCENARIO = {
    "asset": "login page",
    "threat": "credential stuffing",
    "control": "output encoding",
    "residual_risk": "stolen passwords may still work on other sites",
}


# ---------- Executable checks: they run the checker to get the real answer ----------
def _q1_check():
    return check_scenario(Q1_SCENARIO)[0]


def _q2_check():
    status, reason = check_scenario(Q2_SCENARIO)
    return f"{status}: {reason}"


def _q3_check():
    return check_scenario(Q3_SCENARIO)[0]


QUESTIONS = [
    {
        "id": "Q1",
        "kind": "predict an output",
        "prompt": (
            "A scenario has asset 'payment API', threat 'Credential Stuffing', "
            "control 'Rate Limiting' and a filled-in residual risk. "
            "What status does check_scenario return?"
        ),
        "answer": "PASS",
        "rationale": (
            "All four fields are filled in and 'rate limiting' is listed as a "
            "control for 'credential stuffing'."
        ),
        "check": _q1_check,
    },
    {
        "id": "Q2",
        "kind": "diagnose a failure",
        "prompt": (
            "A scenario has asset '   ' (only spaces), threat 'SQL injection', "
            "control 'parameterized queries' and a filled-in residual risk. "
            "It does not pass. What status and reason does check_scenario return?"
        ),
        "answer": "FAIL: missing or empty field(s): asset",
        "rationale": (
            "The asset field is only spaces, so it counts as empty and is "
            "reported as missing."
        ),
        "check": _q2_check,
    },
    {
        "id": "Q3",
        "kind": "choose a boundary policy",
        "prompt": (
            "A scenario names the threat 'credential stuffing' but the control "
            "'output encoding', which is not in the lookup table for that "
            "threat. Which policy should the checker use: PASS, FAIL or REVIEW?"
        ),
        "answer": "REVIEW",
        "rationale": (
            "The lookup table is tiny, so an unlisted control is not proof of a "
            "mistake; a human should decide."
        ),
        "check": _q3_check,
    },
]


def grade(question, given):
    """True if the given answer matches the expected answer (ignores case/spaces at the ends)."""
    return str(given).strip().lower() == question["answer"].lower()


if __name__ == "__main__":
    for q in QUESTIONS:
        actual = q["check"]()
        verdict = "MATCH" if actual == q["answer"] else "MISMATCH"
        print(f"{q['id']} ({q['kind']}): expected '{q['answer']}', actual '{actual}' -> {verdict}")
        print(f"    Rationale: {q['rationale']}")
