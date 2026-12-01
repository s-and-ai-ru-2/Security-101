#!/usr/bin/env python3
"""
Deterministic local simulation for Lesson 1.1 (The CIA triad and other key concepts).

This module classifies structured security scenarios into applicable CIA triad
impact labels:
  - unauthorized_reading -> "confidentiality"
  - altered_records      -> "integrity"
  - unavailable_service  -> "availability"

Multi-impact scenarios retain all applicable labels in canonical CIA order.
Simulation note: This script uses small local JSON fixtures and deterministic
rule matching; it does not connect to cloud APIs, real hardware, or ML models.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

EVENT_TO_CIA_LABEL: tuple[tuple[str, str], ...] = (
    ("unauthorized_reading", "confidentiality"),
    ("altered_records", "integrity"),
    ("unavailable_service", "availability"),
)
REQUIRED_EVENT_KEYS: frozenset[str] = frozenset(key for key, _ in EVENT_TO_CIA_LABEL)


def classify_scenario(scenario: dict[str, Any]) -> dict[str, Any]:
    """Validate and classify a single local scenario into CIA triad impact labels."""
    if not isinstance(scenario, dict):
        raise ValueError("Each scenario must be a JSON object.")

    scenario_id = scenario.get("scenario_id")
    if not isinstance(scenario_id, str) or not scenario_id.strip():
        raise ValueError("Scenario must include a non-empty string 'scenario_id'.")

    asset = scenario.get("asset")
    if not isinstance(asset, str) or not asset.strip():
        raise ValueError(f"Scenario '{scenario_id}' must include a non-empty string 'asset'.")

    events = scenario.get("events")
    if not isinstance(events, dict):
        raise ValueError(f"Scenario '{scenario_id}' must include an 'events' object.")

    event_keys = set(events.keys())
    missing_keys = sorted(REQUIRED_EVENT_KEYS - event_keys)
    if missing_keys:
        raise ValueError(
            f"Scenario '{scenario_id}' is missing required event flags: {', '.join(missing_keys)}."
        )

    unknown_keys = sorted(event_keys - REQUIRED_EVENT_KEYS)
    if unknown_keys:
        raise ValueError(
            f"Scenario '{scenario_id}' contains unknown event flags: {', '.join(unknown_keys)}."
        )

    impacts: list[str] = []
    for event_key, cia_label in EVENT_TO_CIA_LABEL:
        flag = events[event_key]
        if not isinstance(flag, bool):
            raise ValueError(
                f"Scenario '{scenario_id}' event flag '{event_key}' must be a boolean, got {type(flag).__name__}."
            )
        if flag:
            impacts.append(cia_label)

    return {
        "scenario_id": scenario_id,
        "asset": asset,
        "impacts": impacts,
        "simulation": True,
    }


def classify_scenarios(scenarios: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Classify a list of scenario dicts while preserving order."""
    if not isinstance(scenarios, list):
        raise ValueError("'scenarios' must be a list of scenario objects.")
    return [classify_scenario(item) for item in scenarios]


def load_and_classify(fixture_path: Path) -> dict[str, Any]:
    """Load a local JSON fixture file and return classified CIA impact results."""
    if not fixture_path.exists():
        raise FileNotFoundError(f"Fixture file not found: {fixture_path}")

    with fixture_path.open("r", encoding="utf-8") as handle:
        payload = json.load(handle)

    if not isinstance(payload, dict) or "scenarios" not in payload:
        raise ValueError("Fixture JSON must be an object containing a 'scenarios' list.")

    results = classify_scenarios(payload["scenarios"])
    return {
        "simulation": True,
        "fixture": fixture_path.name,
        "results": results,
    }


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify local simulated security scenarios against the CIA triad."
    )
    parser.add_argument(
        "--fixture",
        type=Path,
        default=Path(__file__).with_name("fixtures.json"),
        help="Path to the local scenario fixture JSON file (default: fixtures.json alongside example.py).",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        output = load_and_classify(args.fixture)
    except (FileNotFoundError, json.JSONDecodeError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print(json.dumps(output, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
