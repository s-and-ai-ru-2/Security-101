# R34-T036 Verification Evidence

## Tool Versions
- `python3`: `3.9.6 (default, Aug 25 2026, 21:26:21)  [Clang 21.0.0 (clang-2100.3.34.2)]`
- `git`: `git version 2.54.0 (Apple Git-157)`

## Summary
- Overall Status: **PASS**
- Unit Tests Executed: **8**

## Checks (Expected vs Actual)

| Check | Category | Expected Exit | Actual Exit | Status |
| --- | --- | --- | --- | --- |
| `worked_example_matches_lesson` | `normal` | `0` | `0` | PASS |
| `boundary_empty_scenarios_cli` | `boundary` | `0` | `0` | PASS |
| `failure_non_bool_flag_exits_nonzero` | `failure` | `!= 0` | `1` | PASS |
| `failure_missing_fixture_exits_nonzero` | `failure` | `!= 0` | `1` | PASS |
| `unittest_discover_nonzero_count_passes` | `regression` | `0` | `0` | PASS |
| `deliberate_wrong_result_fails_unittest` | `failure_detection` | `!= 0` | `1` | PASS |

## Artifacts
- Inputs: [`inputs.json`](./inputs.json)
- Expected vs Actual Results: [`results.json`](./results.json)

## Unittest Output
```text
test_boundary_no_impact_and_empty_list (test_example.TestCIATriadClassification) ... ok
test_failure_cli_missing_and_malformed_fixture (test_example.TestCIATriadClassification) ... ok
test_failure_missing_and_invalid_fields (test_example.TestCIATriadClassification) ... ok
test_multi_impact_combinations_preserve_all_labels (test_example.TestCIATriadClassification) ... ok
test_single_impact_availability (test_example.TestCIATriadClassification) ... ok
test_single_impact_confidentiality (test_example.TestCIATriadClassification) ... ok
test_single_impact_integrity (test_example.TestCIATriadClassification) ... ok
test_worked_lesson_example_regression_cli (test_example.TestCIATriadClassification)
Execute the exact worked lesson invocation in a fresh process and verify exact output. ... ok

----------------------------------------------------------------------
Ran 8 tests in 0.066s

OK
```

## Deliberate Wrong-Result Failure Check Output
```text
...F.F.F
======================================================================
FAIL: test_multi_impact_combinations_preserve_all_labels (test_example.TestCIATriadClassification)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/var/folders/pn/40xycn3n6ps3xl5lm063yj8h0000gn/T/tmp7amlrhmv/r34-t036/test_example.py", line 119, in test_multi_impact_combinations_preserve_all_labels
    self.assertEqual(ci_result["impacts"], ["confidentiality", "integrity"])
AssertionError: Lists differ: ['integrity', 'integrity'] != ['confidentiality', 'integrity']

First differing element 0:
'integrity'
'confidentiality'

- ['integrity', 'integrity']
?      ^^^

+ ['confidentiality', 'integrity']
?   ++++ ++  ^^^


======================================================================
FAIL: test_single_impact_confidentiality (test_example.TestCIATriadClassification)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/var/folders/pn/40xycn3n6ps3xl5lm063yj8h0000gn/T/tmp7amlrhmv/r34-t036/test_example.py", line 76, in test_single_impact_confidentiality
    self.assertEqual(result["impacts"], ["confidentiality"])
AssertionError: Lists differ: ['integrity'] != ['confidentiality']

First differing element 0:
'integrity'
'confidentiality'

- ['integrity']
+ ['confidentiality']

======================================================================
FAIL: test_worked_lesson_example_regression_cli (test_example.TestCIATriadClassification)
Execute the exact worked lesson invocation in a fresh process and verify exact output.
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/var/folders/pn/40xycn3n6ps3xl5lm063yj8h0000gn/T/tmp7amlrhmv/r34-t036/test_example.py", line 188, in test_worked_lesson_example_regression_cli
    self.assertEqual(actual, EXPECTED_WORKED_OUTPUT)
AssertionError: {'sim[135 chars]': ['integrity'], 'simulation': True}, {'scena[625 chars]ue}]} != {'sim[135 chars]': ['confidentiality'], 'simulation': True}, {[643 chars]ue}]}
Diff is 1638 characters long. Set self.maxDiff to None to see it.

----------------------------------------------------------------------
Ran 8 tests in 0.065s

FAILED (failures=3)
```
