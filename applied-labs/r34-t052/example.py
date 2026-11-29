"""Simulated capability negotiation and pre-dispatch gating for zero trust."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any


class CapabilityNotNegotiatedError(PermissionError):
    """Raised before dispatch when a requested capability was not negotiated."""


@dataclass(frozen=True)
class NegotiationResult:
    """Result of intersecting client and server capability sets."""

    client_capabilities: frozenset[str]
    server_capabilities: frozenset[str]
    negotiated: frozenset[str]

    def allows(self, capability: str) -> bool:
        return capability in self.negotiated


@dataclass
class SimulatedEndpoint:
    """Local simulation of a zero-trust endpoint (no network, cloud, or hardware)."""

    role: str
    capabilities: set[str]
    dispatched_calls: list[tuple[str, str, dict[str, Any]]] = field(default_factory=list)

    def handle(self, capability: str, action: str, payload: dict[str, Any]) -> dict[str, Any]:
        self.dispatched_calls.append((capability, action, payload))
        return {
            "status": "ok",
            "simulated": True,
            "role": self.role,
            "capability": capability,
            "action": action,
            "echo": payload,
        }


def negotiate_capabilities(
    client_caps: set[str] | frozenset[str],
    server_caps: set[str] | frozenset[str],
) -> NegotiationResult:
    """Intersect client and server capabilities. Empty sets are valid boundary inputs."""
    client_set = frozenset(client_caps)
    server_set = frozenset(server_caps)
    return NegotiationResult(
        client_capabilities=client_set,
        server_capabilities=server_set,
        negotiated=client_set & server_set,
    )


def invoke_capability(
    session: NegotiationResult,
    server: SimulatedEndpoint,
    capability: str,
    action: str,
    payload: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Gate capability invocation before dispatch; reject if not in negotiated set."""
    if not session.allows(capability):
        raise CapabilityNotNegotiatedError(
            f"Rejected before dispatch: capability '{capability}' not in negotiated set "
            f"{sorted(session.negotiated)}"
        )
    return server.handle(capability=capability, action=action, payload=payload or {})


def run_fixture() -> dict[str, Any]:
    """Run smallest valid, boundary, and invalid cases using a local simulated fixture."""
    client_caps = {"tools", "resources"}
    server_caps = {"tools", "prompts"}
    session = negotiate_capabilities(client_caps, server_caps)
    server = SimulatedEndpoint(role="simulated-server", capabilities=set(server_caps))

    # 1. Smallest valid case: negotiated capability 'tools' is allowed and dispatched.
    valid_result = invoke_capability(
        session=session,
        server=server,
        capability="tools",
        action="ping",
        payload={"probe": "minimal"},
    )

    # 2. Boundary case: empty capability intersection -> nothing negotiated.
    empty_session = negotiate_capabilities(set(), {"tools"})
    boundary_rejected = False
    boundary_error = ""
    try:
        invoke_capability(session=empty_session, server=server, capability="tools", action="ping")
    except CapabilityNotNegotiatedError as exc:
        boundary_rejected = True
        boundary_error = str(exc)

    # 3. Invalid case: 'resources' is in client_caps but not server_caps -> rejected pre-dispatch.
    invalid_rejected = False
    invalid_error = ""
    dispatches_before = len(server.dispatched_calls)
    try:
        invoke_capability(
            session=session,
            server=server,
            capability="resources",
            action="read",
            payload={"uri": "local://secret"},
        )
    except CapabilityNotNegotiatedError as exc:
        invalid_rejected = True
        invalid_error = str(exc)
    dispatches_after = len(server.dispatched_calls)

    return {
        "negotiated": sorted(session.negotiated),
        "valid_case": {
            "capability": "tools",
            "dispatched": True,
            "result": valid_result,
        },
        "boundary_case": {
            "client": [],
            "server": ["tools"],
            "negotiated": sorted(empty_session.negotiated),
            "rejected_before_dispatch": boundary_rejected,
            "error": boundary_error,
        },
        "invalid_case": {
            "capability": "resources",
            "rejected_before_dispatch": invalid_rejected,
            "server_dispatch_count_unchanged": dispatches_before == dispatches_after,
            "total_server_dispatches": dispatches_after,
            "error": invalid_error,
        },
    }


def main() -> None:
    print(json.dumps(run_fixture(), indent=2))


if __name__ == "__main__":
    main()
