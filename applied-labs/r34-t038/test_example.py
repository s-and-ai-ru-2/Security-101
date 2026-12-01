"""Unit, applied-question, and regression tests for ./applied-labs/r34-t038/example.py."""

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
    "allowlist_cidr": "192.0.2.0/24",
    "boundary_policy": "include_subnet_bounds",
    "results": [
        {
            "sample_id": "test-net-1-host",
            "address": "192.0.2.1",
            "allowlist_cidr": "192.0.2.0/24",
            "boundary_policy": "include_subnet_bounds",
            "in_cidr": True,
            "is_boundary_reserved": False,
            "allowed": True,
            "decision": "allow",
            "simulation": True,
        },
        {
            "sample_id": "test-net-2-host",
            "address": "198.51.100.1",
            "allowlist_cidr": "192.0.2.0/24",
            "boundary_policy": "include_subnet_bounds",
            "in_cidr": False,
            "is_boundary_reserved": False,
            "allowed": False,
            "decision": "deny",
            "simulation": True,
        },
        {
            "sample_id": "subnet-last-unicast",
            "address": "192.0.2.254",
            "allowlist_cidr": "192.0.2.0/24",
            "boundary_policy": "include_subnet_bounds",
            "in_cidr": True,
            "is_boundary_reserved": False,
            "allowed": True,
            "decision": "allow",
            "simulation": True,
        },
        {
            "sample_id": "next-subnet-start",
            "address": "192.0.3.0",
            "allowlist_cidr": "192.0.2.0/24",
            "boundary_policy": "include_subnet_bounds",
            "in_cidr": False,
            "is_boundary_reserved": False,
            "allowed": False,
            "decision": "deny",
            "simulation": True,
        },
    ],
}


class TestCIDRAllowlistClassifier(unittest.TestCase):
    """Normal, boundary, failure, applied-question, and regression checks."""

    def test_applied_q1_predict_output_in_and_out_of_cidr(self) -> None:
        """Q1 (Predict an output): 192.0.2.1 is allowed; 198.51.100.1 is denied."""
        allowed = example.classify_address("192.0.2.1", "192.0.2.0/24")
        denied = example.classify_address("198.51.100.1", "192.0.2.0/24")

        self.assertTrue(allowed["allowed"])
        self.assertEqual(allowed["decision"], "allow")
        self.assertFalse(denied["allowed"])
        self.assertEqual(denied["decision"], "deny")

    def test_applied_q2_diagnose_failure_malformed_ip_and_non_strict_cidr(self) -> None:
        """Q2 (Diagnose a failure): out-of-range octet and host bits in CIDR raise ValueError."""
        with self.assertRaisesRegex(ValueError, "Malformed IP address"):
            example.classify_address("999.0.2.1", "192.0.2.0/24")

        with self.assertRaisesRegex(ValueError, "Malformed IP address"):
            example.classify_address("not-an-ip", "192.0.2.0/24")

        with self.assertRaisesRegex(ValueError, "Malformed allowlist CIDR"):
            example.classify_address("192.0.2.1", "192.0.2.1/24")

        with self.assertRaisesRegex(ValueError, "Malformed allowlist CIDR"):
            example.classify_address("192.0.2.1", "192.0.2.0/33")

    def test_applied_q3_choose_boundary_policy_network_and_broadcast(self) -> None:
        """Q3 (Choose a boundary policy): unicast_hosts_only denies .0/.255; include_subnet_bounds allows them."""
        net_raw = example.classify_address("192.0.2.0", "192.0.2.0/24", "include_subnet_bounds")
        bcast_raw = example.classify_address("192.0.2.255", "192.0.2.0/24", "include_subnet_bounds")
        self.assertTrue(net_raw["allowed"])
        self.assertTrue(bcast_raw["allowed"])

        net_host = example.classify_address("192.0.2.0", "192.0.2.0/24", "unicast_hosts_only")
        bcast_host = example.classify_address("192.0.2.255", "192.0.2.0/24", "unicast_hosts_only")
        first_host = example.classify_address("192.0.2.1", "192.0.2.0/24", "unicast_hosts_only")
        last_host = example.classify_address("192.0.2.254", "192.0.2.0/24", "unicast_hosts_only")

        self.assertFalse(net_host["allowed"])
        self.assertTrue(net_host["is_boundary_reserved"])
        self.assertFalse(bcast_host["allowed"])
        self.assertTrue(bcast_host["is_boundary_reserved"])
        self.assertTrue(first_host["allowed"])
        self.assertTrue(last_host["allowed"])

    def test_boundary_empty_samples_and_ipv6_vs_ipv4_denied(self) -> None:
        self.assertEqual(example.classify_samples([], "192.0.2.0/24"), [])
        ipv6_against_v4 = example.classify_address("2001:db8::1", "192.0.2.0/24")
        self.assertFalse(ipv6_against_v4["allowed"])
        self.assertEqual(ipv6_against_v4["decision"], "deny")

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

    def test_failure_cli_malformed_fixture_and_missing_file(self) -> None:
        missing_proc = subprocess.run(
            [
                sys.executable,
                str(LAB_DIR / "example.py"),
                "--fixture",
                str(LAB_DIR / "missing.json"),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertNotEqual(missing_proc.returncode, 0)
        self.assertIn("Error:", missing_proc.stderr)

        with tempfile.TemporaryDirectory() as tmpdir:
            bad_ip_fixture = Path(tmpdir) / "bad_ip.json"
            bad_ip_fixture.write_text(
                json.dumps(
                    {
                        "allowlist_cidr": "192.0.2.0/24",
                        "samples": [{"sample_id": "bad", "address": "999.0.2.1"}],
                    }
                ),
                encoding="utf-8",
            )
            bad_proc = subprocess.run(
                [sys.executable, str(LAB_DIR / "example.py"), "--fixture", str(bad_ip_fixture)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertNotEqual(bad_proc.returncode, 0)
            self.assertIn("Malformed IP address", bad_proc.stderr)


if __name__ == "__main__":
    unittest.main()
