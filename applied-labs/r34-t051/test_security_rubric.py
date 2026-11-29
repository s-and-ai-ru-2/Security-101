import unittest


def evaluate_security_scenario(scenario: dict) -> dict:
    required_fields = ["title", "threat_actor", "attack_vector", "impact", "mitigation"]
    missing = [field for field in required_fields if not scenario.get(field)]

    severity = scenario.get("severity", "medium").lower()
    valid_severities = {"low", "medium", "high", "critical"}
    if severity not in valid_severities:
        raise ValueError(f"Invalid severity: {severity}")

    score = max(100 - (len(missing) * 20), 0)
    return {
        "passed": len(missing) == 0,
        "score": score,
        "missing_fields": missing,
        "severity": severity,
    }


class TestSecurityScenarioRubric(unittest.TestCase):
    def test_complete_scenario_passes(self):
        sample = {
            "title": "Prompt Injection in Tool Execution",
            "threat_actor": "Untrusted External Input",
            "attack_vector": "Malicious instructions embedded in retrieved content",
            "impact": "Unauthorized action or sensitive data exposure",
            "mitigation": "Strict tool allowlisting, input sanitization, and human approval",
            "severity": "high",
        }
        result = evaluate_security_scenario(sample)
        self.assertTrue(result["passed"])
        self.assertEqual(result["score"], 100)
        self.assertEqual(result["missing_fields"], [])

    def test_incomplete_scenario_reports_missing_fields(self):
        sample = {
            "title": "Missing Mitigation Example",
            "threat_actor": "External Attacker",
            "severity": "critical",
        }
        result = evaluate_security_scenario(sample)
        self.assertFalse(result["passed"])
        self.assertIn("mitigation", result["missing_fields"])
        self.assertLess(result["score"], 100)

    def test_invalid_severity_raises_error(self):
        sample = {
            "title": "Bad Severity",
            "threat_actor": "Insider",
            "attack_vector": "Over-privileged access",
            "impact": "Data leak",
            "mitigation": "Least privilege",
            "severity": "extreme",
        }
        with self.assertRaises(ValueError):
            evaluate_security_scenario(sample)


if __name__ == "__main__":
    unittest.main()
