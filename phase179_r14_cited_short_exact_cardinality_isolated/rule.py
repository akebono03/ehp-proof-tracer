"""Reuse the existing cardinality theorem with a strictly authenticated cited sequence.

This isolated admission route does not replace the historical INFERENCE-only rule.
No new mathematical theorem, target group GIVEN, or public wiring is introduced.
"""
from homotopy_groups import FiniteCyclicGroup, TodaPrimaryGroup
from phase163_r4_registry_bridge import RegistryBridgeResult
from phase165_r3_recursive_search import GoalExpansion
from phase169_r10e4_ordered_db_prior.db_prior import group_coordinates, verified_db_step
from phase171_r2j_r4_r5_short_exact_sequence.source import EHPShortExactSequence, expand_ehp_short_exact
from phase171_r2j_r4_r6_middle_cardinality.source import (
    FiniteGroupCardinality, cardinality_from_short_exact,
)
from phase174_r3_r7_r35_isolated_cyclic_delta_kernel.rule import expression_coordinates
from phase176_r3r48_cited_finite_delta_kernel.rule import linked_cited_steps
from phase177_r15_finite_cyclic_delta_injective_public.provider import presentation_candidates
from proof import InferenceRule, PremisePattern, ProofRule, ProofStep, Relation, RelationType

RULE_NAME = 'finite middle-group cardinality from verified cited short exact sequence'


def conditional_inputs(goal, left, sequence, right):
    """Use the existing product theorem after checking typed EHP geometry."""
    if (type(goal) is not FiniteGroupCardinality or type(goal.group) is not TodaPrimaryGroup
            or type(goal.order) is not int or goal.order < 1
            or type(sequence) is not EHPShortExactSequence):
        return None
    for group in (sequence.source_group, sequence.middle_group, sequence.target_group):
        if (type(group) is not TodaPrimaryGroup or type(group.group_dimension) is not int
                or type(group.sphere_dimension) is not int
                or group.group_dimension < group.sphere_dimension or group.sphere_dimension < 2):
            return None
    if len(expand_ehp_short_exact(sequence)) != 1:
        return None
    for relation, group in ((left, sequence.source_group), (right, sequence.target_group)):
        if (type(relation) is not Relation or relation.relation_type is not RelationType.EQUALITY
                or relation.lhs != group or type(relation.rhs) is not FiniteCyclicGroup
                or type(relation.rhs.order) is not int or relation.rhs.order < 1
                or expression_coordinates(relation.rhs.generator) !=
                (group.group_dimension, group.sphere_dimension)):
            return None
    if cardinality_from_short_exact(left, sequence, right) != goal:
        return None
    return left, sequence, right


def cited_short_exact_cardinality_rule(goal, left, sequence, right, *, bridge, proof_target):
    """Require an exact linked source and independently supported end groups."""
    required = conditional_inputs(goal, left, sequence, right)
    if (required is None or not isinstance(bridge, RegistryBridgeResult)
            or group_coordinates(proof_target) is None):
        raise ValueError('invalid cited short-exact cardinality context')

    def group_verified(step):
        if group_coordinates(step.conclusion) == group_coordinates(proof_target):
            return False
        if step.rule is ProofRule.INFERENCE:
            return bool(step.premises) and step.inference_rule is not None
        if verified_db_step(step, proof_target=proof_target, bridge=bridge):
            return True
        linked = linked_cited_steps(bridge, step.conclusion)
        return len(linked) == 1 and step == linked[0]

    def guard(premises, bindings):
        if (len(premises) != 3 or tuple(p.conclusion for p in premises) != required
                or conditional_inputs(goal, *(p.conclusion for p in premises)) != required):
            return False
        cited = linked_cited_steps(bridge, sequence)
        return (len(cited) == 1 and premises[1] == cited[0]
                and group_verified(premises[0]) and group_verified(premises[2]))

    return InferenceRule(
        name=RULE_NAME,
        description='Apply the existing finite middle-group cardinality theorem to an authenticated cited short exact sequence and independently verified finite cyclic end groups.',
        premise_patterns=(
            PremisePattern(statement_type=Relation, statement_pattern=left),
            PremisePattern(statement_type=EHPShortExactSequence, statement_pattern=sequence,
                           proof_rule=ProofRule.GIVEN),
            PremisePattern(statement_type=Relation, statement_pattern=right),
        ),
        conclusion_pattern=goal, match_guard=guard,
    )


def expand_cited_short_exact_cardinality(goal, *, bridge, proof_target):
    """Propose typed subgoals only; prefer existing screened sources over ordered DB candidates."""
    if (type(goal) is not FiniteGroupCardinality or not isinstance(bridge, RegistryBridgeResult)
            or group_coordinates(proof_target) is None):
        return ()
    options = []
    for link in bridge.proof_links:
        step = link.step
        seq = step.conclusion if isinstance(step, ProofStep) else None
        if type(seq) is not EHPShortExactSequence or seq.middle_group != goal.group:
            continue
        cited = linked_cited_steps(bridge, seq)
        if len(cited) != 1 or step != cited[0]:
            continue
        for left in presentation_candidates(seq.source_group, bridge=bridge, proof_target=proof_target):
            for right in presentation_candidates(seq.target_group, bridge=bridge, proof_target=proof_target):
                required = conditional_inputs(goal, left, seq, right)
                if (required is None or group_coordinates(left) == group_coordinates(proof_target)
                        or group_coordinates(right) == group_coordinates(proof_target)):
                    continue
                if any(old.subgoals == required for old in options):
                    continue
                rule = cited_short_exact_cardinality_rule(goal, left, seq, right,
                                                           bridge=bridge, proof_target=proof_target)
                options.append(GoalExpansion(rule, required))
    return tuple(options)
