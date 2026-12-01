"""Unit and regression tests for ./applied-labs/r34-t037/example.py."""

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
    "summary": {
        "total": 3,
        "pass": 1,
        "fail": 1,
        "review": 1,
        "recovered_after_failure": True,
    },
    "results": [
        {
            "scenario_id": "scn-01-missing-asset",
            "status": "fail",
            "errors": [
                "Missing or empty required 'asset' field: risk evaluation cannot bind threats, controls, or residual risk without an identified asset."
            ],
            "review_reasons": [],
            "human_review_required": True,
            "simulation": True,
        },
        {
            "scenario_id": "scn-02-valid-recovery",
            "asset": "Customer Financial Database",
            "threat": "credential_stuffing",
            "control": "mfa_authentication",
            "residual_risk": "low - stolen passwords alone fail without second factor; token phishing remains for human review",
            "status": "pass",
            "errors": [],
            "review_reasons": [],
            "human_review_required": True,
            "human_review_note": "Automated rubric only checks structural fields and threat-control alignment; human reviewer must judge the residual-risk explanation.",
            "simulation": True,
            "recovered_from_prior_error": True,
        },
        {
            "scenario_id": "scn-03-unrelated-control",
            "asset": "Student Enrollment Web Portal",
            "threat": "sql_injection",
            "control": "surveillance_cameras",
            "residual_risk": "high - physical video cameras do not sanitize database queries",
            "status": "review",
            "errors": [],
            "review_reasons": [
                "Control 'surveillance_cameras' is unrelated to threat 'sql_injection' under the local rubric (expected one of: input_validation, parameterized_queries, web_application_firewall); flagged for human review."
            ],
            "human_review_required": True,
            "human_review_note": "Automated rubric only checks structural fields and threat-control alignment; human reviewer must judge the residual-risk explanation.",
            "simulation": True,
        },
    ],
}


class TestRiskManagementRubric(unittest.TestCase):
    """Normal, boundary, failure/recovery, and lesson regression tests."""

    def test_complete_scenario_passes_and_requires_human_review_for_explanation(self) -> None:
        outcome = example.check_scenario(
            {
                "scenario_id": "complete-ok",
                "asset": "Patient Portal",
                "threat": "sql_injection",
                "control": "parameterized_queries",
                "residual_risk": "low - legacy reporting endpoint still queued for review",
            }
        )
        self.assertEqual(outcome["status"], "pass")
        self.assertEqual(outcome["errors"], [])
        self.assertEqual(outcome["review_reasons"], [])
        self.assertTrue(outcome["human_review_required"])
        self.assertTrue(outcome["simulation"])

    def test_missing_or_whitespace_asset_fails_with_clear_error(self) -> None:
        for bad_asset in ("", "   ", None):
            outcome = example.check_scenario(
                {
                    "scenario_id": "no-asset",
                    "asset": bad_asset,
                    "threat": "credential_stuffing",
                    "control": "mfa_authentication",
                    "residual_risk": "low",
                }
            )
            self.assertEqual(outcome["status"], "fail")
            self.assertTrue(any("asset" in err.lower() for err in outcome["errors"]))

    def test_unrelated_control_is_flagged_for_review(self) -> None:
        outcome = example.check_scenario(
            {
                "scenario_id": "mismatch",
                "asset": "Billing API",
                "threat": "ransomware_encryption",
                "control": "badge_access_locks",
                "residual_risk": "high - physical locks do not stop remote malware",
            }
        )
        self.assertEqual(outcome["status"], "review")
        self.assertEqual(outcome["errors"], [])
        self.assertTrue(len(outcome["review_reasons"]) == 1)
        self.assertIn("unrelated to threat", outcome["review_reasons"][0])

    def test_error_isolation_and_recovery_on_next_valid_input(self) -> None:
        batch = example.evaluate_scenarios(
            [
                {
                    "scenario_id": "bad-first",
                    "asset": "",
                    "threat": "sql_injection",
                    "control": "parameterized_queries",
                    "residual_risk": "low",
                },
                {
                    "scenario_id": "good-second",
                    "asset": "Orders DB",
                    "threat": "sql_injection",
                    "control": "parameterized_queries",
                    "residual_risk": "low - queries bound via prepared statements",
                },
            ]
        )
        self.assertEqual(batch["summary"]["fail"], 1)
        self.assertEqual(batch["summary"]["pass"], 1)
        self.assertTrue(batch["summary"]["recovered_after_failure"])
        self.assertEqual(batch["results"][0]["status"], "fail")
        self.assertEqual(batch["results"][1]["status"], "pass")
        self.assertTrue(batch["results"][1].get("recovered_from_prior_error"))

    def test_boundary_empty_list_and_unknown_threat_flagged_for_review(self) -> None:
        empty_batch = example.evaluate_scenarios([])
        self.assertEqual(empty_batch["summary"]["total"], 0)
        self.assertFalse(empty_batch["summary"]["recovered_after_failure"])

        unknown_threat = example.check_scenario(
            {
                "scenario_id": "novel-threat",
                "asset": "Telemetry Broker",
                "threat": "supply_chain_dependency_poisoning",
                "control": "sbom_attestation",
                "residual_risk": "medium - manual verification needed",
            }
        )
        self.assertEqual(unknown_threat["status"], "review")
        self.assertIn("not in the local structural rubric catalog", unknown_threat["review_reasons"][0])

    def test_worked_lesson_example_regression_cli(self) -> None:
        """Execute the exact worked lesson invocation in a fresh process and verify output."""
        proc = subprocess.run(
            [sys.executable, str(LAB_DIR / "example.py")],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, msg=f"stderr: {proc.stderr}")
        actual = json.loads(proc.stdout)
        self.assertEqual(actual, EXPECTED_WORKED_OUTPUT)

    def test_failure_cli_strict_mode_missing_and_malformed_fixture(self) -> None:
        strict_proc = subprocess.run(
            [sys.executable, str(LAB_DIR / "example.py"), "--strict"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertNotEqual(strict_proc.returncode, 0)

        missing_proc = subprocess.run(
            [
                sys.executable,
                str(LAB_DIR / "example.py"),
                "--fixture",
                str(LAB_DIR / "nonexistent.json"),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertNotEqual(missing_proc.returncode, 0)
        self.assertIn("Error:", missing_proc.stderr)

        with tempfile.TemporaryDirectory() as tmpdir:
            bad_file = Path(tmpdir) / "bad.json"
            bad_file.write_text("{broken json", encoding="utf-8")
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
