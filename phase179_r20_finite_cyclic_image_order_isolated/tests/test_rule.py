"""Replay the isolated inference on two authentic short exact sequences."""
from dataclasses import replace

import pytest

from expression import MapApplication, Multiple
from homotopy_groups import TodaPrimaryGroup, TodaSuspensionMap
from map_facts import EHP_E_MAP, EHP_H_MAP
from phase165_r3_recursive_search import _typed_reference_steps
from phase165_r14_r6_generic_iso import MapInjective
from phase165_r52_r9_shared_math import shared_expansion_provider
from phase171_r2j_r4_r7_nonzero_nu_order.source import FiniteElementOrder
from phase179_r16_cited_short_exact_nonzero_isolated.tests.test_rule import case, public, replay
from phase179_r20_finite_cyclic_image_order_isolated.rule import (
    RULE_NAME, cited_generator_image_order_rule, expand_cited_generator_image_order,
    finite_cyclic_image_order, verified_generator_image_order,
)
from proof import ProofRule, ProofStep, apply_inference_match, find_inference_matches_for_rule


@pytest.fixture
def actual(case):
    active, target, prior, seq, eq, double, image, injection = case
    _, steps = replay(case)
    inject = steps[0]
    goal = FiniteElementOrder(image.group, image.element, prior.conclusion.rhs.order)
    option, = expand_cited_generator_image_order(goal, bridge=active, proof_target=target)
    assert option.rule.name == RULE_NAME and option.subgoals == (prior.conclusion, injection)
    parents = (prior, inject)
    match, = find_inference_matches_for_rule(option.rule, parents)
    step = apply_inference_match(match)
    return active, target, seq, eq, goal, option, parents, step


def test_real_image_order_ancestry(actual):
    active, target, seq, eq, goal, option, parents, step = actual
    assert step.rule is ProofRule.INFERENCE and step.conclusion == goal and step.premises == parents
    assert parents[1].premises == (seq,)
    assert verified_generator_image_order(step, bridge=active, proof_target=target)
    assert goal.order == (2 if goal.group.sphere_dimension == 6 else 4)
    assert goal.element == MapApplication(EHP_E_MAP, eq.conclusion.rhs.expression)
    assert not _typed_reference_steps(active, goal) and not _typed_reference_steps(active, target)
    print('PHASE179_R20_IMAGE_ORDER_N'+str(goal.group.sphere_dimension)+'='+str(goal.order))


def test_forged_or_missing_premises(actual):
    active, target, seq, eq, goal, option, parents, step = actual
    prior, inject = parents
    for bad in (ProofStep(prior.conclusion, (), ProofRule.GIVEN),
                replace(prior, note='forged'), replace(prior, rule=ProofRule.INFERENCE)):
        assert not find_inference_matches_for_rule(option.rule, (bad, inject))
        assert not verified_generator_image_order(replace(step, premises=(bad, inject)),
                                                   bridge=active, proof_target=target)
    for bad in (ProofStep(inject.conclusion, (), ProofRule.INFERENCE),
                replace(inject, rule=ProofRule.GIVEN), replace(inject, premises=(eq,)),
                replace(inject, premises=(replace(seq, note='forged'),))):
        assert not find_inference_matches_for_rule(option.rule, (prior, bad))
        assert not verified_generator_image_order(replace(step, premises=(prior, bad)),
                                                   bridge=active, proof_target=target)
    for missing in ((), (prior,), (inject,)):
        assert not find_inference_matches_for_rule(option.rule, missing)
    assert not verified_generator_image_order(replace(step, rule=ProofRule.GIVEN),
                                               bridge=active, proof_target=target)


def test_source_links_and_self_citation(actual):
    active, target, seq, eq, goal, option, parents, step = actual
    link, = [link for link in active.proof_links if link.step == seq]
    for modified in (replace(active, proof_links=tuple(l for l in active.proof_links if l != link)),
                     replace(active, proof_links=active.proof_links+(link,))):
        assert not expand_cited_generator_image_order(goal, bridge=modified, proof_target=target)
        rule = cited_generator_image_order_rule(goal, *option.subgoals, bridge=modified, proof_target=target)
        assert not find_inference_matches_for_rule(rule, parents)
        assert not verified_generator_image_order(step, bridge=modified, proof_target=target)
    assert not expand_cited_generator_image_order(goal, bridge=active, proof_target=parents[0].conclusion)
    with pytest.raises(ValueError):
        cited_generator_image_order_rule(goal, *option.subgoals, bridge=active,
                                        proof_target=parents[0].conclusion)


def test_geometry_generator_order_and_conditional_generality(actual):
    active, target, seq, eq, goal, option, parents, step = actual
    source, injection = option.subgoals
    for m in (0, 1, True, -1):
        assert finite_cyclic_image_order(replace(source, rhs=replace(source.rhs, order=m)),
                                         injection, goal.element) is None
    for m in (2, 4, 8, 16):
        # A conditional constructor check only; no synthetic proof premise is accepted.
        claim = replace(source, rhs=replace(source.rhs, order=m))
        assert finite_cyclic_image_order(claim, injection, goal.element) == replace(goal, order=m)
    assert finite_cyclic_image_order(source, injection, replace(goal.element, map=EHP_H_MAP)) is None
    assert finite_cyclic_image_order(source, injection, replace(goal.element, expression=eq.conclusion.lhs.expression)) is None
    assert finite_cyclic_image_order(source, injection, replace(goal.element, expression=Multiple(2, goal.element.expression))) is None
    wrong = MapInjective(TodaSuspensionMap(source.lhs, TodaPrimaryGroup(20, 10)))
    assert finite_cyclic_image_order(source, wrong, goal.element) is None
    for invalid in (replace(goal, order=goal.order*2), replace(goal, order=True),
                    replace(goal, group=source.lhs), replace(goal, element=eq.conclusion.lhs)):
        assert not expand_cited_generator_image_order(invalid, bridge=active, proof_target=target)
    assert not expand_cited_generator_image_order(goal, bridge=active, proof_target=None)
    assert not expand_cited_generator_image_order(target, bridge=active, proof_target=target)


def test_public_provider_remains_unconnected(actual):
    from phase179_r24_finite_cyclic_full_order_public.historical import without_r24_public_connection

    active, target, seq, eq, goal, option, parents, step = actual
    with without_r24_public_connection():
        provider = shared_expansion_provider(active, proof_target=target)
        assert not any(candidate.rule.name == RULE_NAME for candidate in provider(goal))
        assert not any(candidate.rule.name == RULE_NAME for candidate in provider(target))
