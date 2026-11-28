"""
Applied Lab R34-T060 — Security-scenario rubric checker
Lesson: 3.4 End of module quiz (Module 3: Networking Security)

This module implements a structural rubric checker for fictional security
scenarios tied to networking security concepts (CIA triad, threats, controls).

Each scenario is encoded as:
  asset        – the resource or value being protected
  threat       – the named adversarial action targeting the asset
  control      – the countermeasure applied
  residual_risk – risk that remains after the control is applied

The checker verifies:
  1. All four fields are present and non-empty (completeness).
  2. The control is conceptually related to the named threat
     (internal consistency check via a simple keyword mapping).

Human review is required to judge the *quality* of explanations.
The checker only verifies the stated structural rubric.

Simulation note: threat-to-control relevance is determined by a small
local keyword table, not by an AI model or external service. This is a
deliberate simplification; a real grading tool would use richer NLP.

Comparison focus (R34-T060)
---------------------------
Approach A – Direct implementation:
    check_scenario() calls helper functions and builds the result
    imperatively.

Approach B – Expected-result table (lookup):
    check_scenario_via_table() encodes the same logic as a plain dict
    of {input_key: expected_outcome} and looks up each scenario.

Both approaches use identical inputs (SCENARIOS fixture) and must
produce identical outputs. The test module verifies this equivalence.
"""

from __future__ import annotations

from typing import Any

# ---------------------------------------------------------------------------
# Domain fixtures
# ---------------------------------------------------------------------------

# Three fictional scenarios tied to Module 3 (Networking Security).
SCENARIOS: list[dict[str, str]] = [
    {
        "id": "S1",
        "name": "Port-scan reconnaissance",
        "asset": "Internal network topology",
        "threat": "Unauthorised port scanning by an external attacker",
        "control": "Stateful firewall blocking unsolicited inbound probes",
        "residual_risk": "Insider threat and application-layer reconnaissance remain possible",
    },
    {
        "id": "S2",
        "name": "Missing asset",
        "asset": "",                        # deliberately incomplete
        "threat": "Man-in-the-middle attack on unencrypted traffic",
        "control": "TLS 1.3 encryption in transit",
        "residual_risk": "Certificate mis-issuance risk",
    },
    {
        "id": "S3",
        "name": "Unrelated control",
        "asset": "Employee credentials stored in directory service",
        "threat": "Credential stuffing attack over HTTP login endpoint",
        "control": "Annual fire-drill evacuation procedure",   # unrelated
        "residual_risk": "Accounts exposed until policy update",
    },
]

# ---------------------------------------------------------------------------
# Threat → control keyword mapping (Approach A helper)
# ---------------------------------------------------------------------------
# Maps a keyword that must appear in the *threat* field to one or more
# keywords that must appear in the *control* field for the pair to be
# considered consistent.  All comparisons are case-insensitive.
THREAT_CONTROL_KEYWORDS: dict[str, list[str]] = {
    "port scan":    ["firewall", "ids", "ips", "filter", "block"],
    "scanning":     ["firewall", "ids", "ips", "filter", "block"],
    "man-in-the-middle": ["tls", "ssl", "encrypt", "certificate", "https"],
    "mitm":         ["tls", "ssl", "encrypt", "certificate", "https"],
    "unencrypted":  ["tls", "ssl", "encrypt", "certificate", "https"],
    "credential":   ["mfa", "multi-factor", "lockout", "rate limit", "2fa",
                     "password policy", "account lockout"],
    "stuffing":     ["mfa", "multi-factor", "lockout", "rate limit", "2fa",
                     "password policy", "account lockout"],
    "phishing":     ["mfa", "multi-factor", "awareness", "anti-phish",
                     "email filter"],
    "dos":          ["rate limit", "cdn", "waf", "load balancer", "anti-ddos"],
    "ddos":         ["rate limit", "cdn", "waf", "load balancer", "anti-ddos"],
    "sql injection":["waf", "parameteris", "prepared statement", "orm",
                     "input validation"],
    "malware":      ["antivirus", "edr", "endpoint", "sandbo"],
}

REQUIRED_FIELDS: tuple[str, ...] = ("asset", "threat", "control", "residual_risk")

# ---------------------------------------------------------------------------
# Approach A — Direct implementation
# ---------------------------------------------------------------------------

def _is_control_related(threat: str, control: str) -> bool:
    """Return True if *control* contains a keyword expected for *threat*."""
    threat_lower  = threat.lower()
    control_lower = control.lower()
    for threat_kw, control_kws in THREAT_CONTROL_KEYWORDS.items():
        if threat_kw in threat_lower:
            if any(ckw in control_lower for ckw in control_kws):
                return True
            # Threat keyword matched but no control keyword found → flag it.
            return False
    # No threat keyword recognised → cannot auto-verify; flag for review.
    return False


def check_scenario(scenario: dict[str, Any]) -> dict[str, Any]:
    """
    Approach A: check a single scenario imperatively.

    Returns a result dict with keys:
        id           – scenario identifier
        complete     – True if all four fields are non-empty
        consistent   – True | False | "unrecognised" (control relevance)
        issues       – list of human-readable problem strings
    """
    result: dict[str, Any] = {
        "id":         scenario.get("id", "?"),
        "complete":   True,
        "consistent": True,
        "issues":     [],
    }

    # Completeness check
    for field in REQUIRED_FIELDS:
        if not scenario.get(field, "").strip():
            result["complete"] = False
            result["issues"].append(f"Missing required field: '{field}'")

    # Consistency check (only when complete enough to test)
    if scenario.get("threat", "").strip() and scenario.get("control", "").strip():
        threat_lower = scenario["threat"].lower()
        recognised = any(kw in threat_lower for kw in THREAT_CONTROL_KEYWORDS)
        if recognised:
            if not _is_control_related(scenario["threat"], scenario["control"]):
                result["consistent"] = False
                result["issues"].append(
                    f"Control '{scenario['control']}' is not related to "
                    f"threat '{scenario['threat']}' — flagged for review"
                )
        else:
            result["consistent"] = "unrecognised"
            result["issues"].append(
                "Threat not in keyword table — human review required for consistency"
            )

    return result


def check_all_scenarios(
    scenarios: list[dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    """Run check_scenario over every scenario and return results."""
    if scenarios is None:
        scenarios = SCENARIOS
    return [check_scenario(s) for s in scenarios]


# ---------------------------------------------------------------------------
# Approach B — Expected-result table (lookup)
# ---------------------------------------------------------------------------
# This table encodes the expected outcome for each scenario by ID.
# It is derived independently from SCENARIOS using manual analysis,
# not by calling check_scenario().  This provides an alternative
# verification path with the same inputs and expected outputs.

EXPECTED_RESULTS: dict[str, dict[str, Any]] = {
    "S1": {"complete": True,  "consistent": True,    "issue_count": 0},
    "S2": {"complete": False, "consistent": True,    "issue_count": 1},
    "S3": {"complete": True,  "consistent": False,   "issue_count": 1},
}


def check_scenario_via_table(scenario: dict[str, Any]) -> dict[str, Any]:
    """
    Approach B: look up the pre-computed expected result by scenario ID.

    Returns a dict in the same shape as check_scenario() so the two
    approaches can be compared with identical assertions.

    Note: this approach requires the scenario to exist in EXPECTED_RESULTS.
    It cannot handle novel, unseen scenarios — that is its key limitation
    relative to Approach A.
    """
    sid = scenario.get("id", "?")
    if sid not in EXPECTED_RESULTS:
        raise KeyError(f"Scenario '{sid}' not in expected-result table")

    expected = EXPECTED_RESULTS[sid]
    return {
        "id":         sid,
        "complete":   expected["complete"],
        "consistent": expected["consistent"],
        "issues":     [],   # table does not store message text
    }


# ---------------------------------------------------------------------------
# CLI entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print("=" * 60)
    print("Approach A — Direct implementation")
    print("=" * 60)
    for r in check_all_scenarios():
        status = "PASS" if (r["complete"] and r["consistent"] is True) else "FAIL/REVIEW"
        print(f"  [{status}] {r['id']}: complete={r['complete']}, "
              f"consistent={r['consistent']}")
        for issue in r["issues"]:
            print(f"         ⚠  {issue}")

    print()
    print("=" * 60)
    print("Approach B — Expected-result table")
    print("=" * 60)
    for s in SCENARIOS:
        try:
            r = check_scenario_via_table(s)
            status = "PASS" if (r["complete"] and r["consistent"] is True) else "FAIL/REVIEW"
            print(f"  [{status}] {r['id']}: complete={r['complete']}, "
                  f"consistent={r['consistent']}")
        except KeyError as exc:
            print(f"  [ERROR] {exc}")

    print()
    print("Both approaches use identical inputs (SCENARIOS fixture).")
    print("Simulation: relevance is checked by a local keyword table, not an AI model.")
