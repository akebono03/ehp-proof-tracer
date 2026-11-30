"""Public connection, priority, negative admission, and real root ancestry."""
from dataclasses import replace
from unittest.mock import patch

from phase165_r3_recursive_search import _typed_reference_steps
from phase165_r52_r9_shared_math import build_shared_typed_bridge, shared_expansion_provider
from phase169_r10e4_ordered_db_prior.db_prior import exact_prior_database_result, verified_db_step
from phase171_r2j_r4_r6_middle_cardinality.source import FiniteGroupCardinality
from phase171_r2j_r4_r7_nonzero_nu_order.source import FiniteElementOrder, NonZeroGroupElement
from phase165_r12_r2_quotient_rules import CyclicStructureStatement
from phase179_r14_cited_short_exact_cardinality_isolated.rule import RULE_NAME as CARD_RULE
from phase179_r16_cited_short_exact_nonzero_isolated.rule import (
    INJECTION_RULE, IMAGE_RULE, DOUBLE_RULE, RULE_NAMES, expand_cited_short_exact_nonzero,
    unique_cited, verified_image, verified_injection,
)
from phase179_r16_cited_short_exact_nonzero_isolated.tests.test_rule import case, public, replay
from phase179_r17_cited_short_exact_nonzero_public.historical import without_r16_public_connection
from proof import ProofRule, ProofStep, apply_inference_match, find_inference_matches_for_rule

ORDER_RULE = 'finite order-four group and nonzero double imply order-four element'
CYCLIC_RULE = 'proved finite cardinality and full element order imply cyclic structure'


def signature(options):
    return tuple((o.rule.name, o.subgoals) for o in options)


def test_public_candidates_preferred_and_old_order_preserved(case):
    active, target, prior, seq, eq, goal, image, injection = case
    provider = shared_expansion_provider(active, proof_target=target)
    options, steps = replay(case)
    for option, step in zip(options, steps):
        actual = provider(step.conclusion)
        assert signature(actual)[0] == (option.rule.name, option.subgoals)
        with without_r16_public_connection():
            historical = provider(step.conclusion)
        assert signature(tuple(o for o in actual if o.rule.name not in RULE_NAMES)) == signature(historical)
        match, = find_inference_matches_for_rule(actual[0].rule, step.premises)
        assert apply_inference_match(match).conclusion == step.conclusion
        for i, parent in enumerate(step.premises):
            forged = ProofStep(parent.conclusion, (), ProofRule.GIVEN)
            assert not find_inference_matches_for_rule(actual[0].rule, step.premises[:i]+(forged,)+step.premises[i+1:])
            assert not find_inference_matches_for_rule(actual[0].rule, step.premises[:i]+step.premises[i+1:])
    with without_r16_public_connection():
        historical = signature(provider(target))
    assert signature(provider(target)) == historical
    for claim in (target, goal, image, injection):
        assert not _typed_reference_steps(active, claim)


def test_public_rejects_missing_or_duplicate_source_links(case):
    active, target, prior, seq, eq, goal, image, injection = case
    for leaf, statement, name in ((seq, injection, INJECTION_RULE), (seq, image, IMAGE_RULE),
                                  (eq, goal, DOUBLE_RULE)):
        link, = [l for l in active.proof_links if l.step == leaf]
        for modified in (replace(active, proof_links=tuple(l for l in active.proof_links if l != link)),
                         replace(active, proof_links=active.proof_links+(link,))):
            provider = shared_expansion_provider(modified, proof_target=target)
            assert not any(o.rule.name == name for o in provider(statement))
    # In the active context the actual proof target cannot be used as its own prior.
    provider = shared_expansion_provider(active, proof_target=prior.conclusion)
    assert not any(o.rule.name == IMAGE_RULE for o in provider(image))


def capture_public_result(n, k):
    import phase165_r52_r9_shared_math as shared
    import phase165_r52_r2_search_adapter as adapter
    from phase179_r1_source_first_audit.audit import observe

    captures = []

    def capture(real):
        def call(*args, **kwargs):
            result = real(*args, **kwargs)
            if (kwargs.get('n'), kwargs.get('k')) == (n, k):
                captures.append((dict(kwargs), result))
            return result
        return call

    with patch.object(shared, 'search_registered_partial_proof', capture(shared.search_registered_partial_proof)), \
         patch.object(adapter, 'search_registered_partial_proof', capture(adapter.search_registered_partial_proof)):
        row = observe(n, k)
    assert len(captures) == 1
    context, result = captures[0]
    return row, context, result


def verify_completed_ancestry(row, context, result):
    """Inspect only the canonical accepted root and its actual ancestors."""
    from phase179_r12_lemma514_source_isolated.source import canonical_lemma514
    from phase179_r14_cited_short_exact_cardinality_isolated.source import canonical_514
    from phase179_r16_cited_short_exact_nonzero_isolated.rule import image_from_equality, injection_from_sequence
    from phase178_r1_k6_source_first_audit.audit import statement

    target, active = context['goal'], context['bridge']
    seq, eq = canonical_514()[0], canonical_lemma514()[5]
    assert target == exact_prior_database_result(6,7) == result.conclusion
    assert result.target == seq.middle_group
    assert row['status'] == 'complete' and row['web_key'] == 'generic-complete-proof'
    assert row['trust_verified'] is True and row['open_goal_count'] == row['target_given_count'] == 0
    assert not result.open_goals and row['model_citation_count'] > 0
    root, = [s for s in result.proven_steps if s.conclusion == target]
    assert root.rule is ProofRule.INFERENCE
    ancestry, seen = [], set()

    def visit(step):
        if id(step) in seen:
            return
        seen.add(id(step))
        ancestry.append(step)
        for parent in step.premises:
            visit(parent)

    visit(root)
    assert all(any(s is accepted for accepted in result.proven_steps) for s in ancestry)
    card_goal = FiniteGroupCardinality(target.lhs,4)
    order_goal = FiniteElementOrder(target.lhs,target.rhs.generator,4)
    double_goal = NonZeroGroupElement(target.lhs,eq.lhs)
    image_goal = image_from_equality(double_goal,eq)
    inject_goal = injection_from_sequence(seq)

    def inference(claim, name):
        step, = [s for s in ancestry if s.conclusion == claim and s.rule is ProofRule.INFERENCE
                 and s.inference_rule.name == name]
        assert not _typed_reference_steps(active,claim)
        assert any(c['goal'] == statement(claim) and any(o['rule'] == name for o in c['options'])
                   for c in row['provider_calls'])
        match, = find_inference_matches_for_rule(step.inference_rule,step.premises)
        assert apply_inference_match(match).conclusion == claim
        return step

    card = inference(card_goal,CARD_RULE)
    order = inference(order_goal,ORDER_RULE)
    double = inference(double_goal,DOUBLE_RULE)
    image = inference(image_goal,IMAGE_RULE)
    inject = inference(inject_goal,INJECTION_RULE)
    assert order.premises == (card,double)
    assert double.premises[0] == unique_cited(active,eq) and double.premises[1] is image
    assert verified_image(image,bridge=active,proof_target=target)
    assert image.premises[1] is inject and verified_injection(inject,bridge=active)
    assert inject.premises == (unique_cited(active,seq),)
    assert card.premises[1] is inject.premises[0]
    assert card.premises[0] is image.premises[0]
    for parent, expected in ((card.premises[0],exact_prior_database_result(5,7)),
                             (card.premises[2],exact_prior_database_result(11,2))):
        assert parent.conclusion == expected
        assert verified_db_step(parent,proof_target=target,bridge=active) or unique_cited(active,expected) == parent
    assert double.premises[0].inference_rule.literature_reference.locator == 'Lemma 5.14'
    assert inject.premises[0].inference_rule.literature_reference.locator == '(5.14)'
    assert not _typed_reference_steps(active,target)
    assert not any(s.rule is ProofRule.GIVEN and s.conclusion == target for s in ancestry)
    if root.inference_rule.name == 'finite cyclic structure gives group relation':
        cyclic = inference(CyclicStructureStatement(target.lhs,target.rhs.generator,4),CYCLIC_RULE)
        assert root.premises == (cyclic,) and cyclic.premises == (card,order)
    else:
        assert root.inference_rule.name == 'finite group generated by an element of full order'
        assert root.premises == (card,order)
    match, = find_inference_matches_for_rule(root.inference_rule,root.premises)
    assert apply_inference_match(match).conclusion == target
    return {'root_ancestry_count':len(ancestry),'root_rule':root.inference_rule.name,
            'given_count':sum(s.rule is ProofRule.GIVEN for s in ancestry),
            'inference_count':sum(s.rule is ProofRule.INFERENCE for s in ancestry)}


def test_actual_verified_public_root_ancestry():
    row, context, result = capture_public_result(6,7)
    counts = verify_completed_ancestry(row,context,result)
    print('PHASE179_R17_ROOT_ANCESTRY=VERIFIED')
    print('PHASE179_R17_ROOT_COUNTS='+repr(counts))
