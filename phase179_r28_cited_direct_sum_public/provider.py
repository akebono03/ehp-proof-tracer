"""Connect the reviewed R27 rule without new mathematical premises."""
from phase165_r57_r11_proof_order_gate import retain_ordered_root_expansions
from phase179_r27_cited_direct_sum_isolated.rule import expand_cited_direct_sum


def public_direct_sum_options(goal, *, bridge, proof_target):
    options = expand_cited_direct_sum(goal, bridge=bridge, proof_target=proof_target)
    return retain_ordered_root_expansions(proof_target, goal, options)


def build_public_direct_sum_provider(original, *, bridge, proof_target):
    """Append new obligations without replacing or reordering old candidates."""
    def expand(goal):
        previous = original(goal)
        for candidate in public_direct_sum_options(goal, bridge=bridge, proof_target=proof_target):
            if not any(old.rule.name == candidate.rule.name and old.subgoals == candidate.subgoals
                       for old in previous):
                previous += (candidate,)
        return previous
    return expand
