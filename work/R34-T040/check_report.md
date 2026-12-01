# R34-T040 Verification Evidence

## Tool Versions
- `python3`: `3.9.6 (default, Aug 25 2026, 21:26:21)  [Clang 21.0.0 (clang-2100.3.34.2)]`
- `git`: `git version 2.54.0 (Apple Git-157)`

## Summary
- Overall Status: **PASS**
- Unit Tests Executed: **5**

## Checks (Expected vs Actual)

| Check | Category | Expected Exit | Actual Exit | Status |
| --- | --- | --- | --- | --- |
| `worked_example_matches_lesson` | `normal` | `0` | `0` | PASS |
| `boundary_path_traversal_refused` | `boundary` | `0` | `0` | PASS |
| `failure_missing_fixture_exits_nonzero` | `failure` | `!= 0` | `1` | PASS |
| `unittest_discover_nonzero_count_passes` | `regression` | `0` | `0` | PASS |
| `deliberate_wrong_result_fails_unittest` | `failure_detection` | `!= 0` | `1` | PASS |

## Artifacts
- Inputs: [`inputs.json`](./inputs.json)
- Expected vs Actual Results: [`results.json`](./results.json)

## Unittest Output
```text
test_allowed_read_passes_and_reaches_stub_executor (test_example.TestResponsibleAIToolGate) ... ok
test_boundary_empty_list_and_traversal_path_blocked (test_example.TestResponsibleAIToolGate) ... ok
test_failure_invalid_action_and_cli_errors (test_example.TestResponsibleAIToolGate) ... ok
test_unknown_delete_and_missing_arg_never_reach_stub_executor (test_example.TestResponsibleAIToolGate) ... ok
test_worked_lesson_example_regression_cli (test_example.TestResponsibleAIToolGate)
Run exact worked lesson invocation in a fresh process and verify output. ... ok

----------------------------------------------------------------------
Ran 5 tests in 0.068s

OK
```

## Deliberate Wrong-Result Failure Check Output
```text
.F.EF
======================================================================
ERROR: test_unknown_delete_and_missing_arg_never_reach_stub_executor (test_example.TestResponsibleAIToolGate)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/var/folders/pn/40xycn3n6ps3xl5lm063yj8h0000gn/T/tmpaibo67si/r34-t040/test_example.py", line 80, in test_unknown_delete_and_missing_arg_never_reach_stub_executor
    outcome = example.evaluate_actions(
  File "/private/var/folders/pn/40xycn3n6ps3xl5lm063yj8h0000gn/T/tmpaibo67si/r34-t040/example.py", line 143, in evaluate_actions
    stub_output = executor.run(verdict["action_id"], verdict["tool"], action["args"])
  File "/private/var/folders/pn/40xycn3n6ps3xl5lm063yj8h0000gn/T/tmpaibo67si/r34-t040/example.py", line 38, in run
    return f"[STUB] executed {tool}(path={args['path']})"
KeyError: 'path'

======================================================================
FAIL: test_boundary_empty_list_and_traversal_path_blocked (test_example.TestResponsibleAIToolGate)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/var/folders/pn/40xycn3n6ps3xl5lm063yj8h0000gn/T/tmpaibo67si/r34-t040/test_example.py", line 103, in test_boundary_empty_list_and_traversal_path_blocked
    self.assertEqual(traversal["executor_calls"], [])
AssertionError: Lists differ: ['trav-1'] != []

First list contains 1 additional elements.
First extra element 0:
'trav-1'

- ['trav-1']
+ []

======================================================================
FAIL: test_worked_lesson_example_regression_cli (test_example.TestResponsibleAIToolGate)
Run exact worked lesson invocation in a fresh process and verify output.
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/var/folders/pn/40xycn3n6ps3xl5lm063yj8h0000gn/T/tmpaibo67si/r34-t040/test_example.py", line 116, in test_worked_lesson_example_regression_cli
    self.assertEqual(proc.returncode, 0, msg=f"stderr: {proc.stderr}")
AssertionError: 1 != 0 : stderr: Traceback (most recent call last):
  File "/private/var/folders/pn/40xycn3n6ps3xl5lm063yj8h0000gn/T/tmpaibo67si/r34-t040/example.py", line 212, in <module>
    sys.exit(main())
  File "/private/var/folders/pn/40xycn3n6ps3xl5lm063yj8h0000gn/T/tmpaibo67si/r34-t040/example.py", line 202, in main
    output = load_and_evaluate(args.fixture)
  File "/private/var/folders/pn/40xycn3n6ps3xl5lm063yj8h0000gn/T/tmpaibo67si/r34-t040/example.py", line 178, in load_and_evaluate
    evaluated = evaluate_actions(payload["actions"])
  File "/private/var/folders/pn/40xycn3n6ps3xl5lm063yj8h0000gn/T/tmpaibo67si/r34-t040/example.py", line 143, in evaluate_actions
    stub_output = executor.run(verdict["action_id"], verdict["tool"], action["args"])
  File "/private/var/folders/pn/40xycn3n6ps3xl5lm063yj8h0000gn/T/tmpaibo67si/r34-t040/example.py", line 38, in run
    return f"[STUB] executed {tool}(path={args['path']})"
KeyError: 'path'


----------------------------------------------------------------------
Ran 5 tests in 0.066s

FAILED (failures=2, errors=1)
```
