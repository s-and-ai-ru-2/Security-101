"""Unit and regression tests for ./applied-labs/r34-t036/example.py."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

LAB_DIR = Path(__file__).resolve().parent
if str(LAB_DIR) not in sys.path:
    sys.path.insert(0, str(LAB_DIR))

import example  # noqa: E402


EXPECTED_WORKED_OUTPUT = {
    "simulation": True,
    "fixture": "fixtures.json",
    "results": [
        {
            "scenario_id": "payroll-read-exposure",
            "asset": "HR Payroll Export",
            "impacts": ["confidentiality"],
            "simulation": True,
        },
        {
            "scenario_id": "dmv-record-tampering",
            "asset": "Driver License Record",
            "impacts": ["integrity"],
            "simulation": True,
        },
        {
            "scenario_id": "ddos-portal-outage",
            "asset": "Student Login Portal",
            "impacts": ["availability"],
            "simulation": True,
        },
        {
            "scenario_id": "admin-token-abuse",
            "asset": "Customer Billing API",
            "impacts": ["confidentiality", "integrity"],
            "simulation": True,
        },
        {
            "scenario_id": "ransomware-clinic-lockout",
            "asset": "Clinic Scheduling System",
            "impacts": ["confidentiality", "integrity", "availability"],
            "simulation": True,
        },
        {
            "scenario_id": "blocked-port-scan",
            "asset": "Perimeter Web Gateway",
            "impacts": [],
            "simulation": True,
        },
    ],
}


class TestCIATriadClassification(unittest.TestCase):
    """Normal, boundary, failure, and worked-example regression tests."""

    def test_single_impact_confidentiality(self) -> None:
        result = example.classify_scenario(
            {
                "scenario_id": "s-conf",
                "asset": "Salary Sheet",
                "events": {
                    "unauthorized_reading": True,
                    "altered_records": False,
                    "unavailable_service": False,
                },
            }
        )
        self.assertEqual(result["impacts"], ["confidentiality"])
        self.assertTrue(result["simulation"])

    def test_single_impact_integrity(self) -> None:
        result = example.classify_scenario(
            {
                "scenario_id": "s-int",
                "asset": "Exam Score Table",
                "events": {
                    "unauthorized_reading": False,
                    "altered_records": True,
                    "unavailable_service": False,
                },
            }
        )
        self.assertEqual(result["impacts"], ["integrity"])

    def test_single_impact_availability(self) -> None:
        result = example.classify_scenario(
            {
                "scenario_id": "s-avail",
                "asset": "DNS Resolver",
                "events": {
                    "unauthorized_reading": False,
                    "altered_records": False,
                    "unavailable_service": True,
                },
            }
        )
        self.assertEqual(result["impacts"], ["availability"])

    def test_multi_impact_combinations_preserve_all_labels(self) -> None:
        ci_result = example.classify_scenario(
            {
                "scenario_id": "s-ci",
                "asset": "Account Profile",
                "events": {
                    "unauthorized_reading": True,
                    "altered_records": True,
                    "unavailable_service": False,
                },
            }
        )
        self.assertEqual(ci_result["impacts"], ["confidentiality", "integrity"])

        ia_result = example.classify_scenario(
            {
                "scenario_id": "s-ia",
                "asset": "Boot Config",
                "events": {
                    "unauthorized_reading": False,
                    "altered_records": True,
                    "unavailable_service": True,
                },
            }
        )
        self.assertEqual(ia_result["impacts"], ["integrity", "availability"])

        ca_result = example.classify_scenario(
            {
                "scenario_id": "s-ca",
                "asset": "Cache Cluster",
                "events": {
                    "unauthorized_reading": True,
                    "altered_records": False,
                    "unavailable_service": True,
                },
            }
        )
        self.assertEqual(ca_result["impacts"], ["confidentiality", "availability"])

        cia_result = example.classify_scenario(
            {
                "scenario_id": "s-cia",
                "asset": "Patient Records",
                "events": {
                    "unauthorized_reading": True,
                    "altered_records": True,
                    "unavailable_service": True,
                },
            }
        )
        self.assertEqual(
            cia_result["impacts"],
            ["confidentiality", "integrity", "availability"],
        )

    def test_boundary_no_impact_and_empty_list(self) -> None:
        no_impact = example.classify_scenario(
            {
                "scenario_id": "s-none",
                "asset": "Firewall",
                "events": {
                    "unauthorized_reading": False,
                    "altered_records": False,
                    "unavailable_service": False,
                },
            }
        )
        self.assertEqual(no_impact["impacts"], [])
        self.assertEqual(example.classify_scenarios([]), [])

    def test_worked_lesson_example_regression_cli(self) -> None:
        """Execute the exact worked lesson invocation in a fresh process and verify exact output."""
        proc = subprocess.run(
            [sys.executable, str(LAB_DIR / "example.py")],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, msg=f"stderr: {proc.stderr}")
        actual = json.loads(proc.stdout)
        self.assertEqual(actual, EXPECTED_WORKED_OUTPUT)

    def test_failure_missing_and_invalid_fields(self) -> None:
        with self.assertRaises(ValueError):
            example.classify_scenario(
                {
                    "scenario_id": "",
                    "asset": "DB",
                    "events": {
                        "unauthorized_reading": True,
                        "altered_records": False,
                        "unavailable_service": False,
                    },
                }
            )

        with self.assertRaises(ValueError):
            example.classify_scenario(
                {
                    "scenario_id": "missing-flag",
                    "asset": "DB",
                    "events": {
                        "unauthorized_reading": True,
                        "altered_records": False,
                    },
                }
            )

        with self.assertRaises(ValueError):
            example.classify_scenario(
                {
                    "scenario_id": "unknown-flag",
                    "asset": "DB",
                    "events": {
                        "unauthorized_reading": True,
                        "altered_records": False,
                        "unavailable_service": False,
                        "extra_flag": True,
                    },
                }
            )

        with self.assertRaises(ValueError):
            example.classify_scenario(
                {
                    "scenario_id": "non-bool-flag",
                    "asset": "DB",
                    "events": {
                        "unauthorized_reading": "yes",
                        "altered_records": False,
                        "unavailable_service": False,
                    },
                }
            )

    def test_failure_cli_missing_and_malformed_fixture(self) -> None:
        missing_proc = subprocess.run(
            [
                sys.executable,
                str(LAB_DIR / "example.py"),
                "--fixture",
                str(LAB_DIR / "does-not-exist.json"),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertNotEqual(missing_proc.returncode, 0)
        self.assertIn("Error:", missing_proc.stderr)

        with tempfile.TemporaryDirectory() as tmpdir:
            bad_file = Path(tmpdir) / "bad.json"
            bad_file.write_text("{not valid json", encoding="utf-8")
            bad_proc = subprocess.run(
                [sys.executable, str(LAB_DIR / "example.py"), "--fixture", str(bad_file)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertNotEqual(bad_proc.returncode, 0)
            self.assertIn("Error:", bad_proc.stderr)


if __name__ == "__main__":
    unittest.main()
