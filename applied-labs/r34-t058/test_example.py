"""
Tests for applied-labs/r34-t058/example.py
Task: R34-T058 — network-range classification, failure and recovery

Run:
    python3 -m unittest discover -s ./applied-labs/r34-t058 -p "test_*.py"

The test suite verifies:
  1. 192.0.2.1 belongs to 192.0.2.0/24 → ALLOW.
  2. 198.51.100.1 does not → DENY.
  3. Malformed inputs ("not-an-ip", "", "999.0.0.1") → INVALID with an
     error explanation.
  4. The failure-and-recovery pattern: a batch containing invalid entries
     processes all items and returns a result for each — nothing is dropped.
  5. Boundary cases: last address in /24 → ALLOW; first address outside → DENY.
  6. A deliberate wrong result makes the test fail (sensitivity).

Simulation note: classification uses Python's standard ipaddress module only.
No external service, model download, GPU or physical device is required.
"""

import ipaddress
import unittest
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

import example as ex
from example import ClassificationResult as CR


# ---------------------------------------------------------------------------
# 1. Core contract — the three named cases
# ---------------------------------------------------------------------------

class TestNamedContractCases(unittest.TestCase):
    """192.0.2.1 → ALLOW; 198.51.100.1 → DENY; malformed → INVALID."""

    def test_192_0_2_1_is_allowed(self) -> None:
        r = ex.classify_address("192.0.2.1")
        self.assertEqual(r.verdict, CR.ALLOW,
                         "192.0.2.1 must be ALLOW inside 192.0.2.0/24")

    def test_198_51_100_1_is_denied(self) -> None:
        r = ex.classify_address("198.51.100.1")
        self.assertEqual(r.verdict, CR.DENY,
                         "198.51.100.1 must be DENY — outside 192.0.2.0/24")

    def test_malformed_string_is_invalid(self) -> None:
        r = ex.classify_address("not-an-ip")
        self.assertEqual(r.verdict, CR.INVALID,
                         "Malformed address must yield INVALID")

    def test_malformed_error_is_explained(self) -> None:
        r = ex.classify_address("not-an-ip")
        self.assertIsNotNone(r.error,
                             "INVALID result must include an error explanation")
        self.assertGreater(len(r.error), 0,
                           "Error explanation must be non-empty")

    def test_192_0_2_1_reports_correct_network(self) -> None:
        r = ex.classify_address("192.0.2.1")
        self.assertEqual(r.network, ex.ALLOWLIST_CIDR,
                         "ALLOW result must report the allowlisted network")

    def test_198_51_100_1_reports_correct_network(self) -> None:
        r = ex.classify_address("198.51.100.1")
        self.assertEqual(r.network, ex.ALLOWLIST_CIDR,
                         "DENY result must still report the network it was checked against")


# ---------------------------------------------------------------------------
# 2. Malformed / missing-data cases
# ---------------------------------------------------------------------------

class TestMalformedInputs(unittest.TestCase):

    def _assert_invalid(self, raw: str, msg: str = "") -> None:
        r = ex.classify_address(raw)
        self.assertEqual(r.verdict, CR.INVALID, msg or f"{raw!r} must be INVALID")
        self.assertIsNotNone(r.error)

    def test_empty_string(self) -> None:
        self._assert_invalid("", "Empty string must be INVALID")

    def test_whitespace_only(self) -> None:
        self._assert_invalid("   ", "Whitespace-only string must be INVALID")

    def test_out_of_range_octet(self) -> None:
        self._assert_invalid("999.0.0.1", "Out-of-range octet must be INVALID")

    def test_partial_address(self) -> None:
        self._assert_invalid("192.0.2", "Partial address must be INVALID")

    def test_alpha_in_octet(self) -> None:
        self._assert_invalid("192.0.2.x", "Alpha character in octet must be INVALID")

    def test_negative_octet(self) -> None:
        self._assert_invalid("192.0.2.-1", "Negative octet must be INVALID")

    def test_error_contains_valueerror_or_description(self) -> None:
        r = ex.classify_address("not-an-ip")
        # error must reference ValueError or contain a description
        self.assertTrue(
            "ValueError" in r.error or len(r.error) > 10,
            "Error message must reference ValueError or give a description",
        )


# ---------------------------------------------------------------------------
# 3. Failure and recovery in batch
# ---------------------------------------------------------------------------

class TestFailureAndRecovery(unittest.TestCase):
    """
    Contribution focus: a batch with invalid entries must still produce one
    result per input — no entry is silently dropped and no exception propagates.
    """

    MIXED_BATCH = [
        "192.0.2.1",    # valid, ALLOW
        "not-an-ip",    # invalid — failure case
        "198.51.100.1", # valid, DENY — recovery
        "",             # invalid — missing data
        "192.0.2.50",   # valid, ALLOW — recovery continues
    ]

    def setUp(self) -> None:
        self.results = ex.classify_batch(self.MIXED_BATCH)

    def test_result_count_equals_input_count(self) -> None:
        self.assertEqual(len(self.results), len(self.MIXED_BATCH),
                         "classify_batch must return one result per input")

    def test_no_exception_propagates(self) -> None:
        # If we got here, no exception propagated — implicit pass.
        # Explicitly assert all results are ClassificationResult instances.
        for r in self.results:
            self.assertIsInstance(r, ex.ClassificationResult)

    def test_valid_entries_before_invalid_are_correct(self) -> None:
        # Index 0: 192.0.2.1 → ALLOW
        self.assertEqual(self.results[0].verdict, CR.ALLOW)

    def test_invalid_entry_is_marked_invalid(self) -> None:
        # Index 1: "not-an-ip" → INVALID
        self.assertEqual(self.results[1].verdict, CR.INVALID)

    def test_recovery_after_first_invalid(self) -> None:
        # Index 2: 198.51.100.1 → DENY (recovery)
        self.assertEqual(self.results[2].verdict, CR.DENY,
                         "Classification must recover and process entry after INVALID")

    def test_missing_data_entry_is_invalid(self) -> None:
        # Index 3: "" → INVALID
        self.assertEqual(self.results[3].verdict, CR.INVALID)

    def test_recovery_after_second_invalid(self) -> None:
        # Index 4: 192.0.2.50 → ALLOW (second recovery)
        self.assertEqual(self.results[4].verdict, CR.ALLOW,
                         "Classification must recover again after second INVALID")

    def test_invalid_results_carry_error_explanation(self) -> None:
        invalid_results = [r for r in self.results if r.verdict == CR.INVALID]
        for r in invalid_results:
            self.assertIsNotNone(r.error,
                                 f"INVALID result for {r.raw!r} must carry an error")
            self.assertGreater(len(r.error), 0)


# ---------------------------------------------------------------------------
# 4. Boundary cases
# ---------------------------------------------------------------------------

class TestBoundaryCases(unittest.TestCase):

    def test_last_host_in_slash24_is_allowed(self) -> None:
        # 192.0.2.254 — last usable host in 192.0.2.0/24
        r = ex.classify_address("192.0.2.254")
        self.assertEqual(r.verdict, CR.ALLOW,
                         "192.0.2.254 must be ALLOW (last host in /24)")

    def test_network_address_of_slash24_is_allowed(self) -> None:
        # 192.0.2.0 — network address itself is "in" the network
        r = ex.classify_address("192.0.2.0")
        self.assertEqual(r.verdict, CR.ALLOW,
                         "192.0.2.0 (network address) must be ALLOW")

    def test_broadcast_address_of_slash24_is_allowed(self) -> None:
        # 192.0.2.255 — broadcast address is in the network
        r = ex.classify_address("192.0.2.255")
        self.assertEqual(r.verdict, CR.ALLOW,
                         "192.0.2.255 (broadcast) must be ALLOW")

    def test_first_address_outside_slash24_is_denied(self) -> None:
        # 192.0.3.0 — immediately after /24
        r = ex.classify_address("192.0.3.0")
        self.assertEqual(r.verdict, CR.DENY,
                         "192.0.3.0 must be DENY (just outside /24)")

    def test_custom_network_allow(self) -> None:
        net = ipaddress.ip_network("10.0.0.0/8")
        r = ex.classify_address("10.1.2.3", network=net)
        self.assertEqual(r.verdict, CR.ALLOW)

    def test_custom_network_deny(self) -> None:
        net = ipaddress.ip_network("10.0.0.0/8")
        r = ex.classify_address("172.16.0.1", network=net)
        self.assertEqual(r.verdict, CR.DENY)

    def test_fixture_batch_length(self) -> None:
        results = ex.classify_batch(ex.FIXTURE_ADDRESSES)
        self.assertEqual(len(results), len(ex.FIXTURE_ADDRESSES))


# ---------------------------------------------------------------------------
# 5. Deliberate wrong result makes test fail (sensitivity)
# ---------------------------------------------------------------------------

class TestDeliberateWrongResultMakesTestFail(unittest.TestCase):

    def test_wrong_verdict_for_allowed_address_differs(self) -> None:
        # 192.0.2.1 is ALLOW; a wrong expectation of DENY must not match.
        r = ex.classify_address("192.0.2.1")
        wrong = CR.DENY
        self.assertNotEqual(r.verdict, wrong,
                            "If this fails, the checker no longer detects the wrong expectation")

    def test_wrong_verdict_for_denied_address_differs(self) -> None:
        r = ex.classify_address("198.51.100.1")
        wrong = CR.ALLOW
        self.assertNotEqual(r.verdict, wrong)

    def test_injected_malformed_is_not_allow(self) -> None:
        r = ex.classify_address("256.1.1.1")
        self.assertNotEqual(r.verdict, CR.ALLOW,
                            "Malformed address must not be ALLOW")

    def test_valid_address_is_not_invalid(self) -> None:
        r = ex.classify_address("192.0.2.100")
        self.assertNotEqual(r.verdict, CR.INVALID,
                            "Valid address inside CIDR must not be INVALID")


# ---------------------------------------------------------------------------
# 6. Result object properties
# ---------------------------------------------------------------------------

class TestClassificationResultProperties(unittest.TestCase):

    def test_allow_result_has_no_error(self) -> None:
        r = ex.classify_address("192.0.2.1")
        self.assertIsNone(r.error,
                          "ALLOW result must have error=None")

    def test_deny_result_has_no_error(self) -> None:
        r = ex.classify_address("198.51.100.1")
        self.assertIsNone(r.error,
                          "DENY result must have error=None")

    def test_invalid_result_has_no_network(self) -> None:
        r = ex.classify_address("not-an-ip")
        self.assertIsNone(r.network,
                          "INVALID result must have network=None")

    def test_raw_field_preserved(self) -> None:
        raw = "192.0.2.1"
        r = ex.classify_address(raw)
        self.assertEqual(r.raw, raw,
                         "Result must preserve the original raw string")

    def test_repr_contains_verdict(self) -> None:
        r = ex.classify_address("192.0.2.1")
        self.assertIn("ALLOW", repr(r))


if __name__ == "__main__":
    unittest.main()
