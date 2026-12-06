"""Target-relative structural dependency guard for active source screens.

This checks recorded dependency IDs, not the mathematical truth of a source.
The existing registry-wide audit remains separate.
"""
from typing import Callable

from phase163_r4_registry_bridge import RegistryBridgeResult
from unified_statement_registry import AssertionEntry


def dependency_closure_allows(
    bridge: RegistryBridgeResult,
    assertion_id: str,
    *,
    forbidden_goals: tuple[object, ...],
    citing_assertion_id: str | None = None,
    entry_allowed: Callable[[AssertionEntry], bool] | None = None,
) -> bool:
    """Check the reachable dependency graph under a caller's evidence policy.

    Reject missing IDs, cycles, the citing assertion and exact typed goals.
    An optional policy must accept every reachable entry, not just the root.
    Keep the visited sets local: no result is cached across proofs or policies.
    """
    registry = bridge.registry
    active: set[str] = set()
    completed: set[str] = set()
    stack = [(assertion_id, False)]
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
        if any(type(entry.content) is type(goal) and entry.content == goal
               for goal in forbidden_goals):
            return False
        if entry_allowed is not None and not entry_allowed(entry):
            return False
        active.add(identifier)
        stack.append((identifier, True))
        stack.extend((dependency, False) for dependency in reversed(entry.dependencies))
    return True


def dependency_integrity_allows(
    bridge: RegistryBridgeResult,
    assertion: AssertionEntry,
    *,
    goal: object,
    citing_assertion_id: str | None = None,
) -> bool:
    """Reject missing dependencies, cycles and recorded paths to the target.

    Preserve the existing single-target source-screen API and its policy.
    No mathematical equivalence or new dependency is inferred.
    """
    return dependency_closure_allows(
        bridge, assertion.assertion_id, forbidden_goals=(goal,),
        citing_assertion_id=citing_assertion_id,
    )
