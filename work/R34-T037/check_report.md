# R34-T037 Verification Evidence

## Tool Versions
- `python3`: `3.9.6 (default, Aug 25 2026, 21:26:21)  [Clang 21.0.0 (clang-2100.3.34.2)]`
- `git`: `git version 2.54.0 (Apple Git-157)`

## Summary
- Overall Status: **PASS**
- Unit Tests Executed: **7**

## Checks (Expected vs Actual)

| Check | Category | Expected Exit | Actual Exit | Status |
| --- | --- | --- | --- | --- |
| `worked_example_matches_lesson_and_recovers` | `normal_and_recovery` | `0` | `0` | PASS |
| `boundary_empty_scenarios_cli` | `boundary` | `0` | `0` | PASS |
| `failure_strict_mode_exits_nonzero` | `failure` | `!= 0` | `1` | PASS |
| `failure_missing_fixture_exits_nonzero` | `failure` | `!= 0` | `1` | PASS |
| `unittest_discover_nonzero_count_passes` | `regression` | `0` | `0` | PASS |
| `deliberate_wrong_result_fails_unittest` | `failure_detection` | `!= 0` | `1` | PASS |

## Artifacts
- Inputs: [`inputs.json`](./inputs.json)
- Expected vs Actual Results: [`results.json`](./results.json)

## Unittest Output
```text
test_boundary_empty_list_and_unknown_threat_flagged_for_review (test_example.TestRiskManagementRubric) ... ok
test_complete_scenario_passes_and_requires_human_review_for_explanation (test_example.TestRiskManagementRubric) ... ok
test_error_isolation_and_recovery_on_next_valid_input (test_example.TestRiskManagementRubric) ... ok
test_failure_cli_strict_mode_missing_and_malformed_fixture (test_example.TestRiskManagementRubric) ... ok
test_missing_or_whitespace_asset_fails_with_clear_error (test_example.TestRiskManagementRubric) ... ok
test_unrelated_control_is_flagged_for_review (test_example.TestRiskManagementRubric) ... ok
test_worked_lesson_example_regression_cli (test_example.TestRiskManagementRubric)
Execute the exact worked lesson invocation in a fresh process and verify output. ... ok

----------------------------------------------------------------------
Ran 7 tests in 0.084s

OK
```

## Deliberate Wrong-Result Failure Check Output
```text
F....FF
======================================================================
FAIL: test_boundary_empty_list_and_unknown_threat_flagged_for_review (test_example.TestRiskManagementRubric)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/var/folders/pn/40xycn3n6ps3xl5lm063yj8h0000gn/T/tmp85225pn5/r34-t037/test_example.py", line 159, in test_boundary_empty_list_and_unknown_threat_flagged_for_review
    self.assertEqual(unknown_threat["status"], "review")
AssertionError: 'pass' != 'review'
- pass
+ review


======================================================================
FAIL: test_unrelated_control_is_flagged_for_review (test_example.TestRiskManagementRubric)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/var/folders/pn/40xycn3n6ps3xl5lm063yj8h0000gn/T/tmp85225pn5/r34-t037/test_example.py", line 114, in test_unrelated_control_is_flagged_for_review
    self.assertEqual(outcome["status"], "review")
AssertionError: 'pass' != 'review'
- pass
+ review


======================================================================
FAIL: test_worked_lesson_example_regression_cli (test_example.TestRiskManagementRubric)
Execute the exact worked lesson invocation in a fresh process and verify output.
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/var/folders/pn/40xycn3n6ps3xl5lm063yj8h0000gn/T/tmp85225pn5/r34-t037/test_example.py", line 172, in test_worked_lesson_example_regression_cli
    self.assertEqual(actual, EXPECTED_WORKED_OUTPUT)
AssertionError: {'sim[71 chars]ss': 2, 'fail': 1, 'review': 0, 'recovered_aft[1609 chars]ue}]} != {'sim[71 chars]ss': 1, 'fail': 1, 'review': 1, 'recovered_aft[1575 chars]ue}]}
Diff is 3134 characters long. Set self.maxDiff to None to see it.

----------------------------------------------------------------------
Ran 7 tests in 0.084s

FAILED (failures=3)
```
