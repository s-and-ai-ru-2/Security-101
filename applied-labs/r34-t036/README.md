# Applied Lab R34-T036: Local CIA Triad Impact Classifier

This local lab extends [1.1 The CIA triad and other key concepts.md](../../1.1%20The%20CIA%20triad%20and%20other%20key%20concepts.md) with deterministic, fixture-based scenarios that classify security events into Confidentiality, Integrity, and Availability impacts.

> **Simulation Notice:** `example.py` is a deterministic local simulation over structured JSON boolean flags (`fixtures.json`). It uses only the Python 3 standard library and makes no claim about real hardware, cloud services, live SIEM telemetry, or trained AI models.

## Mapping Contract

- `unauthorized_reading: true` → `"confidentiality"`
- `altered_records: true` → `"integrity"`
- `unavailable_service: true` → `"availability"`
- Multi-impact scenarios retain all applicable labels in canonical order: `["confidentiality", "integrity", "availability"]`.
- Scenarios with all flags `false` produce `[]` (no CIA triad impact).

## Prerequisite Tools

- `python3` (Python 3.9+ standard library only; zero third-party packages)

## Exact Invocation

From the repository root:

```bash
python3 ./applied-labs/r34-t036/example.py
```

## Regression Test Invocation

```bash
python3 -m unittest discover -s ./applied-labs/r34-t036 -p "test_*.py"
```
