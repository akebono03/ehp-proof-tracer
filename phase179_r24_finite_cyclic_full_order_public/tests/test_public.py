"""R24 candidate ordering and actual accepted proof ancestry."""
from dataclasses import replace

from phase165_r12_r2_quotient_rules import CyclicStructureStatement
from phase165_r3_recursive_search import _typed_reference_steps
from phase165_r52_r9_shared_math import shared_expansion_provider
from phase169_r10e4_ordered_db_prior.db_prior import exact_prior_database_result
from phase178_r1_k6_source_first_audit.audit import statement
from phase179_r16_cited_short_exact_nonzero_isolated.rule import verified_presentation, unique_cited
from phase179_r16_cited_short_exact_nonzero_isolated.tests.test_rule import case, public
from phase179_r17_cited_short_exact_nonzero_public.tests.test_public import (
    capture_public_result, verify_completed_ancestry,
)
from phase179_r20_finite_cyclic_image_order_isolated.tests.test_rule import actual
from phase179_r21_element_order_transfer_isolated.tests.test_rule import transfer
from phase179_r22_double_element_order_isolated.tests.test_rule import full
from phase179_r23_finite_cyclic_full_order_expansion_isolated.tests.test_rule import cyclic
from phase179_r23_finite_cyclic_full_order_expansion_isolated.rule import (
    ROOT_RULE, STRUCTURE_RULE, verified_cyclic_full_order,
)
from phase179_r24_finite_cyclic_full_order_public.historical import without_r24_public_connection
from phase179_r24_finite_cyclic_full_order_public.provider import public_full_order_options
from proof import ProofRule, ProofStep, apply_inference_match, find_inference_matches_for_rule


def signature(options):
    return tuple((o.rule.name, o.subgoals) for o in options)


def chain_nodes(cyclic):
    active, target, seq, eq, structure, parents, routes = cyclic
    card, order = parents
    double = order.premises[1]
    image = double.premises[1]
    return (image, double, order, routes[0][1], routes[1][1])


def test_append_only_and_replay(cyclic):
    active, target, seq, eq, structure, parents, routes = cyclic
    provider = shared_expansion_provider(active, proof_target=target)
    for step in chain_nodes(cyclic):
        goal = step.conclusion
        with without_r24_public_connection():
            old = provider(goal)
        current = provider(goal)
        added = public_full_order_options(goal, bridge=active, proof_target=target)
        assert signature(current)[:len(old)] == signature(old)
        expected = list(signature(old))
        for key in signature(added):
            if key not in expected:
                expected.append(key)
        assert signature(current) == tuple(expected)
        wanted = (step.inference_rule.name, tuple(p.conclusion for p in step.premises))
        assert wanted in signature(added)
        if wanted not in signature(old):
            option = next(o for o in current if (o.rule.name, o.subgoals) == wanted)
            match = next(m for m in find_inference_matches_for_rule(option.rule, step.premises)
                         if apply_inference_match(m).conclusion == goal)
            assert apply_inference_match(match).premises == step.premises
            for i, p in enumerate(step.premises):
                forged = ProofStep(p.conclusion, (), ProofRule.GIVEN)
                assert not find_inference_matches_for_rule(option.rule, step.premises[:i]+(forged,)+step.premises[i+1:])
        assert not _typed_reference_steps(active, goal)
    assert not public_full_order_options(target, bridge=active, proof_target=None)


def test_new_options_reject_missing_sources(cyclic):
    active, target, seq, eq, structure, parents, routes = cyclic
    nodes = chain_nodes(cyclic)
    for leaf in (seq, eq):
        link, = [l for l in active.proof_links if l.step == leaf]
        for changed in (replace(active, proof_links=tuple(l for l in active.proof_links if l != link)),
                        replace(active, proof_links=active.proof_links+(link,))):
            # R20 depends on the sequence only, not the double equality.
            for step in nodes if leaf == seq else nodes[1:]:
                assert not public_full_order_options(step.conclusion, bridge=changed, proof_target=target)
    prior = parents[0].premises[0]
    for step in nodes:
        assert not public_full_order_options(step.conclusion, bridge=active, proof_target=prior.conclusion)


def verify_n7_public(row, context, result):
    """Inspect the actual accepted root; independently replay all its ancestors."""
    active, target = context['bridge'], context['goal']
    assert target == exact_prior_database_result(7, 7) == result.conclusion
    assert result.target == target.lhs and target.rhs.order == 8
    assert row['status'] == 'complete' and row['web_key'] == 'generic-complete-proof'
    assert row['trust_verified'] is True and row['open_goal_count'] == row['target_given_count'] == 0
    assert not result.open_goals and row['model_citation_count'] > 0
    root = next(s for s in result.proven_steps if s.conclusion == target and s.rule is ProofRule.INFERENCE)
    chain = root
    if root.inference_rule.name == 'finite cyclic structure gives group relation':
        assert len(root.premises) == 1
        chain = root.premises[0]
        assert chain.conclusion == CyclicStructureStatement(target.lhs, target.rhs.generator, 8)
        assert chain.inference_rule.name == STRUCTURE_RULE
    else:
        assert root.inference_rule.name == ROOT_RULE
    assert verified_cyclic_full_order(chain, bridge=active, proof_target=target)
    card, order = chain.premises
    card2, double = order.premises
    eq, image = double.premises
    prior, injection = image.premises
    left, seq, right = card.premises
    assert card is card2 and left is prior and injection.premises == (seq,)
    assert left.conclusion == exact_prior_database_result(6, 7)
    assert right.conclusion == exact_prior_database_result(13, 1)
    assert all(verified_presentation(p, bridge=active, proof_target=target) for p in (left, right))
    assert unique_cited(active, eq.conclusion) == eq and unique_cited(active, seq.conclusion) == seq
    assert eq.inference_rule.literature_reference.locator == 'Lemma 5.14'
    assert seq.inference_rule.literature_reference.locator == '(5.14)'
    assert (card.conclusion.order, order.conclusion.order, double.conclusion.order, image.conclusion.order) == (8, 8, 4, 4)
    seen, ancestry = set(), []
    def visit(step):
        if id(step) in seen:
            return
        seen.add(id(step))
        ancestry.append(step)
        for p in step.premises:
            visit(p)
    visit(root)
    assert all(any(s is accepted for accepted in result.proven_steps) for s in ancestry)
    givens = [s for s in ancestry if s.rule is ProofRule.GIVEN]
    assert len(givens) == 4 and len(ancestry) in (10, 11)
    assert set(map(id, givens)) == set(map(id, (left, seq, right, eq)))
    assert not _typed_reference_steps(active, target)
    for step in ancestry:
        if step.rule is ProofRule.GIVEN:
            continue
        assert step.rule is ProofRule.INFERENCE and not _typed_reference_steps(active, step.conclusion)
        assert any(c['goal'] == statement(step.conclusion) and any(o['rule'] == step.inference_rule.name for o in c['options'])
                   for c in row['provider_calls'])
        assert any(apply_inference_match(m).conclusion == step.conclusion
                   for m in find_inference_matches_for_rule(step.inference_rule, step.premises))
    return {'root_ancestry_count': len(ancestry), 'given_count': len(givens),
            'inference_count': len(ancestry)-len(givens), 'root_rule': root.inference_rule.name}


def test_actual_n7_public_completion():
    row, context, result = capture_public_result(7, 7)
    counts = verify_n7_public(row, context, result)
    print('PHASE179_R24_PUBLIC_N7_ROOT_COUNTS='+repr(counts))


def test_actual_n6_preserved_and_historical_n7():
    row, context, result = capture_public_result(6, 7)
    counts = verify_completed_ancestry(row, context, result)
    assert counts['root_ancestry_count'] == 11 and row['model_citation_count'] == 4
    with without_r24_public_connection():
        old, _, old_result = capture_public_result(7, 7)
    assert old['status'] == 'search_failed' and old['web_key'] == 'generic-partial-proof'
    assert old['open_goal_count'] == 3 and old['proven_step_count'] == old['model_citation_count'] == 0
    assert old['target_given_count'] == 0 and not old['trust_verified']
