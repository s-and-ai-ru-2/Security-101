# R34-T038 Verification Evidence

## Tool Versions
- `python3`: `3.9.6 (default, Aug 25 2026, 21:26:21)  [Clang 21.0.0 (clang-2100.3.34.2)]`
- `git`: `git version 2.54.0 (Apple Git-157)`

## Summary
- Overall Status: **PASS**
- Unit Tests Executed: **6**

## Checks (Expected vs Actual)

| Check | Category | Expected Exit | Actual Exit | Status |
| --- | --- | --- | --- | --- |
| `worked_example_matches_lesson` | `normal` | `0` | `0` | PASS |
| `boundary_unicast_hosts_only_policy` | `boundary` | `0` | `0` | PASS |
| `failure_malformed_ip_exits_nonzero` | `failure` | `!= 0` | `1` | PASS |
| `applied_question_test_applied_q1_predict_output_in_and_out_of_cidr` | `applied_question` | `0` | `0` | PASS |
| `applied_question_test_applied_q2_diagnose_failure_malformed_ip_and_non_strict_cidr` | `applied_question` | `0` | `0` | PASS |
| `applied_question_test_applied_q3_choose_boundary_policy_network_and_broadcast` | `applied_question` | `0` | `0` | PASS |
| `unittest_discover_nonzero_count_passes` | `regression` | `0` | `0` | PASS |
| `deliberate_wrong_result_fails_unittest` | `failure_detection` | `!= 0` | `1` | PASS |

## Artifacts
- Inputs: [`inputs.json`](./inputs.json)
- Expected vs Actual Results: [`results.json`](./results.json)

## Unittest Output
```text
test_applied_q1_predict_output_in_and_out_of_cidr (test_example.TestCIDRAllowlistClassifier)
Q1 (Predict an output): 192.0.2.1 is allowed; 198.51.100.1 is denied. ... ok
test_applied_q2_diagnose_failure_malformed_ip_and_non_strict_cidr (test_example.TestCIDRAllowlistClassifier)
Q2 (Diagnose a failure): out-of-range octet and host bits in CIDR raise ValueError. ... ok
test_applied_q3_choose_boundary_policy_network_and_broadcast (test_example.TestCIDRAllowlistClassifier)
Q3 (Choose a boundary policy): unicast_hosts_only denies .0/.255; include_subnet_bounds allows them. ... ok
test_boundary_empty_samples_and_ipv6_vs_ipv4_denied (test_example.TestCIDRAllowlistClassifier) ... ok
test_failure_cli_malformed_fixture_and_missing_file (test_example.TestCIDRAllowlistClassifier) ... ok
test_worked_lesson_example_regression_cli (test_example.TestCIDRAllowlistClassifier)
Execute the exact worked lesson invocation in a fresh process and verify output. ... ok

----------------------------------------------------------------------
Ran 6 tests in 0.084s

OK
```

## Deliberate Wrong-Result Failure Check Output
```text
F..F.F
======================================================================
FAIL: test_applied_q1_predict_output_in_and_out_of_cidr (test_example.TestCIDRAllowlistClassifier)
Q1 (Predict an output): 192.0.2.1 is allowed; 198.51.100.1 is denied.
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/var/folders/pn/40xycn3n6ps3xl5lm063yj8h0000gn/T/tmp7254umwp/r34-t038/test_example.py", line 81, in test_applied_q1_predict_output_in_and_out_of_cidr
    self.assertFalse(denied["allowed"])
AssertionError: True is not false

======================================================================
FAIL: test_boundary_empty_samples_and_ipv6_vs_ipv4_denied (test_example.TestCIDRAllowlistClassifier)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/var/folders/pn/40xycn3n6ps3xl5lm063yj8h0000gn/T/tmp7254umwp/r34-t038/test_example.py", line 120, in test_boundary_empty_samples_and_ipv6_vs_ipv4_denied
    self.assertFalse(ipv6_against_v4["allowed"])
AssertionError: True is not false

======================================================================
FAIL: test_worked_lesson_example_regression_cli (test_example.TestCIDRAllowlistClassifier)
Execute the exact worked lesson invocation in a fresh process and verify output.
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/var/folders/pn/40xycn3n6ps3xl5lm063yj8h0000gn/T/tmp7254umwp/r34-t038/test_example.py", line 133, in test_worked_lesson_example_regression_cli
    self.assertEqual(actual, EXPECTED_WORKED_OUTPUT)
AssertionError: {'sim[569 chars]ed': True, 'decision': 'allow', 'simulation': [495 chars]ue}]} != {'sim[569 chars]ed': False, 'decision': 'deny', 'simulation': [495 chars]ue}]}
Diff is 2104 characters long. Set self.maxDiff to None to see it.

----------------------------------------------------------------------
Ran 6 tests in 0.065s

FAILED (failures=3)
```
