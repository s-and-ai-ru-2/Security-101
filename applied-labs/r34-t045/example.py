"""Structural scenario rubric with an injectable control-relevance adapter."""

REQUIRED_FIELDS = ("asset", "threat", "control", "residual_risk")


def local_relevance_adapter(threat, control):
    """Deterministic mock; not a real vulnerability or cloud-security service."""
    threat = threat.lower()
    control = control.lower()

    if "unpatched" in threat or "known vulnerability" in threat:
        relevant_terms = ("patch", "update", "upgrade", "isolation", "mitigat")
    elif "public access" in threat or "publicly exposed" in threat:
        relevant_terms = ("private", "block public", "access policy", "least privilege")
    elif "container" in threat or "package" in threat:
        relevant_terms = ("scan", "rebuild", "patch", "update", "dependency")
    else:
        # Unknown threat types require human review.
        return None

    return any(term in control for term in relevant_terms)


def check_scenario(scenario, relevance_checker):
    """Check structure and request a relevance assessment through a callable."""
    errors = []
    review_flags = []

    for field in REQUIRED_FIELDS:
        value = scenario.get(field)
        if not isinstance(value, str) or not value.strip():
            errors.append(f"Missing or empty field: {field}")

    if errors:
        return {
            "passed": False,
            "errors": errors,
            "review_flags": review_flags,
        }

    relevance = relevance_checker(scenario["threat"], scenario["control"])

    if relevance is False:
        review_flags.append("Control may not address the named threat.")
    elif relevance is None:
        review_flags.append("Threat type is not covered by the local adapter.")

    return {
        "passed": True,
        "errors": errors,
        "review_flags": review_flags,
    }


SCENARIOS = [
    {
        "name": "Unpatched application server",
        "asset": "Application server hosting customer-facing services",
        "threat": "An attacker exploits an unpatched known vulnerability",
        "control": "Apply the vendor patch, then verify the installed version",
        "residual_risk": "A newly discovered vulnerability may still affect the server",
    },
    {
        "name": "Exposed cloud storage",
        "asset": "",
        "threat": "Customer records are exposed through public access",
        "control": "Block public access and enforce a private access policy",
        "residual_risk": "A compromised authorized account may still access records",
    },
    {
        "name": "Vulnerable container package",
        "asset": "Production container image used by the payment service",
        "threat": "An attacker exploits a vulnerable package in the container",
        "control": "Provide annual phishing-awareness training to employees",
        "residual_risk": "A zero-day vulnerability may remain exploitable",
    },
]


def main():
    for scenario in SCENARIOS:
        result = check_scenario(scenario, local_relevance_adapter)
        if not result["passed"]:
            status = "FAIL"
        elif result["review_flags"]:
            status = "REVIEW"
        else:
            status = "PASS"

        print(f'{scenario["name"]}: {status}')
        for error in result["errors"]:
            print(f"  Error: {error}")
        for flag in result["review_flags"]:
            print(f"  Review: {flag}")


if __name__ == "__main__":
    main()