"""
Applied Lab R34-T058 — Network-range classification: failure and recovery
Lesson: 3.1 Networking key concepts (Module 3: Network Security)

This module classifies sample IP addresses against an allowlisted CIDR
using Python's standard `ipaddress` library. No scanning is performed;
all addresses are static local fixtures.

Contract
--------
  - 192.0.2.1   belongs to  192.0.2.0/24   → ALLOW
  - 198.51.100.1 does NOT belong to 192.0.2.0/24 → DENY
  - Malformed input (e.g. "not-an-ip", "", "999.0.0.1") → raises ValueError
    which is caught, explained, and logged; the classifier then recovers
    and continues processing subsequent valid addresses.

Both addresses (192.0.2.0/24 and 198.51.100.0/24) are IANA TEST-NET ranges
reserved for documentation and examples (RFC 5737). They are never routable.

Contribution focus: failure and recovery
-----------------------------------------
`classify_batch()` processes a list of raw address strings. When it
encounters a malformed address, it:
  1. Catches the ValueError raised by ipaddress.ip_address().
  2. Records the error with a human-readable explanation.
  3. Marks that entry as INVALID in the result.
  4. Continues to the next address (recovery).

The caller receives a result for every input, including errors, so
nothing is silently dropped.

Simulation note: address classification is computed locally by the
standard library. No external service, model download, GPU or physical
device is involved.
"""

from __future__ import annotations

import ipaddress
from typing import Any

# ---------------------------------------------------------------------------
# Allowlisted CIDR (documentation range, RFC 5737 — never routable)
# ---------------------------------------------------------------------------
ALLOWLIST_CIDR = "192.0.2.0/24"
ALLOWLIST_NETWORK = ipaddress.ip_network(ALLOWLIST_CIDR)

# ---------------------------------------------------------------------------
# Fixture addresses
# ---------------------------------------------------------------------------
FIXTURE_ADDRESSES: list[str] = [
    "192.0.2.1",       # inside ALLOWLIST_CIDR  → ALLOW
    "198.51.100.1",    # outside ALLOWLIST_CIDR → DENY
    "not-an-ip",       # malformed              → INVALID (failure case)
    "",                # empty string           → INVALID (missing-data case)
    "999.0.0.1",       # out-of-range octet     → INVALID
    "192.0.2.254",     # last usable in /24     → ALLOW (boundary)
    "192.0.3.1",       # just outside /24       → DENY  (boundary)
]

# ---------------------------------------------------------------------------
# Core classifier
# ---------------------------------------------------------------------------

class ClassificationResult:
    """Holds the outcome of classifying one address string."""

    ALLOW   = "ALLOW"
    DENY    = "DENY"
    INVALID = "INVALID"

    def __init__(
        self,
        raw: str,
        verdict: str,
        network: str | None = None,
        error: str | None = None,
    ) -> None:
        self.raw     = raw
        self.verdict = verdict
        self.network = network
        self.error   = error

    def __repr__(self) -> str:
        if self.verdict == self.INVALID:
            return f"ClassificationResult(raw={self.raw!r}, verdict=INVALID, error={self.error!r})"
        return (
            f"ClassificationResult(raw={self.raw!r}, verdict={self.verdict}, "
            f"network={self.network!r})"
        )


def classify_address(
    raw: str,
    network: ipaddress.IPv4Network | ipaddress.IPv6Network = ALLOWLIST_NETWORK,
) -> ClassificationResult:
    """
    Classify a single raw address string against *network*.

    Returns a ClassificationResult with verdict ALLOW, DENY, or INVALID.
    Does NOT raise; errors are captured inside the result.
    """
    if not raw or not raw.strip():
        return ClassificationResult(
            raw=raw,
            verdict=ClassificationResult.INVALID,
            error="Empty or whitespace-only address: nothing to parse.",
        )

    try:
        addr = ipaddress.ip_address(raw.strip())
    except ValueError as exc:
        # Failure case — explain the error, do not propagate
        return ClassificationResult(
            raw=raw,
            verdict=ClassificationResult.INVALID,
            error=f"ValueError from ipaddress.ip_address(): {exc}",
        )

    verdict = (
        ClassificationResult.ALLOW
        if addr in network
        else ClassificationResult.DENY
    )
    return ClassificationResult(raw=raw, verdict=verdict, network=str(network))


def classify_batch(
    addresses: list[str],
    network: ipaddress.IPv4Network | ipaddress.IPv6Network = ALLOWLIST_NETWORK,
) -> list[ClassificationResult]:
    """
    Classify every address in *addresses* against *network*.

    Failure and recovery: each address is processed independently.
    A malformed entry is recorded as INVALID; subsequent valid entries
    continue to be classified normally — nothing is silently dropped.
    """
    return [classify_address(addr, network) for addr in addresses]


# ---------------------------------------------------------------------------
# CLI entry point
# ---------------------------------------------------------------------------

_VERDICT_ICON = {
    ClassificationResult.ALLOW:   "✓ ALLOW  ",
    ClassificationResult.DENY:    "✗ DENY   ",
    ClassificationResult.INVALID: "⚠ INVALID",
}


def _print_results(results: list[ClassificationResult], network_str: str) -> None:
    print(f"  Allowlisted network: {network_str}")
    print()
    for r in results:
        icon = _VERDICT_ICON[r.verdict]
        if r.verdict == ClassificationResult.INVALID:
            print(f"  {icon}  {r.raw!r:<20}  → {r.error}")
        else:
            print(f"  {icon}  {r.raw:<20}  → in {r.network}")
    print()


if __name__ == "__main__":
    print("=" * 70)
    print("Network-range classification — failure and recovery (R34-T058)")
    print("Lesson: 3.1 Networking key concepts")
    print("=" * 70)
    print()
    print("All addresses are local fixtures (RFC 5737 TEST-NET ranges).")
    print("No scanning is performed. Standard library ipaddress only.")
    print()

    results = classify_batch(FIXTURE_ADDRESSES)
    _print_results(results, ALLOWLIST_CIDR)

    # Highlight the failure-and-recovery sequence
    print("Failure and recovery demonstration:")
    print("  The batch processes addresses in order. When a malformed address")
    print("  is encountered, the error is captured and explained; classification")
    print("  continues with the next address without raising an exception.")
    print()
    invalid_items = [r for r in results if r.verdict == ClassificationResult.INVALID]
    valid_after   = [r for r in results[results.index(invalid_items[0]):] 
                     if r.verdict != ClassificationResult.INVALID]
    print(f"  First invalid entry : {invalid_items[0].raw!r}")
    print(f"  Error explanation   : {invalid_items[0].error}")
    if valid_after:
        print(f"  Recovery — next valid result: "
              f"{valid_after[0].raw!r} → {valid_after[0].verdict}")
    print()
    print("Simulation: classification is computed by Python's ipaddress module.")
    print("No real network is queried; no claim is made about routable behaviour.")
