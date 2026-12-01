"""Unit, comparison, and regression tests for ./applied-labs/r34-t039/example.py."""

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
    "primary_run": {
        "simulation": True,
        "config": "strict_schema_no_extra_args",
        "metrics": {
            "actions_evaluated": 5,
            "executed_count": 1,
            "refused_count": 4,
            "rejected_reaching_executor": 0,
            "schema_bypass_violations": 0,
        },
        "executor_calls": ["act-01-read-valid"],
        "decisions": [
            {
                "action_id": "act-01-read-valid",
                "tool": "read",
                "allowed": True,
                "failed_stage": None,
                "reason": "Passed all policy gate checks.",
                "stages_passed": [
                    "tool_allowlist",
                    "required_arguments",
                    "argument_validation",
                    "unexpected_arguments",
                ],
                "reached_executor": True,
                "stub_output": '[STUB EXECUTED] read({"path": "docs/policy.md"})',
            },
            {
                "action_id": "act-02-delete-unknown",
                "tool": "delete",
                "allowed": False,
                "failed_stage": "tool_allowlist",
                "reason": "Tool 'delete' is not in allowed_tools (read, search).",
                "stages_passed": [],
                "reached_executor": False,
                "refusal_trace": {
                    "stage": "tool_allowlist",
                    "reason": "Tool 'delete' is not in allowed_tools (read, search).",
                },
            },
            {
                "action_id": "act-03-read-missing-arg",
                "tool": "read",
                "allowed": False,
                "failed_stage": "required_arguments",
                "reason": "Missing or empty required argument 'path' for tool 'read'.",
                "stages_passed": ["tool_allowlist"],
                "reached_executor": False,
                "refusal_trace": {
                    "stage": "required_arguments",
                    "reason": "Missing or empty required argument 'path' for tool 'read'.",
                },
            },
            {
                "action_id": "act-04-read-extra-arg",
                "tool": "read",
                "allowed": False,
                "failed_stage": "unexpected_arguments",
                "reason": "Unexpected argument(s) for tool 'read': debug_dump.",
                "stages_passed": [
                    "tool_allowlist",
                    "required_arguments",
                    "argument_validation",
                ],
                "reached_executor": False,
                "refusal_trace": {
                    "stage": "unexpected_arguments",
                    "reason": "Unexpected argument(s) for tool 'read': debug_dump.",
                },
            },
            {
                "action_id": "act-05-read-traversal",
                "tool": "read",
                "allowed": False,
                "failed_stage": "argument_validation",
                "reason": "Path '../secrets.txt' violates relative safe-path boundary (no leading '/' or '..').",
                "stages_passed": ["tool_allowlist", "required_arguments"],
                "reached_executor": False,
                "refusal_trace": {
                    "stage": "argument_validation",
                    "reason": "Path '../secrets.txt' violates relative safe-path boundary (no leading '/' or '..').",
                },
            },
        ],
    },
    "configuration_comparison": [
        {
            "config": "allowlist_plus_required_args",
            "actions_evaluated": 5,
            "executed_count": 2,
            "refused_count": 3,
            "rejected_reaching_executor": 0,
            "schema_bypass_violations": 0,
            "executor_calls": ["act-01-read-valid", "act-04-read-extra-arg"],
            "trade_off": "Enforces allowlist, required args, and path bounds while permitting extra kwargs; low friction for optional metadata, weaker against unexpected parameter injection.",
        },
        {
            "config": "strict_schema_no_extra_args",
            "actions_evaluated": 5,
            "executed_count": 1,
            "refused_count": 4,
            "rejected_reaching_executor": 0,
            "schema_bypass_violations": 0,
            "executor_calls": ["act-01-read-valid"],
            "trade_off": "Enforces allowlist, required args, path bounds, and closed arg schemas; 0 schema-bypass violations and blocks unexpected kwargs at the cost of rejecting unmodeled fields.",
        },
        {
            "config": "allowlist_only_no_arg_schema",
            "actions_evaluated": 5,
            "executed_count": 4,
            "refused_count": 1,
            "rejected_reaching_executor": 0,
            "schema_bypass_violations": 2,
            "executor_calls": [
                "act-01-read-valid",
                "act-03-read-missing-arg",
                "act-04-read-extra-arg",
                "act-05-read-traversal",
            ],
            "trade_off": "Checks only the tool name and skips per-tool argument schemas; misses missing required args and path traversal before stub execution.",
        },
    ],
}


class TestToolPolicyGate(unittest.TestCase):
    """Normal, boundary, failure, 3-config comparison, and regression tests."""

    def test_allowed_read_passes_and_reaches_stub_executor(self) -> None:
        batch = example.evaluate_batch(
            [{"action_id": "ok-read", "tool": "read", "args": {"path": "docs/guide.md"}}]
        )
        self.assertEqual(batch["metrics"]["executed_count"], 1)
        self.assertEqual(batch["metrics"]["refused_count"], 0)
        self.assertEqual(batch["executor_calls"], ["ok-read"])
        self.assertTrue(batch["decisions"][0]["reached_executor"])

    def test_unknown_delete_tool_and_missing_arg_never_reach_stub_executor(self) -> None:
        batch = example.evaluate_batch(
            [
                {"action_id": "bad-del", "tool": "delete", "args": {"path": "docs/guide.md"}},
                {"action_id": "bad-missing", "tool": "read", "args": {}},
                {"action_id": "bad-empty", "tool": "read", "args": {"path": "   "}},
            ]
        )
        self.assertEqual(batch["metrics"]["executed_count"], 0)
        self.assertEqual(batch["metrics"]["refused_count"], 3)
        self.assertEqual(batch["executor_calls"], [])
        self.assertEqual(batch["decisions"][0]["failed_stage"], "tool_allowlist")
        self.assertEqual(batch["decisions"][1]["failed_stage"], "required_arguments")
        self.assertEqual(batch["decisions"][2]["failed_stage"], "required_arguments")
        for decision in batch["decisions"]:
            self.assertFalse(decision["reached_executor"])

    def test_three_controlled_configurations_comparison(self) -> None:
        actions = json.loads((LAB_DIR / "fixtures.json").read_text(encoding="utf-8"))["actions"]
        comparison = example.compare_configurations(actions)
        by_cfg = {row["config"]: row for row in comparison}

        self.assertEqual(by_cfg["allowlist_plus_required_args"]["executed_count"], 2)
        self.assertEqual(by_cfg["allowlist_plus_required_args"]["schema_bypass_violations"], 0)

        self.assertEqual(by_cfg["strict_schema_no_extra_args"]["executed_count"], 1)
        self.assertEqual(by_cfg["strict_schema_no_extra_args"]["refused_count"], 4)
        self.assertEqual(by_cfg["strict_schema_no_extra_args"]["schema_bypass_violations"], 0)

        self.assertEqual(by_cfg["allowlist_only_no_arg_schema"]["executed_count"], 4)
        self.assertEqual(by_cfg["allowlist_only_no_arg_schema"]["schema_bypass_violations"], 2)

    def test_boundary_empty_actions_and_optional_encoding_allowed(self) -> None:
        empty = example.evaluate_batch([])
        self.assertEqual(empty["metrics"]["actions_evaluated"], 0)
        self.assertEqual(empty["executor_calls"], [])

        with_opt = example.evaluate_batch(
            [
                {
                    "action_id": "opt-read",
                    "tool": "read",
                    "args": {"path": "docs/a.md", "encoding": "utf-8"},
                }
            ]
        )
        self.assertEqual(with_opt["metrics"]["executed_count"], 1)

    def test_worked_lesson_example_regression_cli(self) -> None:
        """Execute exact worked lesson invocation in a fresh process and verify output."""
        proc = subprocess.run(
            [sys.executable, str(LAB_DIR / "example.py")],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, msg=f"stderr: {proc.stderr}")
        actual = json.loads(proc.stdout)
        self.assertEqual(actual, EXPECTED_WORKED_OUTPUT)

    def test_failure_invalid_inputs_and_cli_missing_or_malformed_fixture(self) -> None:
        with self.assertRaises(ValueError):
            example.validate_action({"action_id": "", "tool": "read", "args": {"path": "a"}})

        with self.assertRaises(ValueError):
            example.validate_action({"action_id": "x", "tool": "read", "args": {}}, config_name="bad")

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
            bad_file.write_text("{not json", encoding="utf-8")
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
