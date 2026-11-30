"""Isolated source-bound adapters for the existing Phase 171 nonzero theorems."""
from dataclasses import replace

from expression import MapApplication, Multiple, Suspension
from homotopy_groups import FiniteCyclicGroup, TodaPrimaryGroup, TodaSuspensionMap, TodaHopfInvariantMap
from map_facts import EHP_E_MAP
from phase163_r4_registry_bridge import RegistryBridgeResult
from phase165_r14_r6_generic_iso import MapInjective
from phase165_r3_recursive_search import GoalExpansion
from phase169_r10e4_ordered_db_prior.db_prior import group_coordinates, verified_db_step
from phase171_r2j_r4_r5_short_exact_sequence.source import EHPShortExactSequence, expand_ehp_short_exact
from phase171_r2j_r4_r7_nonzero_nu_order.source import (
    NonZeroGroupElement, injected_generator_nonzero_rule,
    nonzero_cyclic_generator_image, nonzero_double_from_equality,
)
from phase176_r3r48_cited_finite_delta_kernel.rule import linked_cited_steps
from phase177_r15_finite_cyclic_delta_injective_public.provider import presentation_candidates
from proof import InferenceRule, PremisePattern, ProofRule, ProofStep, Relation, RelationType

INJECTION_RULE = 'verified cited short exact sequence implies suspension injectivity'
IMAGE_RULE = 'verified finite cyclic generator has nonzero image under cited short exact injection'
DOUBLE_RULE = 'verified cited suspension equality transfers nonzeroness to double'
RULE_NAMES = (INJECTION_RULE, IMAGE_RULE, DOUBLE_RULE)


def unique_cited(bridge, claim):
    """Use only exact, unique, positioned linked leaves from the screened context."""
    if not isinstance(bridge, RegistryBridgeResult):
        return None
    try:
        steps = linked_cited_steps(bridge, claim)
    except (KeyError, ValueError):
        return None
    return steps[0] if len(steps) == 1 else None


def injection_from_sequence(sequence):
    """Extract the first monomorphism, with the existing EHP geometry check."""
    if type(sequence) is not EHPShortExactSequence:
        return None
    for group in (sequence.source_group, sequence.middle_group, sequence.target_group):
        if (type(group) is not TodaPrimaryGroup or type(group.group_dimension) is not int
                or type(group.sphere_dimension) is not int
                or group.group_dimension < group.sphere_dimension or group.sphere_dimension < 2):
            return None
    if (type(sequence.injection) is not TodaSuspensionMap
            or type(sequence.projection) is not TodaHopfInvariantMap
            or len(expand_ehp_short_exact(sequence)) != 1):
        return None
    return MapInjective(sequence.injection)


def cited_injection_rule(goal, sequence, *, bridge):
    if type(goal) is not MapInjective or injection_from_sequence(sequence) != goal:
        raise ValueError('invalid cited short exact injection')

    def guard(premises, bindings):
        cited = unique_cited(bridge, sequence)
        return (len(premises) == 1 and cited is not None and premises[0] == cited
                and injection_from_sequence(premises[0].conclusion) == goal)

    return InferenceRule(
        name=INJECTION_RULE,
        description='The first map of a verified short exact sequence is injective.',
        premise_patterns=(PremisePattern(statement_type=EHPShortExactSequence,
                                         statement_pattern=sequence, proof_rule=ProofRule.GIVEN),),
        conclusion_pattern=goal, match_guard=guard,
    )


def verified_injection(step, *, bridge):
    """Check the actual cited ancestor, not merely an INFERENCE label."""
    if (not isinstance(step, ProofStep) or step.rule is not ProofRule.INFERENCE
            or step.inference_rule is None or step.inference_rule.name != INJECTION_RULE
            or len(step.premises) != 1 or type(step.conclusion) is not MapInjective):
        return False
    leaf = step.premises[0]
    if not isinstance(leaf, ProofStep):
        return False
    cited = unique_cited(bridge, leaf.conclusion)
    return (cited is not None and cited == leaf
            and injection_from_sequence(leaf.conclusion) == step.conclusion)


def verified_presentation(step, *, bridge, proof_target):
    """Admit only earlier DB leaves or exact screened source leaves in this route."""
    if (not isinstance(step, ProofStep) or group_coordinates(proof_target) is None
            or group_coordinates(step.conclusion) is None
            or group_coordinates(step.conclusion) == group_coordinates(proof_target)):
        return False
    cited = unique_cited(bridge, step.conclusion)
    return (verified_db_step(step, proof_target=proof_target, bridge=bridge)
            or (cited is not None and step == cited))


def valid_image(goal, source, injection):
    """Reuse the old mathematical constructor, requiring exact typed generator identity."""
    if (type(goal) is not NonZeroGroupElement or type(source) is not Relation
            or type(source.rhs) is not FiniteCyclicGroup or type(goal.element) is not MapApplication
            or source.rhs.generator != goal.element.expression or type(injection) is not MapInjective):
        return False
    return nonzero_cyclic_generator_image(source, injection, goal.element) == goal


def cited_image_rule(goal, source, injection, *, bridge, proof_target):
    if not valid_image(goal, source, injection):
        raise ValueError('invalid injected generator')
    base = injected_generator_nonzero_rule(goal, source, injection)

    def guard(premises, bindings):
        return (len(premises) == 2 and base.match_guard(premises, bindings)
                and verified_presentation(premises[0], bridge=bridge, proof_target=proof_target)
                and verified_injection(premises[1], bridge=bridge))

    return replace(base, name=IMAGE_RULE, match_guard=guard)


def image_from_equality(goal, equality):
    """Read literal E(y) as MapApplication(E,y) for the existing constructor.

    The original Suspension equality remains the actual cited proof premise.
    No synthetic GIVEN or unproved normalization premise is introduced.
    """
    if (type(goal) is not NonZeroGroupElement or type(goal.group) is not TodaPrimaryGroup
            or type(equality) is not Relation or equality.relation_type is not RelationType.EQUALITY
            or type(equality.lhs) is not Multiple or equality.lhs != goal.element
            or type(equality.rhs) is not Suspension):
        return None
    from phase169_r10e5_composite_generator_image.rule import _endpoints
    source = _endpoints(equality.rhs.expression)
    if source is None or (source[0]+1, source[1]+1) != (
            goal.group.group_dimension, goal.group.sphere_dimension):
        return None
    normalized = replace(equality, rhs=MapApplication(EHP_E_MAP, equality.rhs.expression))
    image = NonZeroGroupElement(goal.group, normalized.rhs)
    return image if nonzero_double_from_equality(normalized, image) == goal else None


def verified_image(step, *, bridge, proof_target):
    if (not isinstance(step, ProofStep) or step.rule is not ProofRule.INFERENCE
            or step.inference_rule is None or step.inference_rule.name != IMAGE_RULE
            or len(step.premises) != 2):
        return False
    source, injection = step.premises
    return (verified_presentation(source, bridge=bridge, proof_target=proof_target)
            and verified_injection(injection, bridge=bridge)
            and valid_image(step.conclusion, source.conclusion, injection.conclusion))


def cited_double_rule(goal, equality, image, *, bridge, proof_target):
    if image_from_equality(goal, equality) != image or image is None:
        raise ValueError('invalid cited double equality')

    def guard(premises, bindings):
        cited = unique_cited(bridge, equality)
        return (len(premises) == 2 and cited is not None and premises[0] == cited
                and premises[1].conclusion == image
                and image_from_equality(goal, premises[0].conclusion) == image
                and verified_image(premises[1], bridge=bridge, proof_target=proof_target))

    return InferenceRule(
        name=DOUBLE_RULE,
        description='The literal cited suspension equality transfers a proved nonzero image to its double.',
        premise_patterns=(PremisePattern(statement_type=Relation, statement_pattern=equality,
                                         proof_rule=ProofRule.GIVEN),
                          PremisePattern(statement_type=NonZeroGroupElement, statement_pattern=image,
                                         proof_rule=ProofRule.INFERENCE)),
        conclusion_pattern=goal, match_guard=guard,
    )


def expand_cited_short_exact_nonzero(goal, *, bridge, proof_target):
    """Only backward obligations; no registry changes and no accepted proof steps."""
    if not isinstance(bridge, RegistryBridgeResult) or group_coordinates(proof_target) is None:
        return ()
    if type(goal) not in (MapInjective, NonZeroGroupElement):
        return ()
    options = []
    for link in bridge.proof_links:
        step = link.step
        if not isinstance(step, ProofStep):
            continue
        claim = step.conclusion
        if type(goal) is MapInjective or type(goal.element) is MapApplication:
            injection = injection_from_sequence(claim)
            if injection is None or unique_cited(bridge, claim) != step:
                continue
            if type(goal) is MapInjective:
                if injection == goal:
                    options.append(GoalExpansion(cited_injection_rule(goal, claim, bridge=bridge), (claim,)))
                continue
            if injection.map.target_group != goal.group:
                continue
            for source in presentation_candidates(injection.map.source_group, bridge=bridge, proof_target=proof_target):
                if (group_coordinates(source) == group_coordinates(proof_target)
                        or not valid_image(goal, source, injection)):
                    continue
                options.append(GoalExpansion(cited_image_rule(goal, source, injection,
                    bridge=bridge, proof_target=proof_target), (source, injection)))
        else:
            image = image_from_equality(goal, claim)
            if image is None or unique_cited(bridge, claim) != step:
                continue
            options.append(GoalExpansion(cited_double_rule(goal, claim, image,
                bridge=bridge, proof_target=proof_target), (claim, image)))
    distinct = []
    for option in options:
        if not any(old.rule.name == option.rule.name and old.subgoals == option.subgoals for old in distinct):
            distinct.append(option)
    return tuple(distinct)
