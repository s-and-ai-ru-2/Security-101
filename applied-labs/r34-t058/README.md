# Applied Lab R34-T058 — Network-range classification: failure and recovery

**Lesson:** 3.1 Networking key concepts · Module 3: Network Security  
**Task:** R34-T058 · Failure and recovery example  
**Student:** Aditya Sharma (2601010012)

---

## What this lab does

This lab classifies sample IP addresses against an allowlisted CIDR using
Python's standard `ipaddress` module. It illustrates the IP-addressing and
network-bounds concepts from the lesson, and demonstrates a **failure and
recovery** pattern: when a batch contains malformed or missing addresses,
each error is captured and explained without halting the classifier — the
next valid address is processed normally.

No scanning is performed. All addresses are static local fixtures from
RFC 5737 TEST-NET ranges (never routable).

### Contract

| Input | Expected verdict |
|---|---|
| `192.0.2.1` | **ALLOW** — inside `192.0.2.0/24` |
| `198.51.100.1` | **DENY** — outside `192.0.2.0/24` |
| `"not-an-ip"` | **INVALID** — `ValueError` from `ipaddress.ip_address()` |
| `""` (empty) | **INVALID** — missing data |
| `"999.0.0.1"` | **INVALID** — out-of-range octet |

---

## Failure and recovery pattern

`classify_batch()` processes a list of raw address strings in order.

1. For each address it calls `ipaddress.ip_address()`.
2. If that raises `ValueError`, the error is caught and recorded with a
   human-readable explanation inside a `ClassificationResult(verdict=INVALID)`.
3. Classification continues with the next address — no exception propagates,
   no entry is silently dropped.

The caller always receives one `ClassificationResult` per input.

---

## How to run

**Prerequisites:** Python 3 standard library. No `pip install` required;
`ipaddress` is built-in since Python 3.3. No model, paid service, GPU or
physical device needed.

```bash
# From the repository root:

# Run the tests
python3 -m unittest discover -s ./applied-labs/r34-t058 -p "test_*.py" -v

# Run the CLI example
python3 applied-labs/r34-t058/example.py
```

### Expected test output

```
Ran 37 tests in 0.001s
OK
```

The test runner exits non-zero if any assertion fails.

### Expected CLI output

```
Allowlisted network: 192.0.2.0/24

  ✓ ALLOW    192.0.2.1             → in 192.0.2.0/24
  ✗ DENY     198.51.100.1          → in 192.0.2.0/24
  ⚠ INVALID  'not-an-ip'           → ValueError from ipaddress.ip_address(): ...
  ⚠ INVALID  ''                    → Empty or whitespace-only address: nothing to parse.
  ⚠ INVALID  '999.0.0.1'           → ValueError from ipaddress.ip_address(): ...
  ✓ ALLOW    192.0.2.254           → in 192.0.2.0/24
  ✗ DENY     192.0.3.1             → in 192.0.2.0/24

Failure and recovery demonstration:
  First invalid entry : 'not-an-ip'
  Error explanation   : ValueError from ipaddress.ip_address(): ...
  Recovery — next valid result: '192.0.2.254' → ALLOW
```

---

## Simulation / mock disclosure

Classification is computed by Python's `ipaddress` standard library module.
No real network is queried. No claim is made about routable behaviour, cloud
service performance, or real hardware.

---

## Scope and limitations

- The classifier checks membership in a single CIDR only.
- IPv6 addresses are syntactically valid but the fixture CIDR is IPv4;
  an IPv6 address passed to an IPv4 network raises `TypeError` (not covered here).
- No scanning, probing or reachability test is performed.
- Human review is required to decide whether a CIDR allowlist is appropriate
  for a given environment.

---

## Files

| File | Purpose |
|---|---|
| `example.py` | Classifier — `classify_address`, `classify_batch`, `ClassificationResult` |
| `test_example.py` | 37 tests — contract, malformed inputs, failure/recovery, boundary, sensitivity |
| `README.md` | This file |

Evidence (inputs, expected vs actual, tool versions): `work/R34-T058/run_output.txt`
