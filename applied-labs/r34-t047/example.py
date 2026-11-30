"""Security-scenario rubric checker (a simulation, no real systems involved).

It only checks STRUCTURE. A human still judges whether the explanation is good.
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


# Three made-up scenarios
SCENARIOS = {
    "complete_scenario": {
        "asset": "customer database",
        "threat": "SQL injection",
        "control": "parameterized queries",
        "residual_risk": "misconfigured permissions could still expose some records",
    },
    "missing_asset": {
        "asset": "",
        "threat": "cross-site scripting",
        "control": "output encoding",
        "residual_risk": "old browsers may ignore the policy",
    },
    "unrelated_control": {
        "asset": "login page",
        "threat": "credential stuffing",
        "control": "output encoding",
        "residual_risk": "stolen passwords may still work on other sites",
    },
}


if __name__ == "__main__":
    for name, scenario in SCENARIOS.items():
        status, reason = check_scenario(scenario)
        print(f"{name} -> {status}: {reason}")

    # Failure and recovery
    try:
        check_scenario(None)
    except ScenarioError as error:
        print(f"invalid input (None) -> ERROR: {error}")
    status, reason = check_scenario(SCENARIOS["complete_scenario"])
    print(f"recovery with next valid input -> {status}: {reason}")
