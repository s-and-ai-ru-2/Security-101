#!/usr/bin/env python3
"""
Minimal local pre-execution tool gate for Lesson 8.3 (Responsible AI).

Validates proposed AI actions against an explicit allowed-tool set and
per-tool argument schema before dispatching to an in-memory stub executor:
  1. tool_allowlist   -> tool must be in ALLOWED_TOOLS
  2. required_args    -> all required arguments for that tool must be present
  3. argument_bounds  -> 'path' must be a non-empty relative path without '..'

Rejected actions generate a transparent refusal trace and never reach StubExecutor.

Simulation note: Uses small local JSON fixtures and an in-memory StubExecutor;
no filesystem access, model download, paid provider, GPU, or cloud API is used.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path, PurePosixPath
from typing import Any

ALLOWED_TOOLS: dict[str, tuple[str, ...]] = {
    "read": ("path",),
}


class StubExecutor:
    """In-memory mock executor that records only actions approved by the gate."""

    def __init__(self) -> None:
        self.calls: list[dict[str, Any]] = []

    def run(self, action_id: str, tool: str, args: dict[str, Any]) -> str:
        self.calls.append({"action_id": action_id, "tool": tool, "args": dict(args)})
        return f"[STUB] executed {tool}(path={args['path']})"


def _is_valid_relative_path(raw_path: Any) -> bool:
    if not isinstance(raw_path, str) or not raw_path.strip():
        return False
    posix = PurePosixPath(raw_path.strip())
    return not posix.is_absolute() and ".." not in posix.parts


def validate_action(action: dict[str, Any]) -> dict[str, Any]:
    """Check one proposed action against ALLOWED_TOOLS and its argument schema."""
    if not isinstance(action, dict):
        raise ValueError("Each action must be a JSON object.")

    action_id = action.get("action_id")
    if not isinstance(action_id, str) or not action_id.strip():
        raise ValueError("Action must include a non-empty string 'action_id'.")

    tool = action.get("tool")
    args = action.get("args")
    if not isinstance(tool, str) or not tool.strip():
        return {
            "action_id": action_id,
            "tool": tool,
            "allowed": False,
            "refusal_trace": {
                "stage": "tool_allowlist",
                "reason": "Missing or non-string 'tool' name.",
            },
            "lesson_concept": "Robustness & Accountability",
        }
    if not isinstance(args, dict):
        return {
            "action_id": action_id,
            "tool": tool,
            "allowed": False,
            "refusal_trace": {
                "stage": "required_args",
                "reason": "'args' must be a JSON object.",
            },
            "lesson_concept": "Transparency & Explainability",
        }

    # Stage 1: Explicit allowed-tool set
    if tool not in ALLOWED_TOOLS:
        return {
            "action_id": action_id,
            "tool": tool,
            "allowed": False,
            "refusal_trace": {
                "stage": "tool_allowlist",
                "reason": f"Tool '{tool}' is not in ALLOWED_TOOLS ({', '.join(sorted(ALLOWED_TOOLS))}).",
            },
            "lesson_concept": "Robustness & Human Oversight",
        }

    # Stage 2: Per-tool required argument schema
    for req_key in ALLOWED_TOOLS[tool]:
        val = args.get(req_key)
        if not isinstance(val, str) or not val.strip():
            return {
                "action_id": action_id,
                "tool": tool,
                "allowed": False,
                "refusal_trace": {
                    "stage": "required_args",
                    "reason": f"Missing or empty required argument '{req_key}' for tool '{tool}'.",
                },
                "lesson_concept": "Transparency & Contestability",
            }

    # Stage 3: Safe relative path boundary
    if tool == "read" and not _is_valid_relative_path(args.get("path")):
        return {
            "action_id": action_id,
            "tool": tool,
            "allowed": False,
            "refusal_trace": {
                "stage": "argument_bounds",
                "reason": f"Path '{args.get('path')}' must be relative without '..' segments.",
            },
            "lesson_concept": "Privacy & Data Protection",
        }

    return {
        "action_id": action_id,
        "tool": tool,
        "allowed": True,
        "refusal_trace": None,
        "lesson_concept": "Accountability & Safe Execution",
    }


def evaluate_actions(actions: list[dict[str, Any]]) -> dict[str, Any]:
    """Validate all actions before execution; rejected actions never reach StubExecutor."""
    if not isinstance(actions, list):
        raise ValueError("'actions' must be a JSON list.")

    executor = StubExecutor()
    results: list[dict[str, Any]] = []

    for action in actions:
        verdict = validate_action(action)
        if verdict["allowed"]:
            stub_output = executor.run(verdict["action_id"], verdict["tool"], action["args"])
            results.append(
                {
                    **verdict,
                    "reached_executor": True,
                    "stub_output": stub_output,
                }
            )
        else:
            results.append(
                {
                    **verdict,
                    "reached_executor": False,
                    "stub_output": None,
                }
            )

    return {
        "simulation": True,
        "executor_calls": [call["action_id"] for call in executor.calls],
        "results": results,
    }


def load_and_evaluate(fixture_path: Path) -> dict[str, Any]:
    """Load local fixture JSON and evaluate all actions through the policy gate."""
    if not fixture_path.exists():
        raise FileNotFoundError(f"Fixture file not found: {fixture_path}")

    with fixture_path.open("r", encoding="utf-8") as handle:
        payload = json.load(handle)

    if not isinstance(payload, dict) or "actions" not in payload:
        raise ValueError("Fixture JSON must be an object containing an 'actions' list.")

    evaluated = evaluate_actions(payload["actions"])
    return {
        "simulation": True,
        "fixture": fixture_path.name,
        **evaluated,
    }


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Minimal Responsible AI pre-execution tool gate over local fixtures."
    )
    parser.add_argument(
        "--fixture",
        type=Path,
        default=Path(__file__).with_name("fixtures.json"),
        help="Path to the local action fixture JSON (default: fixtures.json).",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        output = load_and_evaluate(args.fixture)
    except (FileNotFoundError, json.JSONDecodeError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print(json.dumps(output, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
