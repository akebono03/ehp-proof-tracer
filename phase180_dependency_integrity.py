"""Target-relative structural dependency guard for active source screens.

This checks recorded dependency IDs, not the mathematical truth of a source.
The existing registry-wide audit remains separate.
"""
from phase163_r4_registry_bridge import RegistryBridgeResult
from unified_statement_registry import AssertionEntry


def dependency_integrity_allows(
    bridge: RegistryBridgeResult,
    assertion: AssertionEntry,
    *,
    goal: object,
    citing_assertion_id: str | None = None,
) -> bool:
    """Reject missing dependencies, cycles and recorded paths to the target.

    Target identity uses the citing ID (when known) or exact typed content.
    No mathematical equivalence or new dependency is inferred.
    """
    registry = bridge.registry
    active: set[str] = set()
    completed: set[str] = set()
    stack = [(assertion.assertion_id, False)]
    while stack:
        identifier, leaving = stack.pop()
        if leaving:
            active.remove(identifier)
            completed.add(identifier)
            continue
        if identifier in active or identifier == citing_assertion_id:
            return False
        if identifier in completed:
            continue
        try:
            entry = registry.assertion(identifier)
        except KeyError:
            return False
        if type(entry.content) is type(goal) and entry.content == goal:
            return False
        active.add(identifier)
        stack.append((identifier, True))
        stack.extend((dependency, False) for dependency in reversed(entry.dependencies))
    return True
