# Applied Lab R34-T039: Local Tool-Policy Gate & Stub Executor

This local lab extends [8.1 AI security key concepts.md](../../8.1%20AI%20security%20key%20concepts.md) by enforcing an explicit allowed-tool set and per-tool argument schema before dispatching proposed actions to an in-memory stub executor.

> **Simulation Notice:** This is a **deterministic local simulation** backed by `fixtures.json` and an in-memory `StubExecutor`. It performs no file writes/reads, no model downloads, no cloud calls, and makes no claims about real-world LLM accuracy or hardware performance.

## Contract

- Allowed `read` with a valid relative `path` passes and reaches `StubExecutor`.
- Unknown `delete` tool is rejected at `tool_allowlist` and never reaches `StubExecutor`.
- Missing/empty required `path` argument is rejected at `required_arguments` and never reaches `StubExecutor`.
- Compares three controlled gate configurations (`allowlist_plus_required_args`, `strict_schema_no_extra_args`, `allowlist_only_no_arg_schema`) on execution counts and schema-bypass violations.

## Prerequisite Tools

- `python3` (Python 3.9+ standard library only; zero external dependencies)

## Exact Invocation

From the repository root:

```bash
python3 ./applied-labs/r34-t039/example.py
```

## Regression Test Invocation

```bash
python3 -m unittest discover -s ./applied-labs/r34-t039 -p "test_*.py"
```
