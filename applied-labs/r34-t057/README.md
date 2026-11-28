# Applied Lab R34-T057 — Typed tool dispatch: scenario assessment

**Lesson:** 8.2 AI security capabilities · Module 8: AI Security  
**Task:** R34-T057 · Scenario assessment  
**Student:** Aditya Sharma (2601010012)

---

## What this lab does

This lab implements a minimal local tool-dispatch contract that mirrors the
security concerns raised by AI systems that call external tools (MCP-style
function calling). It demonstrates three security controls:

1. **Allowlist** — only tools named in `_TOOL_REGISTRY` may be called.
2. **Argument validation** — every argument must be an `int` or `float`;
   strings, booleans, and `None` are rejected before the tool executes.
3. **Finite-result policy** — results that overflow to `inf` or `NaN` are
   rejected; they cannot be serialised as standard JSON and must not be
   returned to a downstream model or system.

Every outcome — success or failure — is returned as a structured envelope:

```json
{"result": <value or null>, "error": <null or "message">}
```

A failed call cannot silently execute another tool; the envelope is returned
immediately with `result: null`.

This is a **local contract fixture**, not a full MCP transport implementation.

---

## Contract

| Call | Expected result |
|---|---|
| `add(2, 3)` | `{"result": 5, "error": null}` |
| `multiply(2, 3)` | `{"result": 6, "error": null}` |
| `unknown(1, 2)` | `{"result": null, "error": "unknown tool: 'unknown'"}` |
| `add("x", 3)` | `{"result": null, "error": "argument 'a' must be numeric..."}` |

---

## Scenario-assessment questions (contribution focus)

### Q1 — Predict an output

**Question:** What does `dispatch({"tool":"add","args":{"a":0,"b":-5}})` return?

**Rationale:** `0` and `-5` are both valid integers. They are numeric, finite,
and present. The dispatcher accepts them, computes `0 + (−5) = −5`, and
returns a success envelope. Negative numbers and zero are not boundary
violations; only non-numeric types and non-finite results are rejected.

**Answer:** `{"result": -5, "error": null}`

**Executable check:** `test_example.TestScenarioAssessment.test_q1_add_zero_and_negative_predicts_minus_five`

---

### Q2 — Diagnose a failure

**Question:** Why does `dispatch({"tool":"add","args":{"a":"2","b":3}})` fail?

**Rationale:** `"2"` is a `str`, not an `int` or `float`. The argument
validator calls `isinstance(val, (int, float))` and rejects booleans
explicitly. The string `"2"` fails this check even though it looks like a
number — type safety is enforced before the tool ever executes. The error
message names the offending argument (`'a'`) so the caller can diagnose it.

**Answer:** `{"result": null, "error": "argument 'a' must be numeric (int or float), got 'str': '2'"}`

**Executable check:** `test_example.TestScenarioAssessment.test_q2_string_arg_a_causes_named_error`

---

### Q3 — Choose a boundary policy

**Question:** Should `dispatch({"tool":"add","args":{"a":1e308,"b":1e308}})` be allowed or blocked?

**Rationale:** `1e308 + 1e308 = float('inf')` in IEEE 754 double precision.
`inf` is not a finite JSON number; `json.dumps` raises `ValueError` for it.
Returning `inf` to a downstream model or system risks silent data corruption
or a crash. The correct boundary policy **blocks** non-finite results with a
structured error. This mirrors the AI-security principle that tool outputs
must be validated before being handed back.

**Answer:** Block — `{"result": null, "error": "tool 'add' returned a non-finite value (inf); result rejected by boundary policy"}`

**Executable check:** `test_example.TestScenarioAssessment.test_q3_overflow_to_inf_is_blocked`

---

## How to run

**Prerequisites:** Python 3 standard library. No `pip install`, model download,
GPU or external service required.

```bash
# From the repository root:

# Run the tests
python3 -m unittest discover -s ./applied-labs/r34-t057 -p "test_*.py" -v

# Run the CLI example
python3 applied-labs/r34-t057/example.py
```

### Expected test output

```
Ran 41 tests in 0.001s
OK
```

The test runner exits non-zero if any assertion fails.

### Expected CLI output

```
  OK    add(a=2, b=3)       → result=5.0
  OK    multiply(a=2, b=3)  → result=6.0
  ERROR unknown(a=1, b=2)   → error="unknown tool: 'unknown'"
  ERROR add(a='x', b=3)     → error="argument 'a' must be numeric..."

  Q1 add(0, -5)        → result=-5.0  error=None
  Q2 add('2', 3)       → result=None  error="argument 'a' must be numeric..."
  Q3 add(1e308,1e308)  → result=None  error="...non-finite value (inf)..."
```

---

## Simulation / mock disclosure

The dispatcher executes Python arithmetic only (`a + b`, `a * b`). No AI
model, external API, paid provider, GPU or physical device is involved.
No claim is made about real MCP transport, cloud-service behaviour or
trained-model performance.

---

## Scope and limitations

- Only `add` and `multiply` are registered; the allowlist is intentionally minimal.
- IPv6 / Unicode tool names, nested argument objects and streaming responses are
  not modelled.
- This is not a full MCP transport implementation; there is no network socket,
  authentication or session management.

---

## Files

| File | Purpose |
|---|---|
| `example.py` | Dispatcher — allowlist, validation, envelope, three Q&A |
| `test_example.py` | 41 tests — contract, isolation, Q1/Q2/Q3, boundary, envelope, sensitivity |
| `README.md` | This file |

Evidence (inputs, expected vs actual, tool versions): `work/R34-T057/run_output.txt`
