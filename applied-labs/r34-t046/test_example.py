import unittest

from example import CapabilityError, call, call_baseline, negotiate


def make_handlers(log):
    """Handlers that write their name into `log` when they run."""
    def make(name):
        def handler():
            log.append(name)
            return f"{name} ran"
        return handler
    return {name: make(name) for name in ("tools", "resources", "prompts")}


CLIENT = {"tools", "resources"}
SERVER = {"tools", "prompts"}


class TestCapabilityNegotiation(unittest.TestCase):
    # ----- Normal case -----
    def test_negotiation_gives_tools_only(self):
        self.assertEqual(negotiate(CLIENT, SERVER), frozenset({"tools"}))

    def test_tools_call_works(self):
        log = []
        negotiated = negotiate(CLIENT, SERVER)
        result = call(negotiated, "tools", make_handlers(log))
        self.assertEqual(result, "tools ran")
        self.assertEqual(log, ["tools"])

    # ----- Failure case: rejected BEFORE the handler runs -----
    def test_resources_rejected_before_dispatch(self):
        log = []
        negotiated = negotiate(CLIENT, SERVER)
        with self.assertRaises(CapabilityError):
            call(negotiated, "resources", make_handlers(log))
        self.assertEqual(log, [])  # the handler never ran

    def test_unknown_capability_rejected(self):
        negotiated = negotiate(CLIENT, SERVER)
        with self.assertRaises(CapabilityError):
            call(negotiated, "banana", make_handlers([]))

    # ----- Boundary cases -----
    def test_no_overlap_and_empty_sets(self):
        self.assertEqual(negotiate({"a"}, {"b"}), frozenset())
        self.assertEqual(negotiate(set(), SERVER), frozenset())
        self.assertEqual(negotiate(set(), set()), frozenset())

    def test_duplicates_are_ignored(self):
        self.assertEqual(
            negotiate(["tools", "tools"], ["tools"]), frozenset({"tools"})
        )

    # ----- Before/after equivalence -----
    def test_baseline_and_refactor_behave_the_same(self):
        for requested in ["tools", "resources", "prompts", "banana"]:
            log_a, log_b = [], []
            try:
                a = ("ok", call_baseline(CLIENT, SERVER, requested, make_handlers(log_a)))
            except CapabilityError as error:
                a = ("error", str(error))
            try:
                b = ("ok", call(negotiate(CLIENT, SERVER), requested, make_handlers(log_b)))
            except CapabilityError as error:
                b = ("error", str(error))
            self.assertEqual(a, b)
            self.assertEqual(log_a, log_b)


if __name__ == "__main__":
    unittest.main()
