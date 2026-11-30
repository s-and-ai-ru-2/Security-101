# R34-T046: Capability negotiation (teaching example)

Related lesson: [2.2 IAM zero trust architecture](../../2.2%20IAM%20zero%20trust%20architecture.md)

## What this shows
A client and a server each list the capabilities they support. Only the
capabilities **both** support (the intersection) are allowed. A request for
anything else is rejected **before** its handler runs. This matches the zero
trust idea of denying by default and allowing only what was explicitly agreed.

## Scenario
- Client supports: tools, resources
- Server supports: tools, prompts
- Negotiated: tools
- Calling resources is rejected before dispatch.

## Files
- example.py: baseline version (call_baseline) and refactored version
  (negotiate + call). The refactor extracts one responsibility, negotiation,
  into its own function with the same behaviour.
- test_example.py: normal, failure, boundary and equivalence tests.

## How to run
Only the Python 3 standard library is needed.

    python3 applied-labs/r34-t046/example.py
    python3 -m unittest discover -s ./applied-labs/r34-t046 -p "test_*.py"

## Expected output of example.py
    Negotiated: ['tools']
    tools -> tools handler ran
    resources -> rejected: 'resources' was not negotiated

## Limitations (this is a SIMULATION)
- No real network, server, identity provider or hardware is used.
- Capabilities are plain strings; there is no authentication or encryption.
- It makes no claim about how any real cloud service or product behaves.
