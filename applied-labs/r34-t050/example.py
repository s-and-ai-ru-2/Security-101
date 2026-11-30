"""Runnable concept example: a security-scenario rubric checker (simulation).

Every public input and output is tied to a lesson concept (see FIELD_CONCEPTS
and STATUS_CONCEPTS). The checker verifies STRUCTURE only. A human still
judges whether the explanation is any good.
"""

REQUIRED_FIELDS = ("asset", "threat", "control", "residual_risk")

PASS, FAIL, REVIEW = "PASS", "FAIL", "REVIEW"

# Public INPUTS -> the lesson concept each one represents
FIELD_CONCEPTS = {
    "asset": "what is being protected (scenario evidence must name it)",
    "threat": "what could go wrong for that asset",
    "control": "the measure that reduces the threat (control rationale)",
    "residual_risk": "the risk that remains after the control is applied",
}

# Public OUTPUTS -> what each one means for grading
STATUS_CONCEPTS = {
    PASS: "structure is complete and consistent; a human still judges the explanation",
    FAIL: "required evidence is missing, so the scenario cannot be assessed",
    REVIEW: "structure is complete but the control is not recognised for the threat; a human decides",
}

# Small made-up lookup: which controls are accepted for which threat.
THREAT_CONTROLS = {
    "excessive privileges": {"least privilege", "role-based access control"},
    "session hijacking": {"short-lived sessions", "secure cookies"},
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
        "asset": "admin console",
        "threat": "excessive privileges",
        "control": "least privilege",
        "residual_risk": "a compromised admin account could still change settings",
    },
    "missing_asset": {
        "asset": "",
        "threat": "session hijacking",
        "control": "short-lived sessions",
        "residual_risk": "an attacker may still act inside a short session",
    },
    "unrelated_control": {
        "asset": "customer portal",
        "threat": "credential stuffing",
        "control": "least privilege",
        "residual_risk": "stolen passwords may still work on other sites",
    },
}


if __name__ == "__main__":
    print("Inputs and the lesson concept each one represents:")
    for field in REQUIRED_FIELDS:
        print(f"  {field}: {FIELD_CONCEPTS[field]}")

    print()
    print("Outputs and what each one means:")
    for status in (PASS, FAIL, REVIEW):
        print(f"  {status}: {STATUS_CONCEPTS[status]}")

    print()
    print("Scenario results:")
    for name, scenario in SCENARIOS.items():
        status, reason = check_scenario(scenario)
        print(f"{name} -> {status}: {reason}")
        print(f"  meaning: {STATUS_CONCEPTS[status]}")
