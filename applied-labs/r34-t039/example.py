#!/usr/bin/env python3
"""
Deterministic local tool-policy gate & stub executor for Lesson 8.1 (AI security key concepts).

Evaluates proposed AI-agent tool calls against an explicit allowed-tool set and
per-tool argument schema in a fixed validation order before dispatching to a
stub executor. Rejected actions produce a refusal trace and never reach the
stub executor.

Simulation note: Uses small local JSON fixtures, a static schema dict, and an
in-memory stub executor (no disk reads, no model download, no cloud API, no GPU).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path, PurePosixPath
from typing import Any

TOOL_SCHEMAS: dict[str, dict[str, Any]] = {
    "read": {
        "required_args": ("path",),
        "optional_args": ("encoding",),
    },
    "search": {
        "required_args": ("query",),
        "optional_args": ("limit",),
    },
}

VALID_CONFIGS: tuple[str, ...] = (
    "allowlist_plus_required_args",
    "strict_schema_no_extra_args",
    "allowlist_only_no_arg_schema",
)


class StubExecutor:
    """In-memory mock/stub executor recording only actions that pass the gate."""

    def __init__(self) -> None:
        self.calls: list[dict[str, Any]] = []

    def execute(self, action_id: str, tool: str, args: dict[str, Any]) -> dict[str, Any]:
        record = {
            "action_id": action_id,
            "tool": tool,
            "args": dict(args),
            "stub_output": f"[STUB EXECUTED] {tool}({json.dumps(args, sort_keys=True)})",
        }
        self.calls.append(record)
        return record


def _validate_safe_relative_path(raw_path: Any) -> str | None:
    if not isinstance(raw_path, str) or not raw_path.strip():
        return "Argument 'path' must be a non-empty string."
    cleaned = raw_path.strip()
    posix = PurePosixPath(cleaned)
    if posix.is_absolute() or ".." in posix.parts:
        return f"Path '{cleaned}' violates relative safe-path boundary (no leading '/' or '..')."
    return None


def validate_action(
    action: dict[str, Any],
    config_name: str = "strict_schema_no_extra_args",
    allowed_tools: dict[str, dict[str, Any]] = TOOL_SCHEMAS,
) -> dict[str, Any]:
    """Validate one proposed action in strict stage order without executing it."""
    if config_name not in VALID_CONFIGS:
        raise ValueError(
            f"Unsupported config '{config_name}'. Expected one of: {', '.join(VALID_CONFIGS)}."
        )
    if not isinstance(action, dict):
        raise ValueError("Each proposed action must be a JSON object.")

    action_id = action.get("action_id")
    if not isinstance(action_id, str) or not action_id.strip():
        raise ValueError("Each action must include a non-empty string 'action_id'.")

    tool = action.get("tool")
    args = action.get("args")
    if not isinstance(tool, str) or not tool.strip():
        return {
            "action_id": action_id,
            "tool": tool,
            "allowed": False,
            "failed_stage": "tool_allowlist",
            "reason": "Missing or non-string 'tool' name.",
            "stages_passed": [],
        }
    if not isinstance(args, dict):
        return {
            "action_id": action_id,
            "tool": tool,
            "allowed": False,
            "failed_stage": "argument_structure",
            "reason": "'args' must be a JSON object.",
            "stages_passed": [],
        }

    stages_passed: list[str] = []

    # Stage 1: Explicit allowed-tool set
    if tool not in allowed_tools:
        return {
            "action_id": action_id,
            "tool": tool,
            "allowed": False,
            "failed_stage": "tool_allowlist",
            "reason": f"Tool '{tool}' is not in allowed_tools ({', '.join(sorted(allowed_tools))}).",
            "stages_passed": stages_passed,
        }
    stages_passed.append("tool_allowlist")

    if config_name == "allowlist_only_no_arg_schema":
        return {
            "action_id": action_id,
            "tool": tool,
            "allowed": True,
            "failed_stage": None,
            "reason": "Allowed under allowlist-only config (argument schema skipped).",
            "stages_passed": stages_passed,
        }

    schema = allowed_tools[tool]
    required_args: tuple[str, ...] = tuple(schema.get("required_args", ()))
    optional_args: tuple[str, ...] = tuple(schema.get("optional_args", ()))

    # Stage 2: Per-tool required arguments
    for req_key in required_args:
        val = args.get(req_key)
        if not isinstance(val, str) or not val.strip():
            return {
                "action_id": action_id,
                "tool": tool,
                "allowed": False,
                "failed_stage": "required_arguments",
                "reason": f"Missing or empty required argument '{req_key}' for tool '{tool}'.",
                "stages_passed": stages_passed,
            }
    stages_passed.append("required_arguments")

    # Stage 3: Per-tool argument value bounds (safe relative path for 'read')
    if tool == "read":
        path_err = _validate_safe_relative_path(args.get("path"))
        if path_err is not None:
            return {
                "action_id": action_id,
                "tool": tool,
                "allowed": False,
                "failed_stage": "argument_validation",
                "reason": path_err,
                "stages_passed": stages_passed,
            }
    stages_passed.append("argument_validation")

    # Stage 4: Strict schema check (reject unexpected arguments)
    if config_name == "strict_schema_no_extra_args":
        permitted_keys = set(required_args) | set(optional_args)
        extra_keys = sorted(set(args.keys()) - permitted_keys)
        if extra_keys:
            return {
                "action_id": action_id,
                "tool": tool,
                "allowed": False,
                "failed_stage": "unexpected_arguments",
                "reason": f"Unexpected argument(s) for tool '{tool}': {', '.join(extra_keys)}.",
                "stages_passed": stages_passed,
            }
        stages_passed.append("unexpected_arguments")

    return {
        "action_id": action_id,
        "tool": tool,
        "allowed": True,
        "failed_stage": None,
        "reason": "Passed all policy gate checks.",
        "stages_passed": stages_passed,
    }


def evaluate_batch(
    actions: list[dict[str, Any]],
    config_name: str = "strict_schema_no_extra_args",
) -> dict[str, Any]:
    """Validate actions before dispatch; rejected actions never reach StubExecutor."""
    if not isinstance(actions, list):
        raise ValueError("'actions' must be a JSON list.")

    executor = StubExecutor()
    decisions: list[dict[str, Any]] = []
    contract_violations = 0

    for action in actions:
        verdict = validate_action(action, config_name=config_name)
        if verdict["allowed"]:
            # Track whether allowlist-only let an invalid schema slip to execution
            strict_check = validate_action(action, config_name="allowlist_plus_required_args")
            if not strict_check["allowed"]:
                contract_violations += 1
            exec_res = executor.execute(verdict["action_id"], verdict["tool"], action["args"])
            decisions.append(
                {
                    **verdict,
                    "reached_executor": True,
                    "stub_output": exec_res["stub_output"],
                }
            )
        else:
            decisions.append(
                {
                    **verdict,
                    "reached_executor": False,
                    "refusal_trace": {
                        "stage": verdict["failed_stage"],
                        "reason": verdict["reason"],
                    },
                }
            )

    executed_count = len(executor.calls)
    refused_count = len(decisions) - executed_count
    return {
        "simulation": True,
        "config": config_name,
        "metrics": {
            "actions_evaluated": len(decisions),
            "executed_count": executed_count,
            "refused_count": refused_count,
            "rejected_reaching_executor": 0,
            "schema_bypass_violations": contract_violations,
        },
        "executor_calls": [c["action_id"] for c in executor.calls],
        "decisions": decisions,
    }


def compare_configurations(actions: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Compare all three controlled gate configurations on the same local action batch."""
    trade_offs = {
        "allowlist_plus_required_args": (
            "Enforces allowlist, required args, and path bounds while permitting extra kwargs; "
            "low friction for optional metadata, weaker against unexpected parameter injection."
        ),
        "strict_schema_no_extra_args": (
            "Enforces allowlist, required args, path bounds, and closed arg schemas; "
            "0 schema-bypass violations and blocks unexpected kwargs at the cost of rejecting unmodeled fields."
        ),
        "allowlist_only_no_arg_schema": (
            "Checks only the tool name and skips per-tool argument schemas; "
            "misses missing required args and path traversal before stub execution."
        ),
    }

    comparison: list[dict[str, Any]] = []
    for cfg in VALID_CONFIGS:
        run_res = evaluate_batch(actions, config_name=cfg)
        comparison.append(
            {
                "config": cfg,
                **run_res["metrics"],
                "executor_calls": run_res["executor_calls"],
                "trade_off": trade_offs[cfg],
            }
        )
    return comparison


def load_and_run(
    fixture_path: Path,
    config_name: str = "strict_schema_no_extra_args",
) -> dict[str, Any]:
    """Load local fixture actions, run the primary policy gate, and compare 3 configs."""
    if not fixture_path.exists():
        raise FileNotFoundError(f"Fixture file not found: {fixture_path}")

    with fixture_path.open("r", encoding="utf-8") as handle:
        payload = json.load(handle)

    if not isinstance(payload, dict) or "actions" not in payload:
        raise ValueError("Fixture JSON must be an object containing an 'actions' list.")

    primary = evaluate_batch(payload["actions"], config_name=config_name)
    comparison = compare_configurations(payload["actions"])
    return {
        "simulation": True,
        "fixture": fixture_path.name,
        "primary_run": primary,
        "configuration_comparison": comparison,
    }


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Evaluate proposed AI-agent actions against a tool allowlist and argument schema."
    )
    parser.add_argument(
        "--fixture",
        type=Path,
        default=Path(__file__).with_name("fixtures.json"),
        help="Path to the local action fixture JSON (default: fixtures.json).",
    )
    parser.add_argument(
        "--config",
        choices=VALID_CONFIGS,
        default="strict_schema_no_extra_args",
        help="Primary gate configuration to evaluate (default: strict_schema_no_extra_args).",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        output = load_and_run(args.fixture, config_name=args.config)
    except (FileNotFoundError, json.JSONDecodeError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print(json.dumps(output, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
