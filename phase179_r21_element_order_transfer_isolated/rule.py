"""Isolated exact order transport across a cited typed suspension equality."""
from dataclasses import replace

from phase163_r4_registry_bridge import RegistryBridgeResult
from phase165_r3_recursive_search import GoalExpansion
from phase169_r10e4_ordered_db_prior.db_prior import group_coordinates
from phase171_r2j_r4_r7_nonzero_nu_order.source import FiniteElementOrder, NonZeroGroupElement
from phase179_r16_cited_short_exact_nonzero_isolated.rule import image_from_equality, unique_cited
from phase179_r20_finite_cyclic_image_order_isolated.rule import (
    cited_generator_image_order_rule, concrete_group, expand_cited_generator_image_order,
    verified_generator_image_order,
)
from proof import InferenceRule, PremisePattern, ProofRule, ProofStep, Relation

RULE_NAME = 'verified cited suspension equality transfers exact element order to double'


def image_order_from_equality(goal, equality):
    """Read the original typed 2*x=E(y) as an image-order obligation only."""
    if (type(goal) is not FiniteElementOrder or not concrete_group(goal.group)
            or type(goal.order) is not int or goal.order < 2):
        return None
    image = image_from_equality(NonZeroGroupElement(goal.group, goal.element), equality)
    if image is None:
        return None
    return FiniteElementOrder(image.group, image.element, goal.order)


def element_order_transfer(equality, image_order):
    """Conditional constructor; neither premise is established by this function."""
    if (type(equality) is not Relation or type(image_order) is not FiniteElementOrder
            or type(image_order.order) is not int or image_order.order < 2):
        return None
    goal = FiniteElementOrder(image_order.group, equality.lhs, image_order.order)
    return goal if image_order_from_equality(goal, equality) == image_order else None


def verified_r20_image_order(step, *, bridge, proof_target):
    """Recheck R20 ancestry and canonical rule metadata, not a supplied guard."""
    if (not isinstance(step, ProofStep) or step.note is not None
            or step.foundational_reference is not None
            or len(step.premises) != 2 or not all(isinstance(p, ProofStep) for p in step.premises)
            or not verified_generator_image_order(step, bridge=bridge, proof_target=proof_target)):
        return False
    source, injection = step.premises
    canonical = cited_generator_image_order_rule(
        step.conclusion, source.conclusion, injection.conclusion,
        bridge=bridge, proof_target=proof_target)
    return (replace(step.inference_rule, match_guard=None) == replace(canonical, match_guard=None)
            and canonical.match_guard(step.premises, ()))


def cited_element_order_transfer_rule(goal, equality, image_order, *, bridge, proof_target):
    if (not isinstance(bridge, RegistryBridgeResult) or group_coordinates(proof_target) is None
            or element_order_transfer(equality, image_order) != goal
            or type(goal) is not FiniteElementOrder or type(goal.order) is not int):
        raise ValueError('invalid cited element order transfer context')

    def guard(premises, bindings):
        cited = unique_cited(bridge, equality)
        return (len(premises) == 2 and cited is not None and premises[0] == cited
                and premises[1].conclusion == image_order
                and verified_r20_image_order(premises[1], bridge=bridge, proof_target=proof_target)
                and element_order_transfer(premises[0].conclusion, premises[1].conclusion) == goal)

    return InferenceRule(
        name=RULE_NAME,
        description='A verified literal suspension equality transfers the exact order of its proved image.',
        premise_patterns=(PremisePattern(statement_type=Relation, statement_pattern=equality,
                                         proof_rule=ProofRule.GIVEN),
                          PremisePattern(statement_type=FiniteElementOrder, statement_pattern=image_order,
                                         proof_rule=ProofRule.INFERENCE)),
        conclusion_pattern=goal, match_guard=guard,
    )


def verified_element_order_transfer(step, *, bridge, proof_target):
    """Independently verify a result against the literal source and R20 ancestry."""
    if (not isinstance(step, ProofStep) or step.rule is not ProofRule.INFERENCE
            or step.inference_rule is None or step.inference_rule.name != RULE_NAME
            or step.note is not None or step.foundational_reference is not None
            or len(step.premises) != 2 or type(step.conclusion) is not FiniteElementOrder
            or not all(isinstance(p, ProofStep) for p in step.premises)
            or not isinstance(bridge, RegistryBridgeResult) or group_coordinates(proof_target) is None):
        return False
    equality, image_order = step.premises
    if element_order_transfer(equality.conclusion, image_order.conclusion) != step.conclusion:
        return False
    if type(step.conclusion.order) is not int:
        return False
    canonical = cited_element_order_transfer_rule(
        step.conclusion, equality.conclusion, image_order.conclusion,
        bridge=bridge, proof_target=proof_target)
    return (replace(step.inference_rule, match_guard=None) == replace(canonical, match_guard=None)
            and canonical.match_guard(step.premises, ()))


def expand_cited_element_order_transfer(goal, *, bridge, proof_target):
    """Offer isolated backward obligations only; no shared provider registration."""
    if (type(goal) is not FiniteElementOrder or not concrete_group(goal.group)
            or type(goal.order) is not int or goal.order < 2
            or not isinstance(bridge, RegistryBridgeResult) or group_coordinates(proof_target) is None):
        return ()
    options = []
    for link in bridge.proof_links:
        step = link.step
        if not isinstance(step, ProofStep):
            continue
        equality = step.conclusion
        image_order = image_order_from_equality(goal, equality)
        if image_order is None or unique_cited(bridge, equality) != step:
            continue
        if not expand_cited_generator_image_order(image_order, bridge=bridge, proof_target=proof_target):
            continue
        subgoals = (equality, image_order)
        if any(o.subgoals == subgoals for o in options):
            continue
        options.append(GoalExpansion(cited_element_order_transfer_rule(
            goal, equality, image_order, bridge=bridge, proof_target=proof_target), subgoals))
    return tuple(options)
