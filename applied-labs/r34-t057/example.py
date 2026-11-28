"""
Applied Lab R34-T057 — Typed tool dispatch: scenario assessment
Lesson: 8.2 AI security capabilities (Module 8: AI Security)

This module implements a minimal local tool-dispatch contract that mirrors
the security concerns raised by AI tool use (MCP-style dispatch):

  - An explicit allowlist gates which tool names may be called.
  - Argument schema validation rejects non-numeric or missing arguments.
  - Every outcome — success or failure — is returned as a structured
    JSON-serialisable envelope; no exception propagates to the caller.
  - A failed dispatch cannot silently execute another tool
    (the envelope carries an "error" field; callers must inspect it).

Contract
--------
  add(2, 3)        → {"result": 5,  "error": null}
  multiply(2, 3)   → {"result": 6,  "error": null}
  unknown("foo")   → {"result": null, "error": "unknown tool: 'foo'"}
  add("x", 3)      → {"result": null, "error": "argument 'a' must be numeric ..."}

This is a local contract fixture, not a full MCP transport implementation.
No model download, paid provider, GPU or physical device is required.

Scenario-assessment questions (contribution focus — R34-T057)
--------------------------------------------------------------
Three applied questions about this dispatcher are answered and checked
in test_example.py::TestScenarioAssessment.

  Q1 (Predict an output):
    What does dispatch({"tool": "add", "args": {"a": 0, "b": -5}}) return?
    Rationale: zero and negative integers are valid numbers; the result is -5.
    Check: assert result["result"] == -5 and result["error"] is None.

  Q2 (Diagnose a failure):
    Why does dispatch({"tool": "add", "args": {"a": "2", "b": 3}}) fail?
    Rationale: "2" is a string, not numeric; the validator rejects it before
    the tool executes.  The error field names the offending argument.
    Check: assert "error" key is non-null and mentions argument 'a'.

  Q3 (Choose a boundary policy):
    Should dispatch({"tool": "add", "args": {"a": 1e308, "b": 1e308}}) be
    allowed or blocked?
    Rationale: the result overflows to float('inf'), which is not a finite
    number and cannot safely be serialised as JSON.  A correct boundary
    policy rejects it with a structured error rather than returning inf.
    Check: assert result["error"] is not None when the result is non-finite.

Simulation note: dispatch executes Python arithmetic only. No AI model,
external API, paid provider, GPU or physical device is involved.
"""

from __future__ import annotations

import json
import math
from typing import Any

# ---------------------------------------------------------------------------
# Tool registry — allowlist
# ---------------------------------------------------------------------------

def _tool_add(a: float, b: float) -> float:
    return a + b


def _tool_multiply(a: float, b: float) -> float:
    return a * b


_TOOL_REGISTRY: dict[str, Any] = {
    "add":      _tool_add,
    "multiply": _tool_multiply,
}

# ---------------------------------------------------------------------------
# Argument schema
# ---------------------------------------------------------------------------

_TOOL_SCHEMA: dict[str, list[str]] = {
    "add":      ["a", "b"],
    "multiply": ["a", "b"],
}

# ---------------------------------------------------------------------------
# Structured response envelope
# ---------------------------------------------------------------------------

def _ok(result: float) -> dict[str, Any]:
    return {"result": result, "error": None}


def _err(message: str) -> dict[str, Any]:
    return {"result": None, "error": message}

# ---------------------------------------------------------------------------
# Dispatcher
# ---------------------------------------------------------------------------

def dispatch(call: dict[str, Any]) -> dict[str, Any]:
    """
    Dispatch a tool call expressed as a plain dict.

    Expected shape:
        {"tool": "<name>", "args": {"a": <number>, "b": <number>}}

    Returns a structured envelope:
        {"result": <value> | null, "error": null | "<message>"}

    Rules enforced:
      1. "tool" field must be present and in the allowlist.
      2. All required arguments must be present.
      3. Every argument value must be an int or float (not a string, bool, etc.).
      4. The numeric result must be finite; infinity / NaN is blocked.
      5. A failed call cannot execute another tool — the error envelope is
         returned immediately without touching any tool function.
    """
    # Rule 1 — tool name present and allowlisted
    tool_name = call.get("tool")
    if not isinstance(tool_name, str) or not tool_name.strip():
        return _err("missing or invalid 'tool' field")
    tool_name = tool_name.strip()
    if tool_name not in _TOOL_REGISTRY:
        return _err(f"unknown tool: {tool_name!r}")

    fn      = _TOOL_REGISTRY[tool_name]
    schema  = _TOOL_SCHEMA[tool_name]
    args    = call.get("args", {})

    if not isinstance(args, dict):
        return _err("'args' must be a JSON object")

    # Rule 2 & 3 — required arguments present and numeric
    parsed: dict[str, float] = {}
    for param in schema:
        if param not in args:
            return _err(f"missing required argument: '{param}'")
        val = args[param]
        # booleans are a subclass of int in Python — reject them explicitly
        if isinstance(val, bool) or not isinstance(val, (int, float)):
            return _err(
                f"argument '{param}' must be numeric (int or float), "
                f"got {type(val).__name__!r}: {val!r}"
            )
        parsed[param] = float(val)

    # Execute the tool
    try:
        result = fn(**parsed)
    except Exception as exc:                   # defensive catch
        return _err(f"tool execution error: {exc}")

    # Rule 4 — finite result only
    if not math.isfinite(result):
        return _err(
            f"tool '{tool_name}' returned a non-finite value "
            f"({result!r}); result rejected by boundary policy"
        )

    return _ok(result)


def dispatch_json(raw: str) -> str:
    """
    Parse *raw* as JSON, dispatch, and return the envelope as a JSON string.
    Malformed JSON is itself a structured error.
    """
    try:
        call = json.loads(raw)
    except json.JSONDecodeError as exc:
        return json.dumps(_err(f"JSON parse error: {exc}"))
    if not isinstance(call, dict):
        return json.dumps(_err("call must be a JSON object"))
    return json.dumps(dispatch(call))


# ---------------------------------------------------------------------------
# Fixture calls used in the README / lesson link
# ---------------------------------------------------------------------------

FIXTURE_CALLS: list[dict[str, Any]] = [
    {"tool": "add",      "args": {"a": 2,   "b": 3}},   # → 5
    {"tool": "multiply", "args": {"a": 2,   "b": 3}},   # → 6
    {"tool": "unknown",  "args": {"a": 1,   "b": 2}},   # unknown tool
    {"tool": "add",      "args": {"a": "x", "b": 3}},   # string arg
]


# ---------------------------------------------------------------------------
# CLI entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print("=" * 65)
    print("Typed tool dispatch — scenario assessment (R34-T057)")
    print("Lesson: 8.2 AI security capabilities")
    print("=" * 65)
    print()
    print("Dispatcher: local allowlist + numeric validation + finite-result check.")
    print("Simulation: Python arithmetic only. No AI model or external service.")
    print()

    for call in FIXTURE_CALLS:
        result = dispatch(call)
        tool   = call["tool"]
        args   = call.get("args", {})
        label  = f"{tool}({', '.join(f'{k}={v!r}' for k, v in args.items())})"
        if result["error"] is None:
            print(f"  OK    {label:<40} → result={result['result']}")
        else:
            print(f"  ERROR {label:<40} → error={result['error']!r}")

    print()
    print("Scenario-assessment questions:")
    print()

    # Q1
    q1 = dispatch({"tool": "add", "args": {"a": 0, "b": -5}})
    print(f"  Q1 (predict output) add(0, -5)       → result={q1['result']}  "
          f"error={q1['error']}")

    # Q2
    q2 = dispatch({"tool": "add", "args": {"a": "2", "b": 3}})
    print(f"  Q2 (diagnose fail)  add('2', 3)      → result={q2['result']}  "
          f"error={q2['error']!r}")

    # Q3
    import sys
    big = float("1e308")
    q3 = dispatch({"tool": "add", "args": {"a": big, "b": big}})
    print(f"  Q3 (boundary policy) add(1e308,1e308) → result={q3['result']}  "
          f"error={q3['error']!r}")
    print()
    print("All three questions have executable checks in test_example.py.")
