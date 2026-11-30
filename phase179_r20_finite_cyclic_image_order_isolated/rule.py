"""Exact order of a finite cyclic generator under a verified cited suspension injection.

Only typed inference obligations are produced. No source, proof target,
public provider, or renderer is modified.
"""
from expression import MapApplication
from homotopy_groups import FiniteCyclicGroup, TodaPrimaryGroup, TodaSuspensionMap
from map_facts import EHP_E_MAP
from phase163_r4_registry_bridge import RegistryBridgeResult
from phase165_r14_r6_generic_iso import MapInjective
from phase165_r3_recursive_search import GoalExpansion
from phase169_r10e4_ordered_db_prior.db_prior import admitted_prior_group_step, group_coordinates
from phase169_r10e5_composite_generator_image.rule import _endpoints
from phase171_r2j_r4_r7_nonzero_nu_order.source import FiniteElementOrder, NonZeroGroupElement
from phase177_r15_finite_cyclic_delta_injective_public.provider import presentation_candidates
from phase179_r16_cited_short_exact_nonzero_isolated.rule import (
    injection_from_sequence, unique_cited, valid_image, verified_injection,
    verified_presentation,
)
from proof import InferenceRule, PremisePattern, ProofRule, ProofStep, Relation, RelationType

RULE_NAME = 'verified finite cyclic generator preserves exact order under cited short exact injection'


def concrete_group(group):
    """Restrict this adapter to concrete positive-stem Toda groups."""
    return (type(group) is TodaPrimaryGroup
            and type(group.group_dimension) is int and type(group.sphere_dimension) is int
            and group.group_dimension > group.sphere_dimension >= 2)


def finite_cyclic_image_order(source, injection, image):
    """Conditional mathematical constructor; not evidence or a ProofStep."""
    if (type(source) is not Relation or source.relation_type is not RelationType.EQUALITY
            or not concrete_group(source.lhs) or type(source.rhs) is not FiniteCyclicGroup
            or type(source.rhs.order) is not int or source.rhs.order < 2
            or type(injection) is not MapInjective or type(injection.map) is not TodaSuspensionMap
            or not concrete_group(injection.map.source_group)
            or not concrete_group(injection.map.target_group)
            or type(image) is not MapApplication or image.map != EHP_E_MAP
            or source.rhs.generator != image.expression):
        return None
    a, b = injection.map.source_group, injection.map.target_group
    if (source.lhs != a or _endpoints(image.expression) != (a.group_dimension, a.sphere_dimension)
            or b != TodaPrimaryGroup(a.group_dimension + 1, a.sphere_dimension + 1)):
        return None
    if not valid_image(NonZeroGroupElement(b, image), source, injection):
        return None
    return FiniteElementOrder(b, image, source.rhs.order)


def verified_generator_image_order(step, *, bridge, proof_target):
    """Check the specific R20 conclusion and its authenticated premise ancestry."""
    if (not isinstance(bridge, RegistryBridgeResult) or group_coordinates(proof_target) is None
            or not isinstance(step, ProofStep) or step.rule is not ProofRule.INFERENCE
            or step.inference_rule is None or step.inference_rule.name != RULE_NAME
            or len(step.premises) != 2 or type(step.conclusion) is not FiniteElementOrder
            or type(step.conclusion.order) is not int or step.conclusion.order < 2):
        return False
    source, injection = step.premises
    return (verified_presentation(source, bridge=bridge, proof_target=proof_target)
            and verified_injection(injection, bridge=bridge)
            and finite_cyclic_image_order(source.conclusion, injection.conclusion,
                                          step.conclusion.element) == step.conclusion)


def cited_generator_image_order_rule(goal, source, injection, *, bridge, proof_target):
    """Both premises must be independently verified, not merely typed claims."""
    if (type(goal) is not FiniteElementOrder or type(goal.order) is not int
            or goal.order < 2 or not isinstance(bridge, RegistryBridgeResult)
            or group_coordinates(proof_target) is None
            or finite_cyclic_image_order(source, injection, goal.element) != goal
            or group_coordinates(source) == group_coordinates(proof_target)):
        raise ValueError('invalid finite cyclic generator image order context')

    def guard(premises, bindings):
        return (len(premises) == 2
                and tuple(p.conclusion for p in premises) == (source, injection)
                and verified_presentation(premises[0], bridge=bridge, proof_target=proof_target)
                and verified_injection(premises[1], bridge=bridge)
                and finite_cyclic_image_order(premises[0].conclusion, premises[1].conclusion,
                                              goal.element) == goal)

    return InferenceRule(
        name=RULE_NAME,
        description='An injective suspension preserves the exact order of a verified finite cyclic generator.',
        premise_patterns=(PremisePattern(statement_type=Relation, statement_pattern=source,
                                         proof_rule=ProofRule.GIVEN),
                          PremisePattern(statement_type=MapInjective, statement_pattern=injection,
                                         proof_rule=ProofRule.INFERENCE)),
        conclusion_pattern=goal, match_guard=guard,
    )


def expand_cited_generator_image_order(goal, *, bridge, proof_target):
    """Source-first isolated expansion; do not connect this to the shared provider."""
    if (type(goal) is not FiniteElementOrder or type(goal.order) is not int or goal.order < 2
            or not concrete_group(goal.group) or type(goal.element) is not MapApplication
            or goal.element.map != EHP_E_MAP or not isinstance(bridge, RegistryBridgeResult)
            or group_coordinates(proof_target) is None):
        return ()
    options = []
    for link in bridge.proof_links:
        step = link.step
        if not isinstance(step, ProofStep):
            continue
        injection = injection_from_sequence(step.conclusion)
        if (injection is None or injection.map.target_group != goal.group
                or unique_cited(bridge, step.conclusion) != step):
            continue
        for source in presentation_candidates(injection.map.source_group, bridge=bridge,
                                               proof_target=proof_target):
            if (group_coordinates(source) == group_coordinates(proof_target)
                    or finite_cyclic_image_order(source, injection, goal.element) != goal):
                continue
            # Require an actually admissible earlier DB or uniquely linked cited presentation.
            cited = unique_cited(bridge, source)
            prior = admitted_prior_group_step(injection.map.source_group, proof_target=proof_target,
                                              bridge=bridge)
            if not any(p is not None and p.conclusion == source
                       and verified_presentation(p, bridge=bridge, proof_target=proof_target)
                       for p in (cited, prior)):
                continue
            subgoals = (source, injection)
            if any(o.subgoals == subgoals for o in options):
                continue
            options.append(GoalExpansion(cited_generator_image_order_rule(
                goal, source, injection, bridge=bridge, proof_target=proof_target), subgoals))
    return tuple(options)
