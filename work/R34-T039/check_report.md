# R34-T039 Verification Evidence

## Tool Versions
- `python3`: `3.9.6 (default, Aug 25 2026, 21:26:21)  [Clang 21.0.0 (clang-2100.3.34.2)]`
- `git`: `git version 2.54.0 (Apple Git-157)`

## Summary
- Overall Status: **PASS**
- Unit Tests Executed: **6**

## Checks (Expected vs Actual)

| Check | Category | Expected Exit | Actual Exit | Status |
| --- | --- | --- | --- | --- |
| `worked_example_matches_lesson` | `normal_and_comparison` | `0` | `0` | PASS |
| `boundary_empty_actions_cli` | `boundary` | `0` | `0` | PASS |
| `failure_missing_fixture_exits_nonzero` | `failure` | `!= 0` | `1` | PASS |
| `failure_invalid_config_exits_nonzero` | `failure` | `!= 0` | `2` | PASS |
| `unittest_discover_nonzero_count_passes` | `regression` | `0` | `0` | PASS |
| `deliberate_wrong_result_fails_unittest` | `failure_detection` | `!= 0` | `1` | PASS |

## Artifacts
- Inputs: [`inputs.json`](./inputs.json)
- Expected vs Actual Results: [`results.json`](./results.json)

## Unittest Output
```text
test_allowed_read_passes_and_reaches_stub_executor (test_example.TestToolPolicyGate) ... ok
test_boundary_empty_actions_and_optional_encoding_allowed (test_example.TestToolPolicyGate) ... ok
test_failure_invalid_inputs_and_cli_missing_or_malformed_fixture (test_example.TestToolPolicyGate) ... ok
test_three_controlled_configurations_comparison (test_example.TestToolPolicyGate) ... ok
test_unknown_delete_tool_and_missing_arg_never_reach_stub_executor (test_example.TestToolPolicyGate) ... ok
test_worked_lesson_example_regression_cli (test_example.TestToolPolicyGate)
Execute exact worked lesson invocation in a fresh process and verify output. ... ok

----------------------------------------------------------------------
Ran 6 tests in 0.076s

OK
```

## Deliberate Wrong-Result Failure Check Output
```text
...EEF
======================================================================
ERROR: test_three_controlled_configurations_comparison (test_example.TestToolPolicyGate)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/var/folders/pn/40xycn3n6ps3xl5lm063yj8h0000gn/T/tmpmk9ig6no/r34-t039/test_example.py", line 176, in test_three_controlled_configurations_comparison
    comparison = example.compare_configurations(actions)
  File "/private/var/folders/pn/40xycn3n6ps3xl5lm063yj8h0000gn/T/tmpmk9ig6no/r34-t039/example.py", line 261, in compare_configurations
    run_res = evaluate_batch(actions, config_name=cfg)
  File "/private/var/folders/pn/40xycn3n6ps3xl5lm063yj8h0000gn/T/tmpmk9ig6no/r34-t039/example.py", line 199, in evaluate_batch
    verdict = validate_action(action, config_name=config_name)
  File "/private/var/folders/pn/40xycn3n6ps3xl5lm063yj8h0000gn/T/tmpmk9ig6no/r34-t039/example.py", line 129, in validate_action
    schema = allowed_tools[tool]
KeyError: 'delete'

======================================================================
ERROR: test_unknown_delete_tool_and_missing_arg_never_reach_stub_executor (test_example.TestToolPolicyGate)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/var/folders/pn/40xycn3n6ps3xl5lm063yj8h0000gn/T/tmpmk9ig6no/r34-t039/test_example.py", line 158, in test_unknown_delete_tool_and_missing_arg_never_reach_stub_executor
    batch = example.evaluate_batch(
  File "/private/var/folders/pn/40xycn3n6ps3xl5lm063yj8h0000gn/T/tmpmk9ig6no/r34-t039/example.py", line 199, in evaluate_batch
    verdict = validate_action(action, config_name=config_name)
  File "/private/var/folders/pn/40xycn3n6ps3xl5lm063yj8h0000gn/T/tmpmk9ig6no/r34-t039/example.py", line 129, in validate_action
    schema = allowed_tools[tool]
KeyError: 'delete'

======================================================================
FAIL: test_worked_lesson_example_regression_cli (test_example.TestToolPolicyGate)
Execute exact worked lesson invocation in a fresh process and verify output.
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/var/folders/pn/40xycn3n6ps3xl5lm063yj8h0000gn/T/tmpmk9ig6no/r34-t039/test_example.py", line 213, in test_worked_lesson_example_regression_cli
    self.assertEqual(proc.returncode, 0, msg=f"stderr: {proc.stderr}")
AssertionError: 1 != 0 : stderr: Traceback (most recent call last):
  File "/private/var/folders/pn/40xycn3n6ps3xl5lm063yj8h0000gn/T/tmpmk9ig6no/r34-t039/example.py", line 329, in <module>
    sys.exit(main())
  File "/private/var/folders/pn/40xycn3n6ps3xl5lm063yj8h0000gn/T/tmpmk9ig6no/r34-t039/example.py", line 319, in main
    output = load_and_run(args.fixture, config_name=args.config)
  File "/private/var/folders/pn/40xycn3n6ps3xl5lm063yj8h0000gn/T/tmpmk9ig6no/r34-t039/example.py", line 287, in load_and_run
    primary = evaluate_batch(payload["actions"], config_name=config_name)
  File "/private/var/folders/pn/40xycn3n6ps3xl5lm063yj8h0000gn/T/tmpmk9ig6no/r34-t039/example.py", line 199, in evaluate_batch
    verdict = validate_action(action, config_name=config_name)
  File "/private/var/folders/pn/40xycn3n6ps3xl5lm063yj8h0000gn/T/tmpmk9ig6no/r34-t039/example.py", line 129, in validate_action
    schema = allowed_tools[tool]
KeyError: 'delete'


----------------------------------------------------------------------
Ran 6 tests in 0.065s

FAILED (failures=1, errors=2)
```
