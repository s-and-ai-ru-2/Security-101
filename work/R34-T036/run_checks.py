#!/usr/bin/env python3
"""
Verification check runner for Task R34-T036.

Runs normal, boundary, failure, lesson-sync, unittest, and deliberate-wrong-result
checks in fresh processes, saves inputs, expected-vs-actual results, and tool
versions into work/R34-T036/, and exits non-zero if any assertion fails.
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
LAB_DIR = REPO_ROOT / "applied-labs" / "r34-t036"
LESSON_PATH = REPO_ROOT / "1.1 The CIA triad and other key concepts.md"


def run_fresh(cmd: list[str], cwd: Path = REPO_ROOT) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, check=False)


def extract_lesson_expected_json(lesson_text: str) -> dict:
    match = re.search(r"```json\n(\{.*?\})\n```", lesson_text, flags=re.DOTALL)
    if not match:
        raise AssertionError("Could not find worked expected JSON block in 1.1 lesson markdown.")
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
        "boundary_empty_scenarios": {"simulation": True, "scenarios": []},
        "failure_missing_fixture_arg": "./applied-labs/r34-t036/does-not-exist.json",
        "failure_invalid_event_flag_type": {
            "simulation": True,
            "scenarios": [
                {
                    "scenario_id": "invalid-flag-type",
                    "asset": "Payroll DB",
                    "events": {
                        "unauthorized_reading": "yes",
                        "altered_records": False,
                        "unavailable_service": False,
                    },
                }
            ],
        },
        "deliberate_wrong_result_mutation": "Replace confidentiality label with integrity in temp copy and run unittest",
    }

    checks: list[dict] = []
    all_ok = True

    # 1. Exact worked example CLI invocation + agreement with lesson markdown
    worked_proc = run_fresh([sys.executable, "./applied-labs/r34-t036/example.py"])
    worked_actual = json.loads(worked_proc.stdout) if worked_proc.returncode == 0 else worked_proc.stderr
    worked_ok = worked_proc.returncode == 0 and worked_actual == lesson_expected
    all_ok = all_ok and worked_ok
    checks.append(
        {
            "name": "worked_example_matches_lesson",
            "category": "normal",
            "command": "python3 ./applied-labs/r34-t036/example.py",
            "expected_returncode": 0,
            "actual_returncode": worked_proc.returncode,
            "expected": lesson_expected,
            "actual": worked_actual,
            "passed": worked_ok,
        }
    )

    # 2. Boundary: empty scenario list in fresh process
    with tempfile.TemporaryDirectory() as tmpdir:
        empty_path = Path(tmpdir) / "empty.json"
        empty_path.write_text(json.dumps(inputs_record["boundary_empty_scenarios"]), encoding="utf-8")
        empty_proc = run_fresh(
            [sys.executable, "./applied-labs/r34-t036/example.py", "--fixture", str(empty_path)]
        )
        empty_expected = {"simulation": True, "fixture": "empty.json", "results": []}
        empty_actual = json.loads(empty_proc.stdout) if empty_proc.returncode == 0 else empty_proc.stderr
        empty_ok = empty_proc.returncode == 0 and empty_actual == empty_expected
        all_ok = all_ok and empty_ok
        checks.append(
            {
                "name": "boundary_empty_scenarios_cli",
                "category": "boundary",
                "command": "python3 ./applied-labs/r34-t036/example.py --fixture <empty.json>",
                "expected_returncode": 0,
                "actual_returncode": empty_proc.returncode,
                "expected": empty_expected,
                "actual": empty_actual,
                "passed": empty_ok,
            }
        )

        # 3. Failure: invalid event flag type must exit non-zero
        bad_flag_path = Path(tmpdir) / "bad_flag.json"
        bad_flag_path.write_text(
            json.dumps(inputs_record["failure_invalid_event_flag_type"]), encoding="utf-8"
        )
        bad_flag_proc = run_fresh(
            [sys.executable, "./applied-labs/r34-t036/example.py", "--fixture", str(bad_flag_path)]
        )
        bad_flag_ok = bad_flag_proc.returncode != 0 and "Error:" in bad_flag_proc.stderr
        all_ok = all_ok and bad_flag_ok
        checks.append(
            {
                "name": "failure_non_bool_flag_exits_nonzero",
                "category": "failure",
                "command": "python3 ./applied-labs/r34-t036/example.py --fixture <bad_flag.json>",
                "expected_returncode": "!= 0",
                "actual_returncode": bad_flag_proc.returncode,
                "expected": "Error message mentioning boolean requirement and non-zero exit",
                "actual": bad_flag_proc.stderr.strip(),
                "passed": bad_flag_ok,
            }
        )

    # 4. Failure: missing fixture path must exit non-zero
    missing_proc = run_fresh(
        [
            sys.executable,
            "./applied-labs/r34-t036/example.py",
            "--fixture",
            inputs_record["failure_missing_fixture_arg"],
        ]
    )
    missing_ok = missing_proc.returncode != 0 and "Fixture file not found" in missing_proc.stderr
    all_ok = all_ok and missing_ok
    checks.append(
        {
            "name": "failure_missing_fixture_exits_nonzero",
            "category": "failure",
            "command": f"python3 ./applied-labs/r34-t036/example.py --fixture {inputs_record['failure_missing_fixture_arg']}",
            "expected_returncode": "!= 0",
            "actual_returncode": missing_proc.returncode,
            "expected": "Fixture file not found error and non-zero exit",
            "actual": missing_proc.stderr.strip(),
            "passed": missing_ok,
        }
    )

    # 5. Full unittest discovery in a fresh process (must report nonzero test count and exit 0)
    unit_proc = run_fresh(
        [sys.executable, "-m", "unittest", "discover", "-s", "./applied-labs/r34-t036", "-p", "test_*.py", "-v"]
    )
    count_match = re.search(r"Ran (\d+) tests?", unit_proc.stderr)
    test_count = int(count_match.group(1)) if count_match else 0
    unit_ok = unit_proc.returncode == 0 and test_count > 0 and "OK" in unit_proc.stderr
    all_ok = all_ok and unit_ok
    checks.append(
        {
            "name": "unittest_discover_nonzero_count_passes",
            "category": "regression",
            "command": 'python3 -m unittest discover -s ./applied-labs/r34-t036 -p "test_*.py" -v',
            "expected_returncode": 0,
            "actual_returncode": unit_proc.returncode,
            "expected": "Nonzero test count (> 0) and OK",
            "actual": {"test_count": test_count, "output": unit_proc.stderr.strip()},
            "passed": unit_ok,
        }
    )

    # 6. Deliberate wrong result must cause unittest to exit non-zero
    with tempfile.TemporaryDirectory() as tmpdir:
        temp_lab = Path(tmpdir) / "r34-t036"
        shutil.copytree(LAB_DIR, temp_lab)
        temp_example = temp_lab / "example.py"
        original_src = temp_example.read_text(encoding="utf-8")
        mutated_src = original_src.replace(
            '("unauthorized_reading", "confidentiality")',
            '("unauthorized_reading", "integrity")',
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
                "expected": "Non-zero exit and FAILED output when label mapping is wrong",
                "actual": mut_proc.stderr.strip(),
                "passed": mut_ok,
            }
        )

    results_record = {
        "task": "R34-T036",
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
        "# R34-T036 Verification Evidence",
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

    print(f"R34-T036 checks completed: all_passed={all_ok}, unittest_count={test_count}")
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
