#!/usr/bin/env python3
"""
Offline CIDR allowlist classifier for Lesson 3.1 (Networking key concepts).

Uses Python's standard `ipaddress` library to parse and classify local sample
IP addresses against an allowlisted CIDR block. Performs zero network I/O and
no active or passive scanning.

Simulation note: Uses small local JSON fixtures (RFC 5737 documentation IPs)
and deterministic `ipaddress` containment rules; no real hardware, cloud
firewall, or trained AI model is involved.
"""

from __future__ import annotations

import argparse
import ipaddress
import json
import sys
from pathlib import Path
from typing import Any

VALID_BOUNDARY_POLICIES: frozenset[str] = frozenset(
    {"include_subnet_bounds", "unicast_hosts_only"}
)


def parse_allowlist_network(cidr: str) -> ipaddress.IPv4Network | ipaddress.IPv6Network:
    """Parse an allowlist CIDR strictly (rejecting non-zero host bits and invalid syntax)."""
    if not isinstance(cidr, str) or not cidr.strip():
        raise ValueError("Allowlist CIDR must be a non-empty string.")
    try:
        return ipaddress.ip_network(cidr.strip(), strict=True)
    except ValueError as exc:
        raise ValueError(f"Malformed allowlist CIDR '{cidr}': {exc}") from exc


def parse_ip_address(address: str) -> ipaddress.IPv4Address | ipaddress.IPv6Address:
    """Parse a single IP address string strictly (no CIDR suffix or invalid octets)."""
    if not isinstance(address, str) or not address.strip():
        raise ValueError("IP address must be a non-empty string.")
    try:
        return ipaddress.ip_address(address.strip())
    except ValueError as exc:
        raise ValueError(f"Malformed IP address '{address}': {exc}") from exc


def classify_address(
    address: str,
    allowlist_cidr: str,
    boundary_policy: str = "include_subnet_bounds",
) -> dict[str, Any]:
    """Classify one IP address against an allowlisted CIDR using a boundary policy."""
    if boundary_policy not in VALID_BOUNDARY_POLICIES:
        raise ValueError(
            f"Unsupported boundary_policy '{boundary_policy}'. "
            f"Expected one of: {', '.join(sorted(VALID_BOUNDARY_POLICIES))}."
        )

    network = parse_allowlist_network(allowlist_cidr)
    ip_obj = parse_ip_address(address)

    in_cidr = ip_obj in network
    is_boundary_reserved = False

    if boundary_policy == "unicast_hosts_only" and in_cidr and network.num_addresses > 2:
        if ip_obj == network.network_address or ip_obj == network.broadcast_address:
            is_boundary_reserved = True
            allowed = False
        else:
            allowed = True
    else:
        allowed = in_cidr

    return {
        "address": str(ip_obj),
        "allowlist_cidr": str(network),
        "boundary_policy": boundary_policy,
        "in_cidr": in_cidr,
        "is_boundary_reserved": is_boundary_reserved,
        "allowed": allowed,
        "decision": "allow" if allowed else "deny",
        "simulation": True,
    }


def classify_samples(
    samples: list[dict[str, Any]],
    allowlist_cidr: str,
    boundary_policy: str = "include_subnet_bounds",
) -> list[dict[str, Any]]:
    """Classify a list of sample dicts containing 'sample_id' and 'address'."""
    if not isinstance(samples, list):
        raise ValueError("'samples' must be a JSON list.")

    # Validate network and policy even when samples is empty.
    parse_allowlist_network(allowlist_cidr)
    if boundary_policy not in VALID_BOUNDARY_POLICIES:
        raise ValueError(
            f"Unsupported boundary_policy '{boundary_policy}'. "
            f"Expected one of: {', '.join(sorted(VALID_BOUNDARY_POLICIES))}."
        )

    results: list[dict[str, Any]] = []
    for sample in samples:
        if not isinstance(sample, dict):
            raise ValueError("Each sample entry must be a JSON object.")
        sample_id = sample.get("sample_id")
        if not isinstance(sample_id, str) or not sample_id.strip():
            raise ValueError("Each sample must include a non-empty string 'sample_id'.")
        if "address" not in sample:
            raise ValueError(f"Sample '{sample_id}' is missing required field 'address'.")

        classified = classify_address(
            sample["address"],
            allowlist_cidr=allowlist_cidr,
            boundary_policy=boundary_policy,
        )
        results.append({"sample_id": sample_id, **classified})

    return results


def load_and_classify(
    fixture_path: Path,
    boundary_policy_override: str | None = None,
) -> dict[str, Any]:
    """Load local fixture JSON and classify all sample addresses offline."""
    if not fixture_path.exists():
        raise FileNotFoundError(f"Fixture file not found: {fixture_path}")

    with fixture_path.open("r", encoding="utf-8") as handle:
        payload = json.load(handle)

    if not isinstance(payload, dict):
        raise ValueError("Fixture JSON must be a JSON object.")
    if "allowlist_cidr" not in payload or "samples" not in payload:
        raise ValueError("Fixture JSON must contain 'allowlist_cidr' and 'samples'.")

    policy = boundary_policy_override or payload.get("boundary_policy", "include_subnet_bounds")
    results = classify_samples(
        payload["samples"],
        allowlist_cidr=payload["allowlist_cidr"],
        boundary_policy=policy,
    )
    return {
        "simulation": True,
        "fixture": fixture_path.name,
        "allowlist_cidr": str(parse_allowlist_network(payload["allowlist_cidr"])),
        "boundary_policy": policy,
        "results": results,
    }


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify local sample IP addresses against an allowlisted CIDR offline."
    )
    parser.add_argument(
        "--fixture",
        type=Path,
        default=Path(__file__).with_name("fixtures.json"),
        help="Path to the local CIDR sample fixture JSON (default: fixtures.json).",
    )
    parser.add_argument(
        "--boundary-policy",
        choices=sorted(VALID_BOUNDARY_POLICIES),
        default=None,
        help="Optional override for boundary_policy.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        output = load_and_classify(
            args.fixture,
            boundary_policy_override=args.boundary_policy,
        )
    except (FileNotFoundError, json.JSONDecodeError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print(json.dumps(output, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
