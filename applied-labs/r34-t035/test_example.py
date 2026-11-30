"""Tests for R34-T035. Run:
python3 -m unittest discover -s ./applied-labs/r34-t035 -p "test_*.py"

Set R34_DELIBERATE_WRONG=1 to inject a deliberately wrong expectation; the suite
must then fail with a non-zero exit.
"""

import os
import unittest

import example as ex

SESSIONS = (ex.BaselineSession, ex.RefactoredSession)


class ContractTests(unittest.TestCase):
    def test_spec_example_negotiates_tools(self):
        expected = {"tools", "prompts"} if os.environ.get("R34_DELIBERATE_WRONG") == "1" else {"tools"}
        for cls in SESSIONS:
            with self.subTest(cls=cls.__name__):
                self.assertEqual(set(cls({"tools", "resources"}, {"tools", "prompts"}).negotiated), expected)

    def test_resources_rejected_before_dispatch(self):
        for cls in SESSIONS:
            with self.subTest(cls=cls.__name__):
                s = cls({"tools", "resources"}, {"tools", "prompts"})
                with self.assertRaises(ex.CapabilityError):
                    s.call("resources")
                self.assertEqual(s.dispatched, [])
                self.assertEqual(s.audit, [("deny", "resources")])


class EquivalenceTests(unittest.TestCase):
    def test_before_and_after_are_equivalent_on_fixture(self):
        for i, case in enumerate(ex.CASES):
            with self.subTest(case=i):
                self.assertEqual(ex.observe(ex.BaselineSession, case), ex.observe(ex.RefactoredSession, case))

    def test_equivalence_check_would_catch_a_regression(self):
        class Broken(ex.RefactoredSession):
            def call(self, capability, payload=None):
                self.dispatched.append(capability)  # dispatch BEFORE gate - wrong
                return super().call(capability, payload)
        self.assertNotEqual(ex.observe(ex.BaselineSession, ex.CASES[0]), ex.observe(Broken, ex.CASES[0]))

    def test_gate_is_usable_on_its_own(self):
        gate = ex.CapabilityGate({"tools"}, {"tools"})
        gate.check("tools")
        with self.assertRaises(ex.CapabilityError):
            gate.check("prompts")
        self.assertEqual(gate.audit, [("allow", "tools"), ("deny", "prompts")])


if __name__ == "__main__":
    unittest.main()
