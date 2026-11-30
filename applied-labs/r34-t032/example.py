"""R34-T032 - capability negotiation (boundary-case lesson extension).

Lesson: "2.2 IAM zero trust architecture.md".

Zero trust says "never trust, always verify" and grant least privilege. Here a
client and a server each declare the capabilities they support; the session may
only use the *intersection*, and any call to a capability outside it is rejected
before it is dispatched.

  client {tools, resources}  x  server {tools, prompts}  ->  negotiated {tools}
  call("resources")  ->  rejected before dispatch

Boundary decision: a capability is allowed if and only if it is a member of
client & server. Exactly-equal sets are the largest valid case; an empty
intersection is valid to negotiate but every call is then rejected; names are
matched exactly (case-sensitive) so "Tools" is NOT "tools"; unknown names or
non-set input are invalid and raise ValueError/TypeError.

SIMULATION: this is an in-memory model. No network protocol, identity provider
or real server is involved.

Run:  python3 example.py
"""

from __future__ import annotations

import json

KNOWN_CAPABILITIES = frozenset({"tools", "resources", "prompts"})


class CapabilityError(Exception):
    """Raised when a call targets a capability that was not negotiated."""


def _validate(name: str, caps) -> frozenset:
    if not isinstance(caps, (set, frozenset)):
        raise TypeError(f"{name} capabilities must be a set, got {type(caps).__name__}")
    unknown = set(caps) - KNOWN_CAPABILITIES
    if unknown:
        raise ValueError(f"{name} declared unknown capabilities: {sorted(unknown)}")
    return frozenset(caps)


def negotiate(client, server) -> frozenset:
    """Return the capabilities both sides support (least privilege)."""
    return _validate("client", client) & _validate("server", server)


class Session:
    def __init__(self, client, server):
        self.negotiated = negotiate(client, server)
        self.dispatched: list[str] = []  # proves rejected calls never reached dispatch

    def call(self, capability: str, payload=None):
        if capability not in self.negotiated:
            raise CapabilityError(f"'{capability}' was not negotiated; allowed: {sorted(self.negotiated)}")
        self.dispatched.append(capability)
        return {"capability": capability, "payload": payload, "status": "dispatched"}


# Fixture emphasising smallest valid, boundary and invalid cases.
CASES = [
    {"name": "spec example", "client": {"tools", "resources"}, "server": {"tools", "prompts"},
     "expect": ["tools"]},
    {"name": "smallest valid (single shared capability)", "client": {"tools"}, "server": {"tools"},
     "expect": ["tools"]},
    {"name": "boundary: identical sets", "client": set(KNOWN_CAPABILITIES), "server": set(KNOWN_CAPABILITIES),
     "expect": ["prompts", "resources", "tools"]},
    {"name": "boundary: empty intersection", "client": {"resources"}, "server": {"prompts"},
     "expect": []},
    {"name": "boundary: one side empty", "client": set(), "server": {"tools"}, "expect": []},
    {"name": "invalid: unknown capability", "client": {"tools", "admin"}, "server": {"tools"},
     "expect": "ValueError"},
    {"name": "invalid: list instead of set", "client": ["tools"], "server": {"tools"},
     "expect": "TypeError"},
]

FIXTURE = {"cases": CASES, "known_capabilities": KNOWN_CAPABILITIES}


def run_case(case):
    try:
        return sorted(negotiate(case["client"], case["server"]))
    except (ValueError, TypeError) as e:
        return type(e).__name__


if __name__ == "__main__":
    for case in CASES:
        print(json.dumps({"case": case["name"], "result": run_case(case)}))
    s = Session({"tools", "resources"}, {"tools", "prompts"})
    print(json.dumps(s.call("tools")))
    try:
        s.call("resources")
    except CapabilityError as e:
        print(json.dumps({"rejected": "resources", "reason": str(e), "dispatched": s.dispatched}))
