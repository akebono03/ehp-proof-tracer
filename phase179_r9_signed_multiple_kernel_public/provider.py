"""Discover screened premises for the unchanged Phase 179 R8 kernel rule."""
from expression import Multiple
from homotopy_groups import FiniteCyclicGroup
from phase163_r4_registry_bridge import RegistryBridgeResult
from phase165_r12_r2_quotient_rules import KernelMultipleStatement
from phase169_r10e4_ordered_db_prior.db_prior import group_coordinates
from phase174_r3_r7_r32_lower_delta_kernel_audit.kernel_contract import valid_ehp_lower_delta
from phase176_r3r48_cited_finite_delta_kernel.rule import linked_cited_steps
from phase177_r15_finite_cyclic_delta_injective_public.provider import presentation_candidates
from phase179_r8_signed_multiple_kernel_isolated.rule import expand_signed_multiple_kernel
from toda_rules import TodaDeltaImageUpToSignStatement


def expand_public_signed_multiple_kernel(goal, *, proof_target, bridge):
    """Bind open obligations from fixed sources and verified ordered DB priors."""
    if (type(goal) is not KernelMultipleStatement
            or not valid_ehp_lower_delta(goal.map)
            or goal.domain != goal.map.source_group
            or not isinstance(bridge, RegistryBridgeResult)
            or group_coordinates(proof_target) is None):
        return ()
    delta = goal.map
    images = []
    for link in bridge.proof_links:
        step = link.step
        item = None if step is None else step.conclusion
        if (type(item) is TodaDeltaImageUpToSignStatement
                and item.map == delta and item.element == goal.source_generator
                and type(item.positive_value) is Multiple
                and item not in images and len(linked_cited_steps(bridge, item)) == 1):
            images.append(item)
    if not images:
        return ()
    domains = presentation_candidates(delta.source_group, bridge=bridge, proof_target=proof_target)
    codomains = presentation_candidates(delta.target_group, bridge=bridge, proof_target=proof_target)
    options = []
    for domain in domains:
        if type(domain.rhs) is not FiniteCyclicGroup:
            continue
        for codomain in codomains:
            if type(codomain.rhs) is not FiniteCyclicGroup:
                continue
            for image in images:
                for option in expand_signed_multiple_kernel(
                    goal, domain, codomain, image, proof_target=proof_target, bridge=bridge,
                ):
                    if not any(old.rule.name == option.rule.name and old.subgoals == option.subgoals
                               for old in options):
                        options.append(option)
    return tuple(options)
