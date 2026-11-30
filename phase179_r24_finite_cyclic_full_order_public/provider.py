"""Connect R20–R23 without changing existing provider order or source admission."""
from phase165_r57_r11_proof_order_gate import retain_ordered_root_expansions


def public_full_order_options(goal, *, bridge, proof_target):
    """Only typed backward obligations; the ordinary resolver proves all parents."""
    from phase179_r20_finite_cyclic_image_order_isolated.rule import (
        expand_cited_generator_image_order,
    )
    from phase179_r21_element_order_transfer_isolated.rule import (
        expand_cited_element_order_transfer,
    )
    from phase179_r22_double_element_order_isolated.rule import (
        expand_cited_double_element_order,
    )
    from phase179_r23_finite_cyclic_full_order_expansion_isolated.rule import (
        expand_cited_cyclic_full_order,
    )
    options = ()
    for proposer in (expand_cited_generator_image_order,
                     expand_cited_element_order_transfer,
                     expand_cited_double_element_order,
                     expand_cited_cyclic_full_order):
        options += proposer(goal, bridge=bridge, proof_target=proof_target)
    return retain_ordered_root_expansions(proof_target, goal, options)


def build_public_full_order_provider(original, *, bridge, proof_target):
    """Preserve existing candidates and append only genuinely new obligations."""
    def expand(goal):
        previous = original(goal)
        added = public_full_order_options(goal, bridge=bridge, proof_target=proof_target)
        result = previous
        for candidate in added:
            if not any(old.rule.name == candidate.rule.name and old.subgoals == candidate.subgoals
                       for old in result):
                result += (candidate,)
        return result
    return expand
