"""R34-T033 - security-scenario rubric checker (offline service adapter).

Lesson: "1.4 Security practices and documentation.md".

In a real organisation the list of approved controls for each threat would come
from an external source - for example a policy/standards register or a GRC
service. Here that external dependency is put behind a callable interface
(``ControlCatalog``) and a deterministic local adapter (``LocalControlCatalog``)
is supplied instead.

SIMULATION / MOCK: ``LocalControlCatalog`` is an in-memory dictionary. It does
NOT establish any real-service behaviour: authentication, network failures or
timeouts, rate limits, pagination, data freshness (policies being updated), or
the real register's naming of controls. The checker only verifies the stated
structural rubric; a human still judges the quality of the explanation.

Run:  python3 example.py
"""

from __future__ import annotations

import json
from typing import Callable, Optional, Protocol

REQUIRED_FIELDS = ("asset", "threat", "control", "residual_risk")
PASS, FAIL, REVIEW = "pass", "fail", "review"


class ControlCatalog(Protocol):
    """Callable interface: threat name -> set of approved controls (or None if unknown)."""

    def __call__(self, threat: str) -> Optional[set]:
        ...


class LocalControlCatalog:
    """Deterministic offline adapter. Mirrors lesson 1.4: controls come from policy/standards."""

    def __init__(self, table: dict[str, set]):
        self._table = {k.lower(): {c.lower() for c in v} for k, v in table.items()}
        self.calls: list[str] = []  # lets tests prove the dependency was used

    def __call__(self, threat: str) -> Optional[set]:
        self.calls.append(threat)
        found = self._table.get(threat.lower())
        return set(found) if found is not None else None


# Fixture: a tiny fictional "security standards register".
STANDARDS_REGISTER = {
    "weak passwords": {"password policy", "multi-factor authentication"},
    "unpatched software": {"patch management baseline", "vulnerability scanning"},
    "lost laptop": {"full disk encryption", "remote wipe procedure"},
}

SCENARIOS = [
    {"id": "S1-complete", "asset": "staff VPN accounts", "threat": "weak passwords",
     "control": "multi-factor authentication",
     "residual_risk": "MFA fatigue attacks are still possible"},
    {"id": "S2-missing-asset", "asset": "   ", "threat": "unpatched software",
     "control": "patch management baseline",
     "residual_risk": "zero-day flaws before a patch exists"},
    {"id": "S3-unrelated-control", "asset": "sales team laptops", "threat": "lost laptop",
     "control": "password policy",
     "residual_risk": "data on the disk can still be read"},
]


def check_scenario(scenario: dict, catalog: Callable[[str], Optional[set]]) -> dict:
    """Apply the structural rubric, asking ``catalog`` which controls fit the threat."""
    sid = scenario.get("id")
    missing = [f for f in REQUIRED_FIELDS if not str(scenario.get(f, "")).strip()]
    if missing:
        return {"id": sid, "status": FAIL, "reasons": [f"missing {f}" for f in missing]}

    threat = scenario["threat"].strip().lower()
    control = scenario["control"].strip().lower()
    allowed = catalog(threat)
    if allowed is None:
        return {"id": sid, "status": REVIEW, "reasons": [f"threat '{threat}' not in catalog"]}
    if control not in allowed:
        return {"id": sid, "status": REVIEW,
                "reasons": [f"control '{control}' is not related to threat '{threat}'"]}
    return {"id": sid, "status": PASS, "reasons": []}


FIXTURE = {"scenarios": SCENARIOS, "standards_register": STANDARDS_REGISTER}


if __name__ == "__main__":
    catalog = LocalControlCatalog(STANDARDS_REGISTER)
    for s in SCENARIOS:
        print(json.dumps(check_scenario(s, catalog)))
