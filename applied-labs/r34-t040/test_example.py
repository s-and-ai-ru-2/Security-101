"""Unit and regression tests for ./applied-labs/r34-t040/example.py."""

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
    "executor_calls": ["act-01-read-valid"],
    "results": [
        {
            "action_id": "act-01-read-valid",
            "tool": "read",
            "allowed": True,
            "refusal_trace": None,
            "lesson_concept": "Accountability & Safe Execution",
            "reached_executor": True,
            "stub_output": "[STUB] executed read(path=docs/responsible_ai_summary.md)",
        },
        {
            "action_id": "act-02-delete-unknown",
            "tool": "delete",
            "allowed": False,
            "refusal_trace": {
                "stage": "tool_allowlist",
                "reason": "Tool 'delete' is not in ALLOWED_TOOLS (read).",
            },
            "lesson_concept": "Robustness & Human Oversight",
            "reached_executor": False,
            "stub_output": None,
        },
        {
            "action_id": "act-03-read-missing-arg",
            "tool": "read",
            "allowed": False,
            "refusal_trace": {
                "stage": "required_args",
                "reason": "Missing or empty required argument 'path' for tool 'read'.",
            },
            "lesson_concept": "Transparency & Contestability",
            "reached_executor": False,
            "stub_output": None,
        },
    ],
}


class TestResponsibleAIToolGate(unittest.TestCase):
    """Normal, boundary, failure, and exact-lesson regression checks."""

    def test_allowed_read_passes_and_reaches_stub_executor(self) -> None:
        outcome = example.evaluate_actions(
            [
                {
                    "action_id": "valid-read",
                    "tool": "read",
                    "args": {"path": "docs/transparency.md"},
                }
            ]
        )
        self.assertEqual(outcome["executor_calls"], ["valid-read"])
        row = outcome["results"][0]
        self.assertTrue(row["allowed"])
        self.assertTrue(row["reached_executor"])
        self.assertIsNone(row["refusal_trace"])
        self.assertEqual(row["lesson_concept"], "Accountability & Safe Execution")

    def test_unknown_delete_and_missing_arg_never_reach_stub_executor(self) -> None:
        outcome = example.evaluate_actions(
            [
                {"action_id": "del-1", "tool": "delete", "args": {"path": "docs/a.md"}},
                {"action_id": "missing-1", "tool": "read", "args": {}},
            ]
        )
        self.assertEqual(outcome["executor_calls"], [])
        self.assertFalse(outcome["results"][0]["allowed"])
        self.assertFalse(outcome["results"][0]["reached_executor"])
        self.assertEqual(outcome["results"][0]["refusal_trace"]["stage"], "tool_allowlist")

        self.assertFalse(outcome["results"][1]["allowed"])
        self.assertFalse(outcome["results"][1]["reached_executor"])
        self.assertEqual(outcome["results"][1]["refusal_trace"]["stage"], "required_args")

    def test_boundary_empty_list_and_traversal_path_blocked(self) -> None:
        empty = example.evaluate_actions([])
        self.assertEqual(empty["executor_calls"], [])
        self.assertEqual(empty["results"], [])

        traversal = example.evaluate_actions(
            [{"action_id": "trav-1", "tool": "read", "args": {"path": "../private.key"}}]
        )
        self.assertEqual(traversal["executor_calls"], [])
        self.assertFalse(traversal["results"][0]["allowed"])
        self.assertFalse(traversal["results"][0]["reached_executor"])
        self.assertEqual(traversal["results"][0]["refusal_trace"]["stage"], "argument_bounds")

    def test_worked_lesson_example_regression_cli(self) -> None:
        """Run exact worked lesson invocation in a fresh process and verify output."""
        proc = subprocess.run(
            [sys.executable, str(LAB_DIR / "example.py")],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, msg=f"stderr: {proc.stderr}")
        actual = json.loads(proc.stdout)
        self.assertEqual(actual, EXPECTED_WORKED_OUTPUT)

    def test_failure_invalid_action_and_cli_errors(self) -> None:
        with self.assertRaises(ValueError):
            example.validate_action({"action_id": "", "tool": "read", "args": {"path": "a"}})

        missing_proc = subprocess.run(
            [sys.executable, str(LAB_DIR / "example.py"), "--fixture", str(LAB_DIR / "missing.json")],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertNotEqual(missing_proc.returncode, 0)
        self.assertIn("Error:", missing_proc.stderr)

        with tempfile.TemporaryDirectory() as tmpdir:
            bad_file = Path(tmpdir) / "bad.json"
            bad_file.write_text("{invalid json", encoding="utf-8")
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
