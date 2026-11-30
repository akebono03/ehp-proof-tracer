"""Finite cyclic Delta kernel for an explicit signed nonzero multiple.

No source registration, new GIVEN, or shared provider connection.
"""
from math import gcd

from expression import Multiple
from homotopy_groups import FiniteCyclicGroup, TodaDeltaMap
from phase163_r4_registry_bridge import RegistryBridgeResult
from phase165_r12_r2_quotient_rules import KernelMultipleStatement
from phase165_r3_recursive_search import GoalExpansion
from phase169_r10e4_ordered_db_prior.db_prior import group_coordinates, verified_db_step
from phase174_r3_r7_r32_lower_delta_kernel_audit.kernel_contract import valid_ehp_lower_delta
from phase174_r3_r7_r35_isolated_cyclic_delta_kernel.rule import expression_coordinates
from phase176_r3r48_cited_finite_delta_kernel.rule import linked_cited_steps
from proof import (
    InferenceRule, PremisePattern, ProofRule, Relation, RelationType,
    apply_inference_match, find_inference_matches_for_rule,
)
from toda_rules import TodaDeltaImageUpToSignStatement

RULE_NAME = 'finite cyclic Delta kernel from a signed generator multiple'


def conditional_inputs(goal, domain, codomain, signed_image):
    """Check typed hypotheses; return three open obligations, never a proof."""
    if type(goal) is not KernelMultipleStatement:
        return None
    delta = goal.map
    if (type(delta) is not TodaDeltaMap or not valid_ehp_lower_delta(delta)
            or goal.domain != delta.source_group):
        return None
    for presentation, group in ((domain, delta.source_group), (codomain, delta.target_group)):
        if (type(presentation) is not Relation
                or presentation.relation_type is not RelationType.EQUALITY
                or presentation.lhs != group
                or type(presentation.rhs) is not FiniteCyclicGroup
                or type(presentation.rhs.order) is not int or presentation.rhs.order < 1
                or expression_coordinates(presentation.rhs.generator) != (
                    group.group_dimension, group.sphere_dimension)):
            return None
    if (goal.source_generator != domain.rhs.generator
            or type(signed_image) is not TodaDeltaImageUpToSignStatement
            or signed_image.map != delta or signed_image.element != domain.rhs.generator
            or type(signed_image.positive_value) is not Multiple
            or signed_image.positive_value.expression != codomain.rhs.generator):
        return None
    M, N = domain.rhs.order, codomain.rhs.order
    t = signed_image.positive_value.coefficient
    if type(t) is not int or t == 0 or (M * t) % N:
        return None
    d = N // gcd(N, t)
    if (type(goal.multiple) is not int or goal.multiple != d or M % d):
        return None
    return domain, codomain, signed_image


def _source_ready(required, *, bridge, proof_target):
    """Require a screened source and refuse the target as a group premise."""
    if required is None or not isinstance(bridge, RegistryBridgeResult):
        return False
    target = group_coordinates(proof_target)
    return (target is not None
            and all(group_coordinates(value) != target for value in required[:2])
            and len(linked_cited_steps(bridge, required[2])) == 1)


def signed_multiple_kernel_rule(goal, domain, codomain, signed_image, *, proof_target, bridge):
    """Require three independently proved premises in the active source context."""
    required = conditional_inputs(goal, domain, codomain, signed_image)
    if not _source_ready(required, bridge=bridge, proof_target=proof_target):
        raise ValueError('typed compatible premises and one screened signed image required')

    def group_verified(step):
        if step.rule is ProofRule.GIVEN:
            return (verified_db_step(step, proof_target=proof_target, bridge=bridge)
                    or (len(linked_cited_steps(bridge, step.conclusion)) == 1
                        and step in linked_cited_steps(bridge, step.conclusion)))
        if step.rule is not ProofRule.INFERENCE or not step.premises or step.inference_rule is None:
            return False
        # Check the existing immediate inference; recursive trust validation
        # remains the responsibility of the common proof-tree verifier.
        return any(replayed.conclusion == step.conclusion and replayed.premises == step.premises
                   for match in find_inference_matches_for_rule(step.inference_rule, step.premises)
                   for replayed in (apply_inference_match(match),))

    def guard(premises, bindings):
        return (len(premises) == 3
                and tuple(step.conclusion for step in premises) == required
                and conditional_inputs(goal, *(step.conclusion for step in premises)) == required
                and _source_ready(required, bridge=bridge, proof_target=proof_target)
                and all(group_verified(step) for step in premises[:2])
                and premises[2].rule is ProofRule.GIVEN
                and premises[2] in linked_cited_steps(bridge, signed_image))

    return InferenceRule(
        name=RULE_NAME,
        description=('For Z/M{a} to Z/N{b}, Delta(a)=+/-t*b and N divides M*t. '
                     'The kernel is generated by d*a, where d=N/gcd(N,t), '
                     'and its order is M/d. All three premises must be proved.'),
        premise_patterns=(
            PremisePattern(statement_type=Relation, statement_pattern=domain,
                           relation_type=RelationType.EQUALITY),
            PremisePattern(statement_type=Relation, statement_pattern=codomain,
                           relation_type=RelationType.EQUALITY),
            PremisePattern(statement_type=TodaDeltaImageUpToSignStatement,
                           statement_pattern=signed_image, proof_rule=ProofRule.GIVEN),
        ),
        conclusion_pattern=goal,
        match_guard=guard,
    )


def expand_signed_multiple_kernel(goal, domain, codomain, signed_image, *, proof_target, bridge):
    """Isolated candidate constructor; no discovery or public connection."""
    required = conditional_inputs(goal, domain, codomain, signed_image)
    if not _source_ready(required, bridge=bridge, proof_target=proof_target):
        return ()
    return (GoalExpansion(signed_multiple_kernel_rule(
        goal, *required, proof_target=proof_target, bridge=bridge), required),)
