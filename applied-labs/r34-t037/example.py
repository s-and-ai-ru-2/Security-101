#!/usr/bin/env python3
"""
Deterministic local rubric checker for Lesson 1.3 (Understanding risk management).

Evaluates fictional scenarios encoded with asset, threat, control, and
residual_risk fields against a structural rubric:
  - Complete scenario with a control mapped to the named threat -> "pass"
  - Scenario missing a required field (such as empty/missing asset) -> "fail"
  - Complete scenario whose control is unrelated to the named threat -> "review"

Human review judges the quality of the residual-risk explanation; this checker
only verifies structural completeness and local threat-control pairing rules.

Simulation note: Uses small local JSON fixtures and a deterministic Python dict
lookup table; no model download, paid provider, GPU, or physical device is used.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

THREAT_TO_VALID_CONTROLS: dict[str, frozenset[str]] = {
    "credential_stuffing": frozenset(
        {"mfa_authentication", "account_lockout_policy", "rate_limiting"}
    ),
    "ransomware_encryption": frozenset(
        {"offline_immutable_backups", "endpoint_malware_detection", "network_segmentation"}
    ),
    "sql_injection": frozenset(
        {"parameterized_queries", "web_application_firewall", "input_validation"}
    ),
    "unpatched_service_exploit": frozenset(
        {"patch_management", "virtual_patching_waf"}
    ),
    "physical_server_theft": frozenset(
        {"badge_access_locks", "surveillance_cameras", "disk_encryption"}
    ),
}

REQUIRED_FIELDS: tuple[str, ...] = ("asset", "threat", "control", "residual_risk")


def _non_empty_str(value: Any) -> str | None:
    if isinstance(value, str):
        stripped = value.strip()
        if stripped:
            return stripped
    return None


def check_scenario(scenario: dict[str, Any]) -> dict[str, Any]:
    """Check one fictional risk-management scenario against the structural rubric."""
    if not isinstance(scenario, dict):
        return {
            "scenario_id": "<invalid>",
            "status": "fail",
            "errors": ["Scenario entry must be a JSON object."],
            "review_reasons": [],
            "human_review_required": True,
            "simulation": True,
        }

    scenario_id = _non_empty_str(scenario.get("scenario_id")) or "<unnamed>"
    errors: list[str] = []
    review_reasons: list[str] = []

    normalized: dict[str, str] = {}
    for field in REQUIRED_FIELDS:
        raw_val = scenario.get(field)
        if field == "residual_risk" and raw_val is None and "residual-risk" in scenario:
            raw_val = scenario.get("residual-risk")
        cleaned = _non_empty_str(raw_val)
        if cleaned is None:
            if field == "asset":
                errors.append(
                    "Missing or empty required 'asset' field: risk evaluation cannot bind "
                    "threats, controls, or residual risk without an identified asset."
                )
            else:
                errors.append(f"Missing or empty required '{field}' field.")
        else:
            normalized[field] = cleaned

    if errors:
        return {
            "scenario_id": scenario_id,
            "status": "fail",
            "errors": errors,
            "review_reasons": [],
            "human_review_required": True,
            "simulation": True,
        }

    threat = normalized["threat"]
    control = normalized["control"]
    valid_controls = THREAT_TO_VALID_CONTROLS.get(threat)

    if valid_controls is None:
        review_reasons.append(
            f"Threat '{threat}' is not in the local structural rubric catalog; "
            "flagged for human review."
        )
    elif control not in valid_controls:
        review_reasons.append(
            f"Control '{control}' is unrelated to threat '{threat}' under the local "
            f"rubric (expected one of: {', '.join(sorted(valid_controls))}); "
            "flagged for human review."
        )

    status = "review" if review_reasons else "pass"
    return {
        "scenario_id": scenario_id,
        "asset": normalized["asset"],
        "threat": threat,
        "control": control,
        "residual_risk": normalized["residual_risk"],
        "status": status,
        "errors": [],
        "review_reasons": review_reasons,
        "human_review_required": True,
        "human_review_note": (
            "Automated rubric only checks structural fields and threat-control alignment; "
            "human reviewer must judge the residual-risk explanation."
        ),
        "simulation": True,
    }


def evaluate_scenarios(scenarios: list[Any]) -> dict[str, Any]:
    """Evaluate a sequence of scenarios, isolating failures and tracking recovery."""
    if not isinstance(scenarios, list):
        raise ValueError("'scenarios' must be a JSON list.")

    results: list[dict[str, Any]] = []
    counts = {"total": len(scenarios), "pass": 0, "fail": 0, "review": 0}
    saw_failure = False
    recovered_after_failure = False

    for entry in scenarios:
        outcome = check_scenario(entry)
        status = outcome["status"]
        counts[status] += 1

        if status == "fail":
            saw_failure = True
        elif saw_failure and status == "pass":
            outcome["recovered_from_prior_error"] = True
            recovered_after_failure = True

        results.append(outcome)

    return {
        "simulation": True,
        "summary": {
            **counts,
            "recovered_after_failure": recovered_after_failure,
        },
        "results": results,
    }


def load_and_evaluate(fixture_path: Path) -> dict[str, Any]:
    """Load a local JSON fixture and evaluate all scenarios against the rubric."""
    if not fixture_path.exists():
        raise FileNotFoundError(f"Fixture file not found: {fixture_path}")

    with fixture_path.open("r", encoding="utf-8") as handle:
        payload = json.load(handle)

    if not isinstance(payload, dict) or "scenarios" not in payload:
        raise ValueError("Fixture JSON must be an object containing a 'scenarios' list.")

    evaluated = evaluate_scenarios(payload["scenarios"])
    return {
        "simulation": True,
        "fixture": fixture_path.name,
        **evaluated,
    }


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run the Lesson 1.3 structural risk-management rubric checker."
    )
    parser.add_argument(
        "--fixture",
        type=Path,
        default=Path(__file__).with_name("fixtures.json"),
        help="Path to the local risk-scenario JSON fixture (default: fixtures.json).",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Exit non-zero if any scenario receives status 'fail'.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        output = load_and_evaluate(args.fixture)
    except (FileNotFoundError, json.JSONDecodeError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print(json.dumps(output, indent=2))
    if args.strict and output["summary"]["fail"] > 0:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
