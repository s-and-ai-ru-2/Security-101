"""Security-scenario rubric checker for 7.3 End of module quiz.md (local simulation)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class Scenario:
    scenario_id: str
    asset: str | None
    threat: str | None
    control: str | None
    residual_risk: str | None


THREAT_CONTROL_KEYWORDS: dict[str, tuple[str, ...]] = {
    "credential stuffing": ("mfa", "rate limit", "bot", "lockout", "passkey"),
    "sql injection": ("parameterized", "prepared statement", "orm", "bind"),
    "unauthorized s3 read": ("iam", "least privilege", "bucket policy", "acl", "encryption"),
}


def evaluate_scenario(scenario: Scenario) -> dict[str, Any]:
    """Evaluate structural completeness and threat-control alignment locally."""
    missing_fields = [
        field
        for field in ("asset", "threat", "control", "residual_risk")
        if not getattr(scenario, field) or not str(getattr(scenario, field)).strip()
    ]

    if "asset" in missing_fields:
        return {
            "scenario_id": scenario.scenario_id,
            "status": "fail",
            "reason": "missing required asset field",
            "missing_fields": missing_fields,
        }

    if missing_fields:
        return {
            "scenario_id": scenario.scenario_id,
            "status": "fail",
            "reason": f"missing required fields: {', '.join(missing_fields)}",
            "missing_fields": missing_fields,
        }

    threat_norm = (scenario.threat or "").strip().lower()
    control_norm = (scenario.control or "").strip().lower()
    expected_keywords = THREAT_CONTROL_KEYWORDS.get(threat_norm)

    if expected_keywords and not any(kw in control_norm for kw in expected_keywords):
        return {
            "scenario_id": scenario.scenario_id,
            "status": "flag_for_review",
            "reason": f"control '{scenario.control}' does not address named threat '{scenario.threat}'",
            "missing_fields": [],
        }

    return {
        "scenario_id": scenario.scenario_id,
        "status": "pass",
        "reason": "complete fields and control aligns with named threat",
        "missing_fields": [],
    }


def build_default_scenarios() -> list[Scenario]:
    """Three fictional local scenarios for 7.3 End of module quiz."""
    return [
        Scenario(
            scenario_id="SCN-1-COMPLETE",
            asset="Customer login portal",
            threat="Credential stuffing",
            control="Enforce phishing-resistant MFA and per-IP rate limiting",
            residual_risk="Low residual risk for targeted low-volume credential reuse",
        ),
        Scenario(
            scenario_id="SCN-2-MISSING-ASSET",
            asset=None,
            threat="SQL injection",
            control="Use parameterized queries across all search endpoints",
            residual_risk="Medium risk until missing asset scope is clarified",
        ),
        Scenario(
            scenario_id="SCN-3-UNRELATED-CONTROL",
            asset="Analytics report bucket",
            threat="Unauthorized S3 read",
            control="Add dark-mode UI toggle to the frontend navbar",
            residual_risk="High risk because control does not restrict bucket access",
        ),
    ]


def run_rubric_check(scenarios: list[Scenario] | None = None) -> list[dict[str, Any]]:
    items = scenarios if scenarios is not None else build_default_scenarios()
    return [evaluate_scenario(item) for item in items]
