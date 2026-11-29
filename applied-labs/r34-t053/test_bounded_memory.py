import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from loader import load_example_module

example = load_example_module()


class TestBoundedConversationMemory(unittest.TestCase):
    def test_sequence_abcd_retains_bcd_and_isolates_caller_mutation(self) -> None:
        mem = example.BoundedConversationMemory()
        for item in ["A", "B", "C", "D"]:
            mem.add(item)

        returned = mem.get_records()
        self.assertEqual(returned, ["B", "C", "D"])

        returned.append("MUTATED")
        returned[0] = "TAMPERED"

        self.assertEqual(mem.get_records(), ["B", "C", "D"])
        self.assertTrue(mem.verify_invariant())

    def test_intermediate_states_and_boundaries(self) -> None:
        mem = example.BoundedConversationMemory()
        self.assertEqual(mem.get_records(), [])

        mem.add("A")
        mem.add("B")
        mem.add("C")
        self.assertEqual(mem.get_records(), ["A", "B", "C"])

        mem.add("D")
        add_snapshots = [
            entry["stored"]
            for entry in mem.get_trace()
            if entry["operation"] == "add"
        ]
        self.assertEqual(
            add_snapshots,
            [["A"], ["A", "B"], ["A", "B", "C"], ["B", "C", "D"]],
        )
        self.assertTrue(mem.verify_invariant())

    def test_invalid_inputs_and_deliberate_wrong_state_fails_invariant(self) -> None:
        mem = example.BoundedConversationMemory()
        with self.assertRaises(ValueError):
            mem.add("")
        with self.assertRaises(ValueError):
            mem.add(None)
        with self.assertRaises(ValueError):
            example.BoundedConversationMemory(max_records=0)

        mem.add("A")
        mem._records = ["A", "B", "C", "D"]
        self.assertFalse(mem.verify_invariant())


if __name__ == "__main__":
    unittest.main()
