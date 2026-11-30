"""Real Lemma 5.14 leaves and R20 image-order replay for both dimensions."""
from dataclasses import replace

import pytest

from expression import MapApplication, Suspension
from homotopy_groups import TodaPrimaryGroup, TodaSuspensionMap
from map_facts import EHP_E_MAP, EHP_H_MAP
from phase165_r3_recursive_search import _typed_reference_steps
from phase165_r52_r9_shared_math import shared_expansion_provider
from phase171_r2j_r4_r7_nonzero_nu_order.source import FiniteElementOrder
from phase179_r16_cited_short_exact_nonzero_isolated.tests.test_rule import case, public
from phase179_r20_finite_cyclic_image_order_isolated.tests.test_rule import actual
from phase179_r21_element_order_transfer_isolated.rule import (
    RULE_NAME, cited_element_order_transfer_rule, element_order_transfer,
    expand_cited_element_order_transfer, image_order_from_equality,
    verified_element_order_transfer,
)
from proof import ProofRule, ProofStep, apply_inference_match, find_inference_matches_for_rule


@pytest.fixture
def transfer(actual):
    active, target, seq, eq, image, _, _, image_step = actual
    goal = FiniteElementOrder(image.group, eq.conclusion.lhs, image.order)
    option, = expand_cited_element_order_transfer(goal, bridge=active, proof_target=target)
    assert option.rule.name == RULE_NAME and option.subgoals == (eq.conclusion, image)
    parents = (eq, image_step)
    match, = find_inference_matches_for_rule(option.rule, parents)
    step = apply_inference_match(match)
    return active, target, seq, eq, image, goal, option, parents, step


def test_real_transfer_ancestry(transfer):
    active, target, seq, eq, image, goal, option, parents, step = transfer
    assert type(eq.conclusion.rhs) is Suspension
    assert image.element == MapApplication(EHP_E_MAP, eq.conclusion.rhs.expression)
    assert eq.inference_rule.literature_reference.locator == 'Lemma 5.14'
    assert step.rule is ProofRule.INFERENCE and step.conclusion == goal and step.premises == parents
    assert verified_element_order_transfer(step, bridge=active, proof_target=target)
    assert image_order_from_equality(goal, eq.conclusion) == image
    assert element_order_transfer(eq.conclusion, image) == goal
    assert goal.order == (2 if goal.group.sphere_dimension == 6 else 4)
    for claim in (goal, image, target):
        assert not _typed_reference_steps(active, claim)
    normalized = replace(eq.conclusion, rhs=image.element)
    assert not _typed_reference_steps(active, normalized)
    print('PHASE179_R21_DOUBLE_ORDER_N'+str(goal.group.sphere_dimension)+'='+str(goal.order))


def test_geometry_order_and_literal_identity(transfer):
    active, target, seq, eq, image, goal, option, parents, step = transfer
    for coefficient in (1, 3, -2, True, 2.0):
        lhs = replace(eq.conclusion.lhs, coefficient=coefficient)
        assert element_order_transfer(replace(eq.conclusion, lhs=lhs), image) is None
    for order in (0, 1, -2, True, 2.0):
        assert element_order_transfer(eq.conclusion, replace(image, order=order)) is None
    for order in (2, 4, 8, 16):
        assert element_order_transfer(eq.conclusion, replace(image, order=order)) == replace(goal, order=order)
    for bad in (replace(image, element=replace(image.element, map=EHP_H_MAP)),
                replace(image, group=seq.conclusion.source_group),
                replace(image, element=replace(image.element, expression=eq.conclusion.lhs.expression))):
        assert element_order_transfer(eq.conclusion, bad) is None
    assert element_order_transfer(replace(eq.conclusion, rhs=image.element), image) is None
    for bad in (replace(goal, order=goal.order*2), replace(goal, order=True),
                replace(goal, group=seq.conclusion.source_group),
                replace(goal, element=eq.conclusion.lhs.expression),
                replace(goal, element=replace(goal.element, coefficient=3)),
                replace(goal, element=replace(goal.element, expression=image.element.expression))):
        assert not expand_cited_element_order_transfer(bad, bridge=active, proof_target=target)
    assert not expand_cited_element_order_transfer(goal, bridge=active, proof_target=None)
    assert not expand_cited_element_order_transfer(target, bridge=active, proof_target=target)
    with pytest.raises(ValueError):
        cited_element_order_transfer_rule(replace(goal, order=goal.order*2), eq.conclusion, image,
                                          bridge=active, proof_target=target)


def test_missing_duplicate_citation_and_prior_order(transfer):
    active, target, seq, eq, image, goal, option, parents, step = transfer
    for leaf in (eq, seq):
        link, = [l for l in active.proof_links if l.step == leaf]
        for modified in (replace(active, proof_links=tuple(l for l in active.proof_links if l != link)),
                         replace(active, proof_links=active.proof_links+(link,))):
            assert not expand_cited_element_order_transfer(goal, bridge=modified, proof_target=target)
            rule = cited_element_order_transfer_rule(goal, eq.conclusion, image,
                                                      bridge=modified, proof_target=target)
            assert not find_inference_matches_for_rule(rule, parents)
            assert not verified_element_order_transfer(step, bridge=modified, proof_target=target)
    prior = parents[1].premises[0]
    assert not expand_cited_element_order_transfer(goal, bridge=active, proof_target=prior.conclusion)
    assert not verified_element_order_transfer(step, bridge=active, proof_target=prior.conclusion)


def test_forged_steps_and_missing_premises(transfer):
    active, target, seq, eq, image, goal, option, parents, step = transfer
    leaf, image_step = parents
    prior, injection = image_step.premises
    for bad in (ProofStep(leaf.conclusion, (), ProofRule.GIVEN),
                replace(leaf, note='forged'), replace(leaf, rule=ProofRule.INFERENCE)):
        assert not find_inference_matches_for_rule(option.rule, (bad, image_step))
        assert not verified_element_order_transfer(replace(step, premises=(bad, image_step)),
                                                   bridge=active, proof_target=target)
    wrong_injection = replace(injection, conclusion=replace(injection.conclusion,
        map=TodaSuspensionMap(prior.conclusion.lhs, TodaPrimaryGroup(20, 10))))
    for bad in (ProofStep(image, (), ProofRule.INFERENCE),
                replace(image_step, note='forged'), replace(image_step, rule=ProofRule.GIVEN),
                replace(image_step, premises=()), replace(image_step, premises=(prior, leaf)),
                replace(image_step, premises=(replace(prior, note='forged'), injection)),
                replace(image_step, premises=(prior, replace(injection, premises=(leaf,)))),
                replace(image_step, premises=(prior, wrong_injection)),
                replace(image_step, inference_rule=replace(image_step.inference_rule, description='forged')),
                replace(image_step, conclusion=replace(image, order=image.order*2))):
        assert not find_inference_matches_for_rule(option.rule, (leaf, bad))
        assert not verified_element_order_transfer(replace(step, premises=(leaf, bad)),
                                                   bridge=active, proof_target=target)
    for missing in ((), (leaf,), (image_step,)):
        assert not find_inference_matches_for_rule(option.rule, missing)
        assert not verified_element_order_transfer(replace(step, premises=missing),
                                                   bridge=active, proof_target=target)
    assert not verified_element_order_transfer(replace(step, rule=ProofRule.GIVEN),
                                               bridge=active, proof_target=target)


def test_public_provider_remains_unconnected(transfer):
    from phase179_r24_finite_cyclic_full_order_public.historical import without_r24_public_connection

    active, target, seq, eq, image, goal, option, parents, step = transfer
    with without_r24_public_connection():
        provider = shared_expansion_provider(active, proof_target=target)
        for claim in (goal, image, target):
            assert not any(o.rule.name == RULE_NAME for o in provider(claim))
