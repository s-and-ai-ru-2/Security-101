"""
Applied Lab R34-T059 — Security-scenario rubric checker
Lesson: 6.3 End of module quiz (Module 6: Infrastructure Security)

This module implements a structural rubric checker for fictional infrastructure-
security scenarios (patching, container security, CSPM misconfigurations, etc.).

Each scenario is encoded as:
  asset        – the resource or value being protected
  threat       – the named adversarial action targeting the asset
  control      – the countermeasure applied
  residual_risk – risk remaining after the control is applied

The checker verifies:
  1. All four fields are present and non-empty (completeness).
  2. The control is conceptually related to the named threat
     (internal consistency check via a simple keyword mapping).

Human review is required to judge the *quality* of explanations.
The checker only verifies the stated structural rubric.

Evaluation experiment (R34-T059)
---------------------------------
Three keyword-table configurations of increasing strictness are compared
using PRECISION, RECALL, and F1-score on a small labelled fixture set.

  Config S (small)   – 4 threat keywords, 2 control keywords each
  Config M (medium)  – 8 threat keywords, 4 control keywords each
  Config L (large)   – 12 threat keywords, 6 control keywords each

The metric measures structural checking correctness against a hand-labelled
ground-truth table, not real-world threat-modelling accuracy.

Simulation note: all behaviour is local; no AI model, paid provider, GPU or
external service is used.  No claim is made about real hardware, cloud-service
behaviour, or trained-model performance.
"""

from __future__ import annotations

from typing import Any

# ---------------------------------------------------------------------------
# Domain fixtures — three fictional infrastructure-security scenarios
# ---------------------------------------------------------------------------

SCENARIOS: list[dict[str, str]] = [
    {
        "id": "S1",
        "name": "Unpatched container image",
        "asset": "Production container running customer billing service",
        "threat": "Exploitation of unpatched CVE in base container image",
        "control": "Automated image vulnerability scanning and mandatory patching policy",
        "residual_risk": "Zero-day vulnerabilities not yet in CVE database",
    },
    {
        "id": "S2",
        "name": "Missing asset",
        "asset": "",                        # deliberately incomplete
        "threat": "Cloud storage misconfiguration exposing sensitive backup data",
        "control": "CSPM policy enforcing private bucket access controls",
        "residual_risk": "Misconfigured third-party integrations not covered by CSPM",
    },
    {
        "id": "S3",
        "name": "Unrelated control",
        "asset": "Kubernetes cluster hosting microservices",
        "threat": "Privilege escalation via over-permissive RBAC roles in Kubernetes",
        "control": "Annual all-hands company meeting on corporate values",  # unrelated
        "residual_risk": "Service-account token leakage still possible",
    },
]

# ---------------------------------------------------------------------------
# Evaluation experiment — three keyword-table configurations
# ---------------------------------------------------------------------------
# Each configuration maps a threat keyword to a list of valid control keywords.
# Config S is sparse; Config M adds more entries; Config L is the most complete.

CONFIGS: dict[str, dict[str, list[str]]] = {
    "S": {
        # Config S — small (4 threat keywords, 2 control keywords each)
        "patch":         ["patch", "scan"],
        "cve":           ["patch", "scan"],
        "misconfigur":   ["cspm", "policy"],
        "rbac":          ["rbac", "least privilege"],
    },
    "M": {
        # Config M — medium (8 threat keywords, 4 control keywords each)
        "patch":         ["patch", "scan", "vuln", "update"],
        "cve":           ["patch", "scan", "vuln", "update"],
        "misconfigur":   ["cspm", "policy", "posture", "config"],
        "rbac":          ["rbac", "least privilege", "role", "permission"],
        "container":     ["scan", "image", "runtime", "registry"],
        "privilege":     ["rbac", "least privilege", "role", "permission"],
        "cloud storage": ["cspm", "policy", "bucket", "acl"],
        "kubernetes":    ["rbac", "admission", "network policy", "namespace"],
    },
    "L": {
        # Config L — large (12 threat keywords, 6 control keywords each)
        "patch":         ["patch", "scan", "vuln", "update", "remediat", "fix"],
        "cve":           ["patch", "scan", "vuln", "update", "remediat", "fix"],
        "misconfigur":   ["cspm", "policy", "posture", "config", "audit", "enforce"],
        "rbac":          ["rbac", "least privilege", "role", "permission",
                          "access control", "entitlement"],
        "container":     ["scan", "image", "runtime", "registry",
                          "docker", "kubernetes"],
        "privilege":     ["rbac", "least privilege", "role", "permission",
                          "access control", "entitlement"],
        "cloud storage": ["cspm", "policy", "bucket", "acl", "private", "encrypt"],
        "kubernetes":    ["rbac", "admission", "network policy", "namespace",
                          "pod security", "runtime"],
        "exploit":       ["patch", "scan", "waf", "ids", "vuln", "harden"],
        "unpatched":     ["patch", "scan", "vuln", "update", "remediat", "monitor"],
        "exposure":      ["cspm", "policy", "encrypt", "acl", "monitor", "audit"],
        "escalation":    ["rbac", "least privilege", "mfa", "pam",
                          "access control", "entitlement"],
    },
}

REQUIRED_FIELDS: tuple[str, ...] = ("asset", "threat", "control", "residual_risk")

# ---------------------------------------------------------------------------
# Ground-truth labels for the evaluation experiment
# (hand-labelled independently from the keyword configs)
# ---------------------------------------------------------------------------
# Keys are scenario IDs; values are the expected checker outputs.
GROUND_TRUTH: dict[str, dict[str, Any]] = {
    "S1": {"complete": True,  "consistent": True},
    "S2": {"complete": False, "consistent": True},   # missing asset
    "S3": {"complete": True,  "consistent": False},  # unrelated control
}

# ---------------------------------------------------------------------------
# Core checker
# ---------------------------------------------------------------------------

def check_scenario(
    scenario: dict[str, Any],
    config: dict[str, list[str]],
) -> dict[str, Any]:
    """
    Check a single scenario against the given keyword config.

    Returns:
        id           – scenario identifier
        complete     – True if all four fields are non-empty
        consistent   – True | False | "unrecognised"
        issues       – list of human-readable problem strings
    """
    result: dict[str, Any] = {
        "id":         scenario.get("id", "?"),
        "complete":   True,
        "consistent": True,
        "issues":     [],
    }

    # Completeness
    for field in REQUIRED_FIELDS:
        if not scenario.get(field, "").strip():
            result["complete"] = False
            result["issues"].append(f"Missing required field: '{field}'")

    # Consistency (only when both threat and control are present)
    threat   = scenario.get("threat",   "").strip()
    control  = scenario.get("control",  "").strip()
    if threat and control:
        threat_lower   = threat.lower()
        control_lower  = control.lower()
        matched_threat = False
        for threat_kw, control_kws in config.items():
            if threat_kw in threat_lower:
                matched_threat = True
                if any(ckw in control_lower for ckw in control_kws):
                    break          # consistent — stop looking
                else:
                    result["consistent"] = False
                    result["issues"].append(
                        f"Control '{control}' is not related to "
                        f"threat '{threat}' — flagged for review"
                    )
                    break
        if not matched_threat:
            result["consistent"] = "unrecognised"
            result["issues"].append(
                "Threat not in keyword table — human review required"
            )

    return result


def check_all(
    scenarios: list[dict[str, Any]],
    config: dict[str, list[str]],
) -> list[dict[str, Any]]:
    """Run check_scenario for every scenario with the given config."""
    return [check_scenario(s, config) for s in scenarios]


# ---------------------------------------------------------------------------
# Evaluation experiment helpers
# ---------------------------------------------------------------------------

def evaluate_config(
    config_name: str,
    scenarios: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """
    Run the checker with the named config against GROUND_TRUTH and compute
    precision, recall, and F1-score for the 'consistent' field.

    'Positive' is defined as consistent=True (control is related to threat).
    Only scenarios present in GROUND_TRUTH are scored.

    Returns a report dict with per-scenario results and aggregate metrics.
    """
    if scenarios is None:
        scenarios = SCENARIOS
    config = CONFIGS[config_name]
    results = check_all(scenarios, config)

    tp = fp = fn = tn = 0
    per_scenario = []

    for r in results:
        sid = r["id"]
        if sid not in GROUND_TRUTH:
            continue
        gt = GROUND_TRUTH[sid]

        # Only evaluate scenarios where GROUND_TRUTH has a boolean consistent
        gt_consistent = gt["consistent"]
        pred_consistent = r["consistent"]

        # Map "unrecognised" to False for scoring purposes
        pred_bool = pred_consistent is True
        gt_bool   = gt_consistent   is True

        if gt_bool and pred_bool:
            tp += 1
            outcome = "TP"
        elif not gt_bool and not pred_bool:
            tn += 1
            outcome = "TN"
        elif not gt_bool and pred_bool:
            fp += 1
            outcome = "FP"
        else:
            fn += 1
            outcome = "FN"

        per_scenario.append({
            "id":        sid,
            "gt":        gt_bool,
            "pred":      pred_bool,
            "complete":  r["complete"],
            "outcome":   outcome,
            "issues":    r["issues"],
        })

    precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    recall    = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    f1        = (2 * precision * recall / (precision + recall)
                 if (precision + recall) > 0 else 0.0)

    return {
        "config":       config_name,
        "per_scenario": per_scenario,
        "tp": tp, "fp": fp, "fn": fn, "tn": tn,
        "precision":    round(precision, 3),
        "recall":       round(recall, 3),
        "f1":           round(f1, 3),
        "keyword_count": sum(len(v) for v in config.values()),
    }


def run_all_configs(
    scenarios: list[dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    """Evaluate all three configs and return their reports."""
    return [evaluate_config(name, scenarios) for name in ("S", "M", "L")]


# ---------------------------------------------------------------------------
# CLI entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print("=" * 65)
    print("Rubric checker — evaluation experiment (R34-T059)")
    print("Module 6: Infrastructure Security — 6.3 End of module quiz")
    print("=" * 65)
    print()
    print("Three keyword-table configurations (S/M/L) are compared on")
    print("precision, recall and F1-score against a hand-labelled ground truth.")
    print("Simulation: local keyword table only — no AI model or external service.")
    print()

    reports = run_all_configs()

    header = f"{'Config':<8} {'Keywords':<10} {'P':<7} {'R':<7} {'F1':<7} {'TP':<4} {'FP':<4} {'FN':<4} {'TN':<4}"
    print(header)
    print("-" * len(header))
    for rep in reports:
        print(
            f"  {rep['config']:<6} {rep['keyword_count']:<10} "
            f"{rep['precision']:<7.3f} {rep['recall']:<7.3f} {rep['f1']:<7.3f} "
            f"{rep['tp']:<4} {rep['fp']:<4} {rep['fn']:<4} {rep['tn']:<4}"
        )

    print()
    print("Trade-off observation:")
    print("  Config S (sparse): fewer keywords → may miss valid controls (lower recall).")
    print("  Config L (large):  more keywords  → catches more valid controls,")
    print("                     but keyword bloat can introduce false positives.")
    print("  Config M (medium): balances precision and recall on this fixture set.")
    print()
    print("Scenario detail (Config M):")
    m_report = next(r for r in reports if r["config"] == "M")
    for ps in m_report["per_scenario"]:
        status = "PASS" if (ps["complete"] and ps["pred"]) else "FAIL/REVIEW"
        print(f"  [{status}] {ps['id']}: complete={ps['complete']}, "
              f"consistent={ps['pred']} (GT={ps['gt']}, {ps['outcome']})")
        for issue in ps["issues"]:
            print(f"         ⚠  {issue}")
