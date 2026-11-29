"""Unit tests for simulated capability negotiation and pre-dispatch gating."""

from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

_HERE = Path(__file__).resolve().parent
if str(_HERE) not in sys.path:
    sys.path.insert(0, str(_HERE))

from example import (  # noqa: E402
    CapabilityNotNegotiatedError,
    SimulatedEndpoint,
    invoke_capability,
    negotiate_capabilities,
    run_fixture,
)


class CapabilityNegotiationTests(unittest.TestCase):
    """Test smallest valid, boundary, and invalid pre-dispatch rejection cases."""

    def test_negotiate_tools_intersection_and_valid_dispatch(self) -> None:
        session = negotiate_capabilities({"tools", "resources"}, {"tools", "prompts"})
        self.assertEqual(session.negotiated, frozenset({"tools"}))

        server = SimulatedEndpoint(role="simulated-server", capabilities={"tools", "prompts"})
        response = invoke_capability(
            session=session,
            server=server,
            capability="tools",
            action="ping",
            payload={"probe": "minimal"},
        )
        self.assertEqual(response["status"], "ok")
        self.assertTrue(response["simulated"])
        self.assertEqual(len(server.dispatched_calls), 1)

    def test_boundary_empty_capability_sets_reject_before_dispatch(self) -> None:
        session = negotiate_capabilities(set(), {"tools"})
        self.assertEqual(session.negotiated, frozenset())
        self.assertFalse(session.allows("tools"))

        server = SimulatedEndpoint(role="simulated-server", capabilities={"tools"})
        with self.assertRaises(CapabilityNotNegotiatedError):
            invoke_capability(session=session, server=server, capability="tools", action="ping")
        self.assertEqual(len(server.dispatched_calls), 0)

    def test_invalid_unnegotiated_resources_rejected_before_dispatch(self) -> None:
        session = negotiate_capabilities({"tools", "resources"}, {"tools", "prompts"})
        server = SimulatedEndpoint(role="simulated-server", capabilities={"tools", "prompts"})

        with self.assertRaises(CapabilityNotNegotiatedError):
            invoke_capability(
                session=session,
                server=server,
                capability="resources",
                action="read",
                payload={"uri": "local://secret"},
            )
        self.assertEqual(server.dispatched_calls, [])

    def test_fresh_process_fixture_output(self) -> None:
        script_path = _HERE / "example.py"
        completed = subprocess.run(
            [sys.executable, str(script_path)],
            check=True,
            capture_output=True,
            text=True,
        )
        data = json.loads(completed.stdout)
        self.assertEqual(data["negotiated"], ["tools"])
        self.assertTrue(data["boundary_case"]["rejected_before_dispatch"])
        self.assertTrue(data["invalid_case"]["rejected_before_dispatch"])
        self.assertTrue(data["invalid_case"]["server_dispatch_count_unchanged"])

        fixture_summary = run_fixture()
        self.assertEqual(fixture_summary["negotiated"], ["tools"])


if __name__ == "__main__":
    unittest.main()
