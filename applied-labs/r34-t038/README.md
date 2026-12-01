# Applied Lab R34-T038: Offline CIDR Allowlist Classifier

This local lab extends [3.1 Networking key concepts.md](../../3.1%20Networking%20key%20concepts.md) by classifying local RFC 5737 sample IP addresses against an allowlisted CIDR (`192.0.2.0/24`) using Python's standard `ipaddress` library.

> **Simulation Notice:** This is a **deterministic local offline simulation** over static JSON fixtures (`fixtures.json`). It performs **zero network scanning or packet transmission** and makes no claim about real hardware, cloud firewalls, or trained AI models.

## Contract

- `192.0.2.1` belongs to `192.0.2.0/24` → `"allow"` (`allowed: true`)
- `198.51.100.1` does not belong to `192.0.2.0/24` → `"deny"` (`allowed: false`)
- Malformed IP addresses or malformed/non-strict CIDRs are rejected with `ValueError` and a non-zero CLI exit code.
- Supports two boundary policies: `include_subnet_bounds` (raw CIDR containment) and `unicast_hosts_only` (denies IPv4 network `.0` and broadcast `.255` addresses).

## Prerequisite Tools

- `python3` (Python 3.9+ standard library `ipaddress`, `json`, `argparse`; zero external packages)

## Exact Invocation

From the repository root:

```bash
python3 ./applied-labs/r34-t038/example.py
```

## Regression Test Invocation

```bash
python3 -m unittest discover -s ./applied-labs/r34-t038 -p "test_*.py"
```
