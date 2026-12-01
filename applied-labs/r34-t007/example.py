def check_scenario(scenario):
    required = ("name", "threat", "asset", "control", "residual_risk")

    missing = [field for field in required if not scenario.get(field)]

    if missing:
        return {
            "status": "FAIL",
            "issues": [f"Missing required field: {field}" for field in missing]
        }

    threat_controls = {
        "phishing": ("email filtering", "security awareness training",
                     "multi-factor authentication", "mfa"),
        "ransomware": ("offline backups", "endpoint protection",
                       "patching", "backup recovery"),
        "sql injection": ("parameterized queries", "input validation",
                          "prepared statements", "web application firewall")
    }

    threat = scenario["threat"].lower()
    control = scenario["control"].lower()

    expected_controls = threat_controls.get(threat, ())

    if not any(item in control for item in expected_controls):
        return {
            "status": "REVIEW",
            "issues": ["Control may not directly address the named threat."]
        }

    return {"status": "PASS", "issues": []}


if __name__ == "__main__":
    scenarios = [
        {
            "name": "Fake password reset",
            "threat": "phishing",
            "asset": "Employee email account",
            "control": "Multi-factor authentication",
            "residual_risk": "A user may still approve a fraudulent login."
        },
        {
            "name": "Unprotected customer records",
            "threat": "ransomware",
            "asset": "",
            "control": "Offline backups",
            "residual_risk": "Recent changes may not be recoverable."
        },
        {
            "name": "Unsafe database input",
            "threat": "SQL injection",
            "asset": "Customer database",
            "control": "Security awareness training",
            "residual_risk": "Other application vulnerabilities may remain."
        }
    ]

    for scenario in scenarios:
        print(f'{scenario["name"]}: {check_scenario(scenario)["status"]}')
