#!/usr/bin/env python3
"""
Verification check runner for Task R34-T038.

Runs normal, boundary, failure, lesson-sync, applied-question checks, unittest
discovery, and deliberate wrong-result checks in fresh processes, saves inputs,
expected-vs-actual results, and tool versions in work/R34-T038/, and exits
non-zero if any assertion fails.
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

WORK_DIR = Path(__file__).resolve().parent
REPO_ROOT = WORK_DIR.parent.parent
LAB_DIR = REPO_ROOT / "applied-labs" / "r34-t038"
LESSON_PATH = REPO_ROOT / "3.1 Networking key concepts.md"


def run_fresh(cmd: list[str], cwd: Path = REPO_ROOT) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, check=False)


def extract_lesson_expected_json(lesson_text: str) -> dict:
    match = re.search(r"```json\n(\{.*?\})\n```", lesson_text, flags=re.DOTALL)
    if not match:
        raise AssertionError("Could not find worked expected JSON block in 3.1 lesson markdown.")
    return json.loads(match.group(1))


def main() -> int:
    python_version = sys.version.replace("\n", " ")
    git_ver_proc = run_fresh(["git", "--version"])
    git_version = git_ver_proc.stdout.strip() or git_ver_proc.stderr.strip()

    fixtures_data = json.loads((LAB_DIR / "fixtures.json").read_text(encoding="utf-8"))
    lesson_text = LESSON_PATH.read_text(encoding="utf-8")
    lesson_expected = extract_lesson_expected_json(lesson_text)

    inputs_record = {
        "worked_fixture": fixtures_data,
        "boundary_unicast_policy_fixture": {
            "simulation": True,
            "allowlist_cidr": "192.0.2.0/24",
            "boundary_policy": "unicast_hosts_only",
            "samples": [
                {"sample_id": "net-addr", "address": "192.0.2.0"},
                {"sample_id": "first-host", "address": "192.0.2.1"},
                {"sample_id": "last-host", "address": "192.0.2.254"},
                {"sample_id": "broadcast-addr", "address": "192.0.2.255"},
            ],
        },
        "failure_malformed_ip_fixture": {
            "simulation": True,
            "allowlist_cidr": "192.0.2.0/24",
            "samples": [{"sample_id": "bad-octet", "address": "999.0.2.1"}],
        },
        "failure_missing_fixture_arg": "./applied-labs/r34-t038/does-not-exist.json",
        "deliberate_wrong_result_mutation": "Force allowed=True regardless of CIDR membership in temp copy and run unittest",
    }

    checks: list[dict] = []
    all_ok = True

    # 1. Exact worked example CLI invocation + agreement with lesson 3.1
    worked_proc = run_fresh([sys.executable, "./applied-labs/r34-t038/example.py"])
    worked_actual = json.loads(worked_proc.stdout) if worked_proc.returncode == 0 else worked_proc.stderr
    worked_ok = worked_proc.returncode == 0 and worked_actual == lesson_expected
    all_ok = all_ok and worked_ok
    checks.append(
        {
            "name": "worked_example_matches_lesson",
            "category": "normal",
            "command": "python3 ./applied-labs/r34-t038/example.py",
            "expected_returncode": 0,
            "actual_returncode": worked_proc.returncode,
            "expected": lesson_expected,
            "actual": worked_actual,
            "passed": worked_ok,
        }
    )

    with tempfile.TemporaryDirectory() as tmpdir:
        # 2. Boundary: unicast_hosts_only rejects .0 and .255 while allowing .1 and .254
        b_path = Path(tmpdir) / "boundary.json"
        b_path.write_text(
            json.dumps(inputs_record["boundary_unicast_policy_fixture"]), encoding="utf-8"
        )
        b_proc = run_fresh(
            [sys.executable, "./applied-labs/r34-t038/example.py", "--fixture", str(b_path)]
        )
        b_actual = json.loads(b_proc.stdout) if b_proc.returncode == 0 else b_proc.stderr
        b_decisions = (
            [r["decision"] for r in b_actual["results"]] if isinstance(b_actual, dict) else []
        )
        b_expected_decisions = ["deny", "allow", "allow", "deny"]
        b_ok = b_proc.returncode == 0 and b_decisions == b_expected_decisions
        all_ok = all_ok and b_ok
        checks.append(
            {
                "name": "boundary_unicast_hosts_only_policy",
                "category": "boundary",
                "command": "python3 ./applied-labs/r34-t038/example.py --fixture <boundary.json>",
                "expected_returncode": 0,
                "actual_returncode": b_proc.returncode,
                "expected": b_expected_decisions,
                "actual": b_decisions,
                "passed": b_ok,
            }
        )

        # 3. Failure: malformed IP address must exit non-zero
        bad_ip_path = Path(tmpdir) / "bad_ip.json"
        bad_ip_path.write_text(
            json.dumps(inputs_record["failure_malformed_ip_fixture"]), encoding="utf-8"
        )
        bad_ip_proc = run_fresh(
            [sys.executable, "./applied-labs/r34-t038/example.py", "--fixture", str(bad_ip_path)]
        )
        bad_ip_ok = bad_ip_proc.returncode != 0 and "Malformed IP address" in bad_ip_proc.stderr
        all_ok = all_ok and bad_ip_ok
        checks.append(
            {
                "name": "failure_malformed_ip_exits_nonzero",
                "category": "failure",
                "command": "python3 ./applied-labs/r34-t038/example.py --fixture <bad_ip.json>",
                "expected_returncode": "!= 0",
                "actual_returncode": bad_ip_proc.returncode,
                "expected": "Malformed IP address error and non-zero exit",
                "actual": bad_ip_proc.stderr.strip(),
                "passed": bad_ip_ok,
            }
        )

    # 4. Applied questions executable checks (Q1, Q2, Q3) in fresh processes
    for q_test in (
        "test_applied_q1_predict_output_in_and_out_of_cidr",
        "test_applied_q2_diagnose_failure_malformed_ip_and_non_strict_cidr",
        "test_applied_q3_choose_boundary_policy_network_and_broadcast",
    ):
        q_proc = run_fresh(
            [
                sys.executable,
                "-m",
                "unittest",
                "applied-labs/r34-t038/test_example.py",
                "-k",
                q_test,
            ]
        )
        q_ok = q_proc.returncode == 0 and "Ran 1 test" in q_proc.stderr
        all_ok = all_ok and q_ok
        checks.append(
            {
                "name": f"applied_question_{q_test}",
                "category": "applied_question",
                "command": f"python3 -m unittest applied-labs/r34-t038/test_example.py -k {q_test}",
                "expected_returncode": 0,
                "actual_returncode": q_proc.returncode,
                "expected": "Ran 1 test and OK",
                "actual": q_proc.stderr.strip(),
                "passed": q_ok,
            }
        )

    # 5. Full unittest discovery in a fresh process (nonzero test count and exit 0)
    unit_proc = run_fresh(
        [sys.executable, "-m", "unittest", "discover", "-s", "./applied-labs/r34-t038", "-p", "test_*.py", "-v"]
    )
    count_match = re.search(r"Ran (\d+) tests?", unit_proc.stderr)
    test_count = int(count_match.group(1)) if count_match else 0
    unit_ok = unit_proc.returncode == 0 and test_count > 0 and "OK" in unit_proc.stderr
    all_ok = all_ok and unit_ok
    checks.append(
        {
            "name": "unittest_discover_nonzero_count_passes",
            "category": "regression",
            "command": 'python3 -m unittest discover -s ./applied-labs/r34-t038 -p "test_*.py" -v',
            "expected_returncode": 0,
            "actual_returncode": unit_proc.returncode,
            "expected": "Nonzero test count (> 0) and OK",
            "actual": {"test_count": test_count, "output": unit_proc.stderr.strip()},
            "passed": unit_ok,
        }
    )

    # 6. Deliberate wrong result must cause unittest to exit non-zero
    with tempfile.TemporaryDirectory() as tmpdir:
        temp_lab = Path(tmpdir) / "r34-t038"
        shutil.copytree(LAB_DIR, temp_lab)
        temp_example = temp_lab / "example.py"
        original_src = temp_example.read_text(encoding="utf-8")
        mutated_src = original_src.replace(
            "allowed = in_cidr",
            "allowed = True  # deliberate bug for negative test",
        )
        if mutated_src == original_src:
            raise AssertionError("Deliberate mutation failed to modify temporary copy.")
        temp_example.write_text(mutated_src, encoding="utf-8")

        mut_proc = run_fresh(
            [sys.executable, "-m", "unittest", "discover", "-s", str(temp_lab), "-p", "test_*.py"]
        )
        mut_ok = mut_proc.returncode != 0 and "FAILED" in mut_proc.stderr
        all_ok = all_ok and mut_ok
        checks.append(
            {
                "name": "deliberate_wrong_result_fails_unittest",
                "category": "failure_detection",
                "command": "python3 -m unittest discover -s <mutated_temp_copy> -p 'test_*.py'",
                "expected_returncode": "!= 0",
                "actual_returncode": mut_proc.returncode,
                "expected": "Non-zero exit and FAILED output when out-of-CIDR IP is allowed",
                "actual": mut_proc.stderr.strip(),
                "passed": mut_ok,
            }
        )

    results_record = {
        "task": "R34-T038",
        "tool_versions": {
            "python3": python_version,
            "git": git_version,
        },
        "all_passed": all_ok,
        "checks": checks,
    }

    (WORK_DIR / "inputs.json").write_text(json.dumps(inputs_record, indent=2) + "\n", encoding="utf-8")
    (WORK_DIR / "results.json").write_text(json.dumps(results_record, indent=2) + "\n", encoding="utf-8")

    report_lines = [
        "# R34-T038 Verification Evidence",
        "",
        "## Tool Versions",
        f"- `python3`: `{python_version}`",
        f"- `git`: `{git_version}`",
        "",
        "## Summary",
        f"- Overall Status: **{'PASS' if all_ok else 'FAIL'}**",
        f"- Unit Tests Executed: **{test_count}**",
        "",
        "## Checks (Expected vs Actual)",
        "",
        "| Check | Category | Expected Exit | Actual Exit | Status |",
        "| --- | --- | --- | --- | --- |",
    ]
    for chk in checks:
        status_label = "PASS" if chk["passed"] else "FAIL"
        report_lines.append(
            f"| `{chk['name']}` | `{chk['category']}` | `{chk['expected_returncode']}` | `{chk['actual_returncode']}` | {status_label} |"
        )

    report_lines.extend(
        [
            "",
            "## Artifacts",
            "- Inputs: [`inputs.json`](./inputs.json)",
            "- Expected vs Actual Results: [`results.json`](./results.json)",
            "",
            "## Unittest Output",
            "```text",
            unit_proc.stderr.strip(),
            "```",
            "",
            "## Deliberate Wrong-Result Failure Check Output",
            "```text",
            mut_proc.stderr.strip(),
            "```",
            "",
        ]
    )
    (WORK_DIR / "check_report.md").write_text("\n".join(report_lines), encoding="utf-8")

    print(f"R34-T038 checks completed: all_passed={all_ok}, unittest_count={test_count}")
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
