"""Run this lab's checks in fresh processes and save evidence to work/<TASK>/.

Run from the repository root:  python3 applied-labs/<lab>/run_checks.py
Exits non-zero if the normal suite fails or the deliberate-wrong run does NOT fail.
"""

import json
import os
import platform
import subprocess
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
ROOT = LAB.parent.parent
TASK = LAB.name.upper()  # e.g. R34-T031
WORK = ROOT / "work" / TASK
WORK.mkdir(parents=True, exist_ok=True)

TEST_CMD = [sys.executable, "-m", "unittest", "discover", "-s", f"./applied-labs/{LAB.name}", "-p", "test_*.py", "-v"]


def run(cmd, env_extra=None):
    env = dict(os.environ, **(env_extra or {}))
    p = subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr


demo_rc, demo_out = run([sys.executable, str(LAB / "example.py")])
(WORK / "example_output.txt").write_text(f"$ python3 applied-labs/{LAB.name}/example.py\n{demo_out}exit={demo_rc}\n")

sys.path.insert(0, str(LAB))
import example  # noqa: E402

(WORK / "inputs.json").write_text(json.dumps(example.FIXTURE, indent=2, default=sorted) + "\n")

ok_rc, ok_out = run(TEST_CMD)
(WORK / "test_run.txt").write_text(" ".join(TEST_CMD[1:]) + "\n" + ok_out + f"exit={ok_rc}\n")

bad_rc, bad_out = run(TEST_CMD, {"R34_DELIBERATE_WRONG": "1"})
(WORK / "deliberate_failure.txt").write_text("R34_DELIBERATE_WRONG=1\n" + bad_out + f"exit={bad_rc}\n")

(WORK / "versions.txt").write_text(f"python {platform.python_version()}\nplatform {platform.platform()}\n")

summary = {"task": TASK, "example_exit": demo_rc, "tests_exit": ok_rc,
           "deliberate_wrong_exit": bad_rc,
           "tests_ran": next((l for l in ok_out.splitlines() if l.startswith("Ran ")), "")}
(WORK / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
print(json.dumps(summary, indent=2))

sys.exit(0 if demo_rc == 0 and ok_rc == 0 and bad_rc != 0 else 1)
