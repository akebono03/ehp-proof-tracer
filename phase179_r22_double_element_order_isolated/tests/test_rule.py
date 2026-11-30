"""Real source-backed R15 and R21 ancestry, and negative admission checks."""
from dataclasses import replace

import pytest

from expression import Multiple
from phase165_r3_recursive_search import _typed_reference_steps
from phase165_r52_r9_shared_math import shared_expansion_provider
from phase169_r10e4_ordered_db_prior.db_prior import admitted_prior_group_step
from phase171_r2j_r4_r6_middle_cardinality.source import FiniteGroupCardinality
from phase171_r2j_r4_r7_nonzero_nu_order.source import FiniteElementOrder
from phase179_r14_cited_short_exact_cardinality_isolated.rule import RULE_NAME as CARD_RULE
from phase179_r16_cited_short_exact_nonzero_isolated.tests.test_rule import case, public
from phase179_r20_finite_cyclic_image_order_isolated.tests.test_rule import actual
from phase179_r21_element_order_transfer_isolated.tests.test_rule import transfer
from phase179_r22_double_element_order_isolated.rule import (
    RULE_NAME, cited_double_element_order_rule, expand_cited_double_element_order,
    full_order_from_double, full_order_obligations, verified_cardinality,
    verified_double_element_order,
)
from proof import ProofRule, ProofStep, apply_inference_match, find_inference_matches_for_rule


@pytest.fixture
def full(transfer):
    active, target, seq, eq, image, double, _, _, double_step = transfer
    prior = double_step.premises[1].premises[0]
    right = admitted_prior_group_step(seq.conclusion.target_group,
                                     bridge=active, proof_target=target)
    assert right is not None
    card = FiniteGroupCardinality(double.group, double.order * 2)
    provider = shared_expansion_provider(active, proof_target=target)
    card_option, = [o for o in provider(card) if o.rule.name == CARD_RULE
                    and o.subgoals == (prior.conclusion, seq.conclusion, right.conclusion)]
    match, = find_inference_matches_for_rule(card_option.rule, (prior, seq, right))
    card_step = apply_inference_match(match)
    goal = FiniteElementOrder(double.group, double.element.expression, card.order)
    option, = expand_cited_double_element_order(goal, bridge=active, proof_target=target)
    assert option.rule.name == RULE_NAME and option.subgoals == (card, double)
    parents = (card_step, double_step)
    match, = find_inference_matches_for_rule(option.rule, parents)
    step = apply_inference_match(match)
    return active, target, seq, eq, goal, option, parents, step


def test_real_full_order_ancestry(full):
    active, target, seq, eq, goal, option, parents, step = full
    card, double = parents
    assert step.rule is ProofRule.INFERENCE and step.conclusion == goal and step.premises == parents
    assert goal.order == (4 if goal.group.sphere_dimension == 6 else 8)
    assert card.premises[1] == seq and double.premises[0] == eq
    assert card.premises[0] == double.premises[1].premises[0]
    assert card.premises[1] == double.premises[1].premises[1].premises[0]
    assert verified_cardinality(card, bridge=active, proof_target=target)
    assert verified_double_element_order(step, bridge=active, proof_target=target)
    assert full_order_from_double(card.conclusion, double.conclusion) == goal
    assert full_order_obligations(goal) == option.subgoals
    for claim in (goal, card.conclusion, double.conclusion, target):
        assert not _typed_reference_steps(active, claim)
    print('PHASE179_R22_FULL_ORDER_N'+str(goal.group.sphere_dimension)+'='+str(goal.order))


def test_conditional_generality_and_invalid_types(full):
    active, target, seq, eq, goal, option, parents, step = full
    card, double = option.subgoals
    # These are conditional arithmetic checks, not new proof evidence.
    for m in (2, 4, 6, 8, 16):
        expected = replace(goal, order=2*m)
        c, d = replace(card, order=2*m), replace(double, order=m)
        assert full_order_from_double(c, d) == expected
        assert full_order_obligations(expected) == (c, d)
    for m in (0, 1, 3, 5, -2, True, 2.0):
        assert full_order_from_double(replace(card, order=2*m), replace(double, order=m)) is None
    for coefficient in (1, 3, -2, True, 2.0):
        assert full_order_from_double(card, replace(double, element=replace(double.element,
                                      coefficient=coefficient))) is None
    for bad in (replace(card, order=card.order+4), replace(card, order=float(card.order)),
                replace(card, group=seq.conclusion.source_group)):
        assert full_order_from_double(bad, double) is None
    assert full_order_from_double(card, replace(double, element=goal.element)) is None
    assert full_order_from_double(card, replace(double, element=Multiple(2,
                                    eq.conclusion.rhs.expression))) is None
    for bad in (replace(goal, order=goal.order*2), replace(goal, order=6),
                replace(goal, order=True), replace(goal, order=float(goal.order)),
                replace(goal, group=seq.conclusion.source_group),
                replace(goal, element=eq.conclusion.rhs.expression)):
        assert not expand_cited_double_element_order(bad, bridge=active, proof_target=target)
    assert not expand_cited_double_element_order(goal, bridge=active, proof_target=None)
    assert not expand_cited_double_element_order(target, bridge=active, proof_target=target)
    with pytest.raises(ValueError):
        cited_double_element_order_rule(goal, card, replace(double, order=double.order*2),
                                         bridge=active, proof_target=target)


def test_missing_duplicate_citations_and_prior_order(full):
    active, target, seq, eq, goal, option, parents, step = full
    for leaf in (seq, eq):
        link, = [l for l in active.proof_links if l.step == leaf]
        for modified in (replace(active, proof_links=tuple(l for l in active.proof_links if l != link)),
                         replace(active, proof_links=active.proof_links+(link,))):
            assert not expand_cited_double_element_order(goal, bridge=modified, proof_target=target)
            rule = cited_double_element_order_rule(goal, *option.subgoals,
                                                   bridge=modified, proof_target=target)
            assert not find_inference_matches_for_rule(rule, parents)
            assert not verified_double_element_order(step, bridge=modified, proof_target=target)
    for prior in (parents[0].premises[0], parents[0].premises[2]):
        assert not expand_cited_double_element_order(goal, bridge=active, proof_target=prior.conclusion)
        assert not verified_double_element_order(step, bridge=active, proof_target=prior.conclusion)


def test_forged_cardinality_and_end_groups(full):
    active, target, seq, eq, goal, option, parents, step = full
    card, double = parents
    a, leaf, c = card.premises
    forged_steps = [ProofStep(card.conclusion, (), ProofRule.INFERENCE),
                    replace(card, rule=ProofRule.GIVEN), replace(card, note='forged'),
                    replace(card, premises=()), replace(card, premises=(c, leaf, a)),
                    replace(card, inference_rule=replace(card.inference_rule, description='forged')),
                    replace(card, conclusion=replace(card.conclusion, order=card.conclusion.order*2))]
    for i, parent in enumerate(card.premises):
        for bad in (ProofStep(parent.conclusion, (), ProofRule.GIVEN),
                    replace(parent, note='forged'),
                    ProofStep(parent.conclusion, (leaf,), ProofRule.INFERENCE,
                              inference_rule=card.inference_rule)):
            forged_steps.append(replace(card, premises=card.premises[:i]+(bad,)+card.premises[i+1:]))
    for bad in forged_steps:
        assert not verified_cardinality(bad, bridge=active, proof_target=target)
        assert not find_inference_matches_for_rule(option.rule, (bad, double))
        assert not verified_double_element_order(replace(step, premises=(bad, double)),
                                                 bridge=active, proof_target=target)


def test_forged_double_and_missing_premises(full):
    active, target, seq, eq, goal, option, parents, step = full
    card, double = parents
    for bad in (ProofStep(double.conclusion, (), ProofRule.INFERENCE),
                replace(double, note='forged'), replace(double, rule=ProofRule.GIVEN),
                replace(double, premises=()), replace(double, premises=(seq, double.premises[1])),
                replace(double, inference_rule=replace(double.inference_rule, description='forged')),
                replace(double, conclusion=replace(double.conclusion, order=double.conclusion.order*2))):
        assert not find_inference_matches_for_rule(option.rule, (card, bad))
        assert not verified_double_element_order(replace(step, premises=(card, bad)),
                                                 bridge=active, proof_target=target)
    for missing in ((), (card,), (double,)):
        assert not find_inference_matches_for_rule(option.rule, missing)
        assert not verified_double_element_order(replace(step, premises=missing),
                                                 bridge=active, proof_target=target)
    assert not verified_double_element_order(replace(step, rule=ProofRule.GIVEN),
                                             bridge=active, proof_target=target)
    assert not verified_double_element_order(replace(step, inference_rule=replace(
        step.inference_rule, description='forged')), bridge=active, proof_target=target)


def test_public_provider_remains_unconnected(full):
    from phase179_r24_finite_cyclic_full_order_public.historical import without_r24_public_connection

    active, target, seq, eq, goal, option, parents, step = full
    with without_r24_public_connection():
        provider = shared_expansion_provider(active, proof_target=target)
        for claim in (goal, target, *option.subgoals):
            assert not any(o.rule.name == RULE_NAME for o in provider(claim))
