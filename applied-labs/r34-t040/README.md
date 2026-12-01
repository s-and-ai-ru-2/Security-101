# Applied Lab R34-T040: Minimal Responsible AI Pre-Execution Gate

This minimal local lab extends [8.3 Responsible AI.md](../../8.3%20Responsible%20AI.md) by connecting an explicit allowed-tool set, per-tool argument schema validation, and refusal tracing directly to Responsible AI principles (**Accountability**, **Transparency & Contestability**, **Robustness & Human Oversight**, and **Privacy & Data Protection**).

> **Simulation Notice:** This is a **deterministic local simulation** backed by `fixtures.json` and an in-memory `StubExecutor`. It performs no real file reads, downloads no models, calls no paid providers, and makes no claims about real hardware, cloud services, or trained-model accuracy.

## Prerequisite Tools

- `python3` (Python 3.9+ standard library only; zero external dependencies)

## Exact Invocation

From the repository root:

```bash
python3 ./applied-labs/r34-t040/example.py
```

## Regression Test Invocation

```bash
python3 -m unittest discover -s ./applied-labs/r34-t040 -p "test_*.py"
```
