import subprocess
import sys
import unittest
from pathlib import Path

from example import check_scenario


class TestScenarioChecker(unittest.TestCase):
    def setUp(self):
        self.valid = {
            "name": "Fake password reset",
            "threat": "phishing",
            "asset": "Employee email account",
            "control": "Multi-factor authentication",
            "residual_risk": "Fraudulent approval may still occur."
        }

    def test_complete_scenario_passes(self):
        self.assertEqual(check_scenario(self.valid)["status"], "PASS")

    def test_missing_asset_fails(self):
        scenario = self.valid.copy()
        scenario["asset"] = ""
        self.assertEqual(check_scenario(scenario)["status"], "FAIL")

    def test_missing_residual_risk_fails(self):
        scenario = self.valid.copy()
        scenario["residual_risk"] = ""
        self.assertEqual(check_scenario(scenario)["status"], "FAIL")

    def test_unrelated_control_requires_review(self):
        scenario = self.valid.copy()
        scenario["threat"] = "SQL injection"
        scenario["control"] = "Security awareness training"
        self.assertEqual(check_scenario(scenario)["status"], "REVIEW")

    def test_exact_example_output(self):
        script = Path(__file__).with_name("example.py")
        result = subprocess.run(
            [sys.executable, str(script)],
            capture_output=True,
            text=True,
            check=True
        )
        expected = (
            "Fake password reset: PASS\n"
            "Unprotected customer records: FAIL\n"
            "Unsafe database input: REVIEW\n"
        )
        self.assertEqual(result.stdout, expected)


if __name__ == "__main__":
    unittest.main()
