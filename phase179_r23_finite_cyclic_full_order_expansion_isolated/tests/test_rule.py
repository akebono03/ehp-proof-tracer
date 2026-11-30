"""Replay the historical cyclic theorems on real R22 ancestry, not mock orders."""
from dataclasses import replace

import pytest

from phase165_r12_r2_quotient_rules import CyclicStructureStatement
from phase165_r3_recursive_search import _typed_reference_steps
from phase165_r52_r9_shared_math import shared_expansion_provider
from phase171_r2j_r4_r8_cyclic_structure.source import cyclic_group_from_generator_order
from phase171_r2j_r4_r9_r7_public_cyclic_root.source import expand_cited_double_cyclic_root
from phase171_r2j_r4_r9_r9_public_cyclic_structure.source import expand_cited_full_order_cyclic_structure
from phase179_r16_cited_short_exact_nonzero_isolated.tests.test_rule import case, public
from phase179_r20_finite_cyclic_image_order_isolated.tests.test_rule import actual
from phase179_r21_element_order_transfer_isolated.tests.test_rule import transfer
from phase179_r22_double_element_order_isolated.tests.test_rule import full
from phase179_r23_finite_cyclic_full_order_expansion_isolated.rule import (
    ROOT_RULE, STRUCTURE_RULE, cyclic_full_order_rule, expand_cited_cyclic_full_order,
    requested_relation, verified_cyclic_full_order,
)
from proof import ProofRule, ProofStep, apply_inference_match, find_inference_matches_for_rule


@pytest.fixture
def cyclic(full):
    active, target, seq, eq, order, _, order_parents, order_step = full
    card_step = order_parents[0]
    structure = CyclicStructureStatement(target.lhs, target.rhs.generator, target.rhs.order)
    parents = (card_step, order_step)
    routes = []
    for goal, name in ((target, ROOT_RULE), (structure, STRUCTURE_RULE)):
        options = expand_cited_cyclic_full_order(goal, bridge=active, proof_target=target)
        option = next(o for o in options if o.rule.name == name
                      and o.subgoals == tuple(p.conclusion for p in parents))
        match, = find_inference_matches_for_rule(option.rule, parents)
        routes.append((option, apply_inference_match(match)))
    return active, target, seq, eq, structure, parents, tuple(routes)


def test_real_root_and_structure_ancestry(cyclic):
    active, target, seq, eq, structure, parents, routes = cyclic
    card, order = parents
    assert card is order.premises[0]
    assert target.rhs.order == (4 if target.lhs.sphere_dimension == 6 else 8)
    assert cyclic_group_from_generator_order(card.conclusion, order.conclusion,
                                            requested=target) == target
    for (option, step), goal in zip(routes, (target, structure)):
        assert step.rule is ProofRule.INFERENCE and step.conclusion == goal
        assert step.premises == parents
        assert verified_cyclic_full_order(step, bridge=active, proof_target=target)
        assert not _typed_reference_steps(active, goal)
    assert all(not _typed_reference_steps(active, p.conclusion) for p in parents)


def test_goal_types_order_and_generator(cyclic):
    active, target, seq, eq, structure, parents, routes = cyclic
    assert requested_relation(target) == requested_relation(structure) == target
    # Conditional theorem check only: no synthetic proof is accepted.
    card, order = (p.conclusion for p in parents)
    for m in (4, 8, 12, 16):
        claim = replace(target, rhs=replace(target.rhs, order=m))
        assert cyclic_group_from_generator_order(replace(card, order=m),
                replace(order, order=m), requested=claim) == claim
    for bad in (replace(target, rhs=replace(target.rhs, order=2)),
                replace(target, rhs=replace(target.rhs, order=6)),
                replace(target, rhs=replace(target.rhs, order=target.rhs.order*2)),
                replace(target, rhs=replace(target.rhs, generator=eq.conclusion.rhs.expression)),
                replace(structure, order=None), replace(structure, group=seq.conclusion.source_group),
                replace(structure, generator=eq.conclusion.rhs.expression), order):
        assert not expand_cited_cyclic_full_order(bad, bridge=active, proof_target=target)
    assert not expand_cited_cyclic_full_order(target, bridge=active, proof_target=None)
    with pytest.raises(ValueError):
        cyclic_full_order_rule(target, card, replace(order, order=order.order*2),
                               bridge=active, proof_target=target)


def test_missing_duplicate_sources_and_prior_order(cyclic):
    active, target, seq, eq, structure, parents, routes = cyclic
    for leaf in (seq, eq):
        link, = [l for l in active.proof_links if l.step == leaf]
        for modified in (replace(active, proof_links=tuple(l for l in active.proof_links if l != link)),
                         replace(active, proof_links=active.proof_links+(link,))):
            for option, step in routes:
                assert not expand_cited_cyclic_full_order(step.conclusion, bridge=modified,
                                                          proof_target=target)
                assert not verified_cyclic_full_order(step, bridge=modified, proof_target=target)
                rule = cyclic_full_order_rule(step.conclusion, *option.subgoals,
                                               bridge=modified, proof_target=target)
                assert not find_inference_matches_for_rule(rule, parents)
    for prior in (parents[0].premises[0], parents[0].premises[2]):
        for _, step in routes:
            assert not expand_cited_cyclic_full_order(step.conclusion, bridge=active,
                                                      proof_target=prior.conclusion)
            assert not verified_cyclic_full_order(step, bridge=active, proof_target=prior.conclusion)


def test_forged_orders_and_cardinality_rejected(cyclic):
    active, target, seq, eq, structure, parents, routes = cyclic
    for i, parent in enumerate(parents):
        for bad in (ProofStep(parent.conclusion, (), ProofRule.INFERENCE),
                    replace(parent, rule=ProofRule.GIVEN), replace(parent, note='forged'),
                    replace(parent, premises=()),
                    replace(parent, inference_rule=replace(parent.inference_rule, description='forged')),
                    replace(parent, conclusion=replace(parent.conclusion, order=parent.conclusion.order*2))):
            forged = parents[:i]+(bad,)+parents[i+1:]
            for option, step in routes:
                assert not find_inference_matches_for_rule(option.rule, forged)
                assert not verified_cyclic_full_order(replace(step, premises=forged),
                                                       bridge=active, proof_target=target)


def test_root_cannot_be_given_or_missing_ancestor(cyclic):
    active, target, seq, eq, structure, parents, routes = cyclic
    for option, step in routes:
        for missing in ((), (parents[0],), (parents[1],)):
            assert not find_inference_matches_for_rule(option.rule, missing)
            assert not verified_cyclic_full_order(replace(step, premises=missing),
                                                   bridge=active, proof_target=target)
        assert not verified_cyclic_full_order(replace(step, rule=ProofRule.GIVEN),
                                               bridge=active, proof_target=target)
        assert not verified_cyclic_full_order(replace(step, inference_rule=replace(
            step.inference_rule, name='forged')), bridge=active, proof_target=target)


def test_historical_order_four_boundary_and_public_provider(cyclic):
    from phase179_r24_finite_cyclic_full_order_public.historical import without_r24_public_connection

    active, target, seq, eq, structure, parents, routes = cyclic
    old_root = expand_cited_double_cyclic_root(target, (eq.conclusion,))
    old_structure = expand_cited_full_order_cyclic_structure(structure, (eq.conclusion,))
    if target.rhs.order == 4:
        assert old_root and old_structure
        assert old_root[0].subgoals == old_structure[0].subgoals == routes[0][0].subgoals
    else:
        assert not old_root and not old_structure
        with without_r24_public_connection():
            provider = shared_expansion_provider(active, proof_target=target)
            for option, step in routes:
                assert not any(o.rule.name == option.rule.name and o.subgoals == option.subgoals
                               for o in provider(step.conclusion))
