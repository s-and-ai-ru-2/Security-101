"""R34-T035 - capability negotiation (refactor the teaching example).

Lesson: "4.2 SecOps zero trust architecture.md".

Contract: intersect client and server capability sets and reject any call to a
capability that was not negotiated, before dispatch - and record the decision
so a SecOps team has an audit trail.
  client {tools, resources} x server {tools, prompts} -> {tools};
  call("resources") is rejected before dispatch.

Two versions with the same contract:
  * ``BaselineSession``   - correct first version; negotiation, gating and audit
                            logging are all inline in one class.
  * ``RefactoredSession`` - one named responsibility, the *gate decision*, is
                            extracted into ``CapabilityGate``. Behaviour is
                            unchanged; tests prove before/after equivalence.

SIMULATION: in-memory only; the "audit log" is a Python list, not a SIEM.

Run:  python3 example.py
"""

from __future__ import annotations

import json


class CapabilityError(Exception):
    pass


# ---------------------------------------------------------------- baseline ---
class BaselineSession:
    def __init__(self, client: set, server: set):
        self.negotiated = frozenset(client) & frozenset(server)
        self.audit: list[tuple[str, str]] = []
        self.dispatched: list[str] = []

    def call(self, capability: str, payload=None):
        if capability not in self.negotiated:
            self.audit.append(("deny", capability))
            raise CapabilityError(f"'{capability}' not negotiated")
        self.audit.append(("allow", capability))
        self.dispatched.append(capability)
        return {"capability": capability, "payload": payload, "status": "dispatched"}


# -------------------------------------------------------------- refactored ---
class CapabilityGate:
    """Extracted responsibility: decide allow/deny and record it for audit."""

    def __init__(self, client: set, server: set):
        self.negotiated = frozenset(client) & frozenset(server)
        self.audit: list[tuple[str, str]] = []

    def check(self, capability: str) -> None:
        allowed = capability in self.negotiated
        self.audit.append(("allow" if allowed else "deny", capability))
        if not allowed:
            raise CapabilityError(f"'{capability}' not negotiated")


class RefactoredSession:
    def __init__(self, client: set, server: set):
        self.gate = CapabilityGate(client, server)
        self.dispatched: list[str] = []

    @property
    def negotiated(self):
        return self.gate.negotiated

    @property
    def audit(self):
        return self.gate.audit

    def call(self, capability: str, payload=None):
        self.gate.check(capability)  # gate runs before dispatch
        self.dispatched.append(capability)
        return {"capability": capability, "payload": payload, "status": "dispatched"}


# ------------------------------------------------------------------ fixture --
CASES = [
    {"client": {"tools", "resources"}, "server": {"tools", "prompts"}, "calls": ["tools", "resources", "prompts"]},
    {"client": {"tools"}, "server": {"tools"}, "calls": ["tools", "tools"]},
    {"client": {"resources"}, "server": {"prompts"}, "calls": ["resources", "prompts"]},
    {"client": set(), "server": {"tools"}, "calls": ["tools"]},
]

FIXTURE = {"cases": CASES}


def observe(session_cls, case) -> dict:
    """Run one case and capture everything externally visible."""
    s = session_cls(case["client"], case["server"])
    outcomes = []
    for cap in case["calls"]:
        try:
            outcomes.append(s.call(cap)["status"])
        except CapabilityError:
            outcomes.append("rejected")
    return {"negotiated": sorted(s.negotiated), "outcomes": outcomes,
            "dispatched": list(s.dispatched), "audit": list(s.audit)}


if __name__ == "__main__":
    for case in CASES:
        before, after = observe(BaselineSession, case), observe(RefactoredSession, case)
        print(json.dumps({"client": sorted(case["client"]), "server": sorted(case["server"]),
                          "result": after, "equivalent": before == after}))
