"""Capability negotiation example (a simulation, no real server involved)."""


class CapabilityError(Exception):
    """Raised when someone asks for a capability that was not negotiated."""


# ---------- Version 1: baseline (everything in one function) ----------
def call_baseline(client_caps, server_caps, requested, handlers):
    common = set(client_caps) & set(server_caps)
    if requested not in common:
        raise CapabilityError(f"'{requested}' was not negotiated")
    return handlers[requested]()


# ---------- Version 2: refactored (negotiation pulled into its own function) ----------
def negotiate(client_caps, server_caps):
    """Return only the capabilities that BOTH sides support."""
    return frozenset(client_caps) & frozenset(server_caps)


def call(negotiated, requested, handlers):
    """Run a capability only if it was negotiated. Otherwise refuse."""
    if requested not in negotiated:
        raise CapabilityError(f"'{requested}' was not negotiated")
    return handlers[requested]()


if __name__ == "__main__":
    client = {"tools", "resources"}
    server = {"tools", "prompts"}
    handlers = {
        "tools": lambda: "tools handler ran",
        "resources": lambda: "resources handler ran",
        "prompts": lambda: "prompts handler ran",
    }

    negotiated = negotiate(client, server)
    print("Negotiated:", sorted(negotiated))

    for name in ["tools", "resources"]:
        try:
            print(name, "->", call(negotiated, name, handlers))
        except CapabilityError as error:
            print(name, "-> rejected:", error)
