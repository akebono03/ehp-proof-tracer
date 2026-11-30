"""Prefer checked R16 obligations; retain every pre-existing candidate."""
from phase165_r57_r11_proof_order_gate import retain_ordered_root_expansions


def build_public_cited_nonzero_provider(original, *, bridge, proof_target):
    """No new theorem or leaf. Prefer the linked chain needed by R16 guards."""
    def expand(goal):
        from phase179_r16_cited_short_exact_nonzero_isolated.rule import (
            expand_cited_short_exact_nonzero,
        )
        preferred = retain_ordered_root_expansions(
            proof_target, goal,
            expand_cited_short_exact_nonzero(goal, bridge=bridge, proof_target=proof_target),
        )
        previous = original(goal)
        if not preferred:
            return previous
        return preferred + tuple(
            option for option in previous
            if not any(option.rule.name == new.rule.name and option.subgoals == new.subgoals
                       for new in preferred)
        )
    return expand
