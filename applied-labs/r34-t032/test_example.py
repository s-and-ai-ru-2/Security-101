"""Tests for R34-T032. Run:
python3 -m unittest discover -s ./applied-labs/r34-t032 -p "test_*.py"

Set R34_DELIBERATE_WRONG=1 to inject a deliberately wrong expectation; the suite
must then fail with a non-zero exit.
"""

import os
import unittest

import example as ex


class NegotiationTests(unittest.TestCase):
    def test_spec_example_negotiates_tools(self):
        expected = {"tools", "resources"} if os.environ.get("R34_DELIBERATE_WRONG") == "1" else {"tools"}
        self.assertEqual(ex.negotiate({"tools", "resources"}, {"tools", "prompts"}), expected)

    def test_resources_rejected_before_dispatch(self):
        s = ex.Session({"tools", "resources"}, {"tools", "prompts"})
        with self.assertRaises(ex.CapabilityError):
            s.call("resources")
        self.assertEqual(s.dispatched, [])

    def test_negotiated_call_is_dispatched(self):
        s = ex.Session({"tools", "resources"}, {"tools", "prompts"})
        self.assertEqual(s.call("tools")["status"], "dispatched")
        self.assertEqual(s.dispatched, ["tools"])

    def test_every_fixture_case(self):
        for case in ex.CASES:
            with self.subTest(case=case["name"]):
                self.assertEqual(ex.run_case(case), case["expect"])

    def test_empty_intersection_rejects_every_call(self):
        s = ex.Session({"resources"}, {"prompts"})
        for cap in ex.KNOWN_CAPABILITIES:
            with self.subTest(cap=cap), self.assertRaises(ex.CapabilityError):
                s.call(cap)
        self.assertEqual(s.dispatched, [])

    def test_name_match_is_exact(self):
        s = ex.Session({"tools"}, {"tools"})
        with self.assertRaises(ex.CapabilityError):
            s.call("Tools")

    def test_negotiation_is_symmetric(self):
        a, b = {"tools", "resources"}, {"tools", "prompts"}
        self.assertEqual(ex.negotiate(a, b), ex.negotiate(b, a))


if __name__ == "__main__":
    unittest.main()
