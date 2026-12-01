"""Independent replay using the actual R26 public source contexts."""
from dataclasses import replace
from unittest.mock import patch

import pytest

from phase165_r3_recursive_search import _typed_reference_steps
from phase169_r10e4_ordered_db_prior.db_prior import admitted_prior_group_step, verified_db_step
from phase179_r1_source_first_audit import audit as r1
from phase179_r16_cited_short_exact_nonzero_isolated.rule import unique_cited
from phase179_r17_cited_short_exact_nonzero_public.tests.test_public import capture_public_result
from phase179_r27_cited_direct_sum_isolated.rule import (
    RULE_NAME, SOURCE, direct_sum_conclusion, direct_sum_inputs, expand_cited_direct_sum,
    replay_source, verified_direct_sum,
)
from proof import ProofRule, ProofStep, apply_inference_match, find_inference_matches_for_rule


@pytest.fixture(scope='module',params=((4,3),(8,7)))
def case(request):
    n,k = request.param
    from phase179_r28_cited_direct_sum_public.historical import without_r28_public_connection
    with without_r28_public_connection(), patch.object(r1,'TARGETS',((4,3),(8,7))):
        row,context,result = capture_public_result(n,k)
    active,target,provider = context['bridge'],context['goal'],context['expansion_provider']
    if n == 4:
        assert row['status'] == 'complete'
        assert row['web_key'] == 'generic-complete-proof'
        assert row['trust_verified'] and row['open_goal_count'] == 0
        assert result.conclusion == target
    else:
        # R26 permits both genuine incomplete search outcomes before R28.
        assert row['status'] in ('partial', 'search_failed')
        assert row['web_key'] == 'generic-partial-proof'
        assert not row['trust_verified'] and result.conclusion is None
    print(f"PHASE179_R27_N{n}_PUBLIC_BASELINE={row['status']}")
    assert row['target_given_count'] == 0 and not _typed_reference_steps(active,target)
    option, = expand_cited_direct_sum(target,bridge=active,proof_target=target)
    source,lower,diagonal,hopf = option.subgoals
    parents = (unique_cited(active,source),
               admitted_prior_group_step(lower.lhs,proof_target=target,bridge=active),
               admitted_prior_group_step(diagonal.lhs,proof_target=target,bridge=active),
               replay_source(active,hopf))
    assert all(p is not None for p in parents)
    match, = find_inference_matches_for_rule(option.rule,parents)
    step = apply_inference_match(match)
    return active,target,provider,option,parents,step


def test_real_cited_direct_sum(case):
    active,target,provider,option,parents,step = case
    assert step.conclusion == target and step.rule is ProofRule.INFERENCE
    assert step.premises == parents and verified_direct_sum(step,bridge=active,proof_target=target)
    assert all(verified_db_step(p,proof_target=target,bridge=active) for p in parents[1:3])
    assert parents[0].inference_rule.literature_reference.locator == 'Proposition 4.4'
    assert not any(o.rule.name == RULE_NAME for o in provider(target))
    assert admitted_prior_group_step(target.lhs,proof_target=target,bridge=active) is None
    print('PHASE179_R27_N'+str(target.lhs.sphere_dimension)+'_DIRECT_SUM_REPLAY=VERIFIED')


def test_wrong_dimensions_orders_and_generators(case):
    active,target,provider,option,parents,step = case
    free,finite = target.rhs.summands
    source,lower,diagonal,hopf = option.subgoals
    for altered in (replace(target,lhs=replace(target.lhs,group_dimension=target.lhs.group_dimension+1)),
                    replace(target,rhs=replace(target.rhs,summands=(finite,free))),
                    replace(target,rhs=replace(target.rhs,summands=(free,replace(finite,order=True)))),
                    replace(target,rhs=replace(target.rhs,summands=(free,replace(finite,order=finite.order*2)))),
                    replace(target,rhs=replace(target.rhs,summands=(free,replace(finite,generator=free.generator))))):
        assert not expand_cited_direct_sum(altered,bridge=active,proof_target=altered)
    assert direct_sum_conclusion(source,lower,diagonal,replace(hopf,rhs=free.generator),requested=target) is None
    assert direct_sum_inputs(target) is not None
    assert not expand_cited_direct_sum(target,bridge=active,proof_target=lower)


def test_missing_duplicate_citations(case):
    active,target,provider,option,parents,step = case
    hopf_leaf = parents[3] if parents[3].rule is ProofRule.GIVEN else parents[3].premises[0]
    for leaf in (parents[0],hopf_leaf):
        link, = [l for l in active.proof_links if l.step == leaf]
        for modified in (replace(active,proof_links=tuple(l for l in active.proof_links if l != link)),
                         replace(active,proof_links=active.proof_links+(link,))):
            assert not expand_cited_direct_sum(target,bridge=modified,proof_target=target)
            assert not verified_direct_sum(step,bridge=modified,proof_target=target)


def test_forged_or_missing_parents(case):
    active,target,provider,option,parents,step = case
    for i,p in enumerate(parents):
        for forged in (ProofStep(p.conclusion,(),ProofRule.GIVEN),replace(p,note='forged')):
            bad = parents[:i]+(forged,)+parents[i+1:]
            assert not find_inference_matches_for_rule(option.rule,bad)
            assert not verified_direct_sum(replace(step,premises=bad),bridge=active,proof_target=target)
        assert not find_inference_matches_for_rule(option.rule,parents[:i]+parents[i+1:])
    assert not verified_direct_sum(replace(step,rule=ProofRule.GIVEN),bridge=active,proof_target=target)
    assert not verified_direct_sum(replace(step,inference_rule=replace(step.inference_rule,description='forged')),
                                   bridge=active,proof_target=target)
