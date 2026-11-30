"""Isolated exact order of an element from the order of its double."""
from dataclasses import replace

from expression import Multiple
from phase163_r4_registry_bridge import RegistryBridgeResult
from phase165_r3_recursive_search import GoalExpansion
from phase169_r10e4_ordered_db_prior.db_prior import admitted_prior_group_step, group_coordinates
from phase169_r10e5_composite_generator_image.rule import _endpoints
from phase171_r2j_r4_r6_middle_cardinality.source import FiniteGroupCardinality
from phase171_r2j_r4_r7_nonzero_nu_order.source import FiniteElementOrder
from phase179_r14_cited_short_exact_cardinality_isolated.rule import (
    RULE_NAME as CARD_RULE, cited_short_exact_cardinality_rule, conditional_inputs,
    expand_cited_short_exact_cardinality,
)
from phase179_r16_cited_short_exact_nonzero_isolated.rule import unique_cited, verified_presentation
from phase179_r20_finite_cyclic_image_order_isolated.rule import concrete_group
from phase179_r21_element_order_transfer_isolated.rule import (
    expand_cited_element_order_transfer, verified_element_order_transfer,
)
from proof import InferenceRule, PremisePattern, ProofRule, ProofStep

RULE_NAME = 'verified finite cardinality and exact even double order imply full element order'


def full_order_from_double(cardinality, double_order):
    """Conditional theorem: ord(2x)=m even forces ord(x)=2m; require |G|=2m."""
    if (type(cardinality) is not FiniteGroupCardinality
            or type(double_order) is not FiniteElementOrder
            or not concrete_group(cardinality.group) or not concrete_group(double_order.group)
            or cardinality.group != double_order.group
            or type(cardinality.order) is not int or type(double_order.order) is not int
            or double_order.order < 2 or double_order.order % 2 != 0
            or cardinality.order != 2 * double_order.order
            or type(double_order.element) is not Multiple
            or type(double_order.element.coefficient) is not int
            or double_order.element.coefficient != 2):
        return None
    group = cardinality.group
    element = double_order.element.expression
    if _endpoints(element) != (group.group_dimension, group.sphere_dimension):
        return None
    return FiniteElementOrder(group, element, cardinality.order)


def full_order_obligations(goal):
    """Backward typed obligations, not evidence."""
    if (type(goal) is not FiniteElementOrder or not concrete_group(goal.group)
            or type(goal.order) is not int or goal.order < 4 or goal.order % 4 != 0):
        return None
    card = FiniteGroupCardinality(goal.group, goal.order)
    double = FiniteElementOrder(goal.group, Multiple(2, goal.element), goal.order // 2)
    return (card, double) if full_order_from_double(card, double) == goal else None


def verified_cardinality(step, *, bridge, proof_target):
    """Recheck the R14/R15 theorem, its literal sequence and both end-group leaves."""
    if (not isinstance(bridge, RegistryBridgeResult) or group_coordinates(proof_target) is None
            or not isinstance(step, ProofStep) or step.rule is not ProofRule.INFERENCE
            or step.inference_rule is None or step.inference_rule.name != CARD_RULE
            or step.note is not None or step.foundational_reference is not None
            or type(step.conclusion) is not FiniteGroupCardinality or len(step.premises) != 3
            or not all(isinstance(p, ProofStep) for p in step.premises)):
        return False
    left, sequence, right = step.premises
    claims = tuple(p.conclusion for p in step.premises)
    if (conditional_inputs(step.conclusion, *claims) is None
            or unique_cited(bridge, sequence.conclusion) != sequence
            or not all(verified_presentation(p, bridge=bridge, proof_target=proof_target)
                       for p in (left, right))):
        return False
    canonical = cited_short_exact_cardinality_rule(step.conclusion, *claims,
                                                    bridge=bridge, proof_target=proof_target)
    return (replace(step.inference_rule, match_guard=None) == replace(canonical, match_guard=None)
            and canonical.match_guard(step.premises, ()))


def cited_double_element_order_rule(goal, cardinality, double_order, *, bridge, proof_target):
    if (not isinstance(bridge, RegistryBridgeResult) or group_coordinates(proof_target) is None
            or full_order_obligations(goal) != (cardinality, double_order)
            or full_order_from_double(cardinality, double_order) != goal):
        raise ValueError('invalid double element order context')

    def guard(premises, bindings):
        return (len(premises) == 2 and all(isinstance(p, ProofStep) for p in premises)
                and tuple(p.conclusion for p in premises) == (cardinality, double_order)
                and verified_cardinality(premises[0], bridge=bridge, proof_target=proof_target)
                and verified_element_order_transfer(premises[1], bridge=bridge, proof_target=proof_target)
                and full_order_from_double(premises[0].conclusion, premises[1].conclusion) == goal)

    return InferenceRule(
        name=RULE_NAME,
        description='In a finite group of order 2m, an element whose double has exact even order m has order 2m.',
        premise_patterns=(PremisePattern(statement_type=FiniteGroupCardinality,
                                         statement_pattern=cardinality, proof_rule=ProofRule.INFERENCE),
                          PremisePattern(statement_type=FiniteElementOrder,
                                         statement_pattern=double_order, proof_rule=ProofRule.INFERENCE)),
        conclusion_pattern=goal, match_guard=guard,
    )


def verified_double_element_order(step, *, bridge, proof_target):
    """Verify actual premises independently of any caller-supplied match guard."""
    if (not isinstance(bridge, RegistryBridgeResult) or group_coordinates(proof_target) is None
            or not isinstance(step, ProofStep) or step.rule is not ProofRule.INFERENCE
            or step.inference_rule is None or step.inference_rule.name != RULE_NAME
            or step.note is not None or step.foundational_reference is not None
            or len(step.premises) != 2 or not all(isinstance(p, ProofStep) for p in step.premises)):
        return False
    card, double = (p.conclusion for p in step.premises)
    if (full_order_obligations(step.conclusion) != (card, double)
            or full_order_from_double(card, double) != step.conclusion):
        return False
    canonical = cited_double_element_order_rule(step.conclusion, card, double,
                                                bridge=bridge, proof_target=proof_target)
    return (replace(step.inference_rule, match_guard=None) == replace(canonical, match_guard=None)
            and canonical.match_guard(step.premises, ()))


def _eligible_cardinality_option(option, *, bridge, proof_target):
    """An isolated route requires actual admissible endpoint leaves, not labels."""
    left, sequence, right = option.subgoals
    if unique_cited(bridge, sequence) is None:
        return False
    for claim, group in ((left, sequence.source_group), (right, sequence.target_group)):
        cited = unique_cited(bridge, claim)
        prior = admitted_prior_group_step(group, bridge=bridge, proof_target=proof_target)
        if not any(p is not None and p.conclusion == claim
                   and verified_presentation(p, bridge=bridge, proof_target=proof_target)
                   for p in (cited, prior)):
            return False
    return True


def expand_cited_double_element_order(goal, *, bridge, proof_target):
    """Propose only source-grounded isolated obligations. No public wiring."""
    required = full_order_obligations(goal)
    if (required is None or not isinstance(bridge, RegistryBridgeResult)
            or group_coordinates(proof_target) is None):
        return ()
    card, double = required
    if not any(_eligible_cardinality_option(o, bridge=bridge, proof_target=proof_target)
               for o in expand_cited_short_exact_cardinality(card, bridge=bridge, proof_target=proof_target)):
        return ()
    if not expand_cited_element_order_transfer(double, bridge=bridge, proof_target=proof_target):
        return ()
    return (GoalExpansion(cited_double_element_order_rule(goal, card, double,
                           bridge=bridge, proof_target=proof_target), required),)
