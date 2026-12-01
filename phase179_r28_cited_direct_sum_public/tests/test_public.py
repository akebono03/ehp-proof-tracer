"""Actual public proof, historical priority, and rejection of forged evidence."""
from dataclasses import replace
from unittest.mock import patch

import pytest

from phase165_r3_recursive_search import _typed_reference_steps
from phase165_r52_r9_shared_math import shared_expansion_provider
from phase169_r10e4_ordered_db_prior.db_prior import exact_prior_database_result, verified_db_step
from phase178_r1_k6_source_first_audit.audit import statement
from phase179_r1_source_first_audit import audit as r1
from phase179_r16_cited_short_exact_nonzero_isolated.rule import unique_cited
from phase179_r17_cited_short_exact_nonzero_public.tests.test_public import capture_public_result
from phase179_r24_finite_cyclic_full_order_public.tests.test_public import verify_n7_public
from phase179_r27_cited_direct_sum_isolated.rule import RULE_NAME, SOURCE, verified_direct_sum
from phase179_r28_cited_direct_sum_public.historical import without_r28_public_connection
from phase179_r28_cited_direct_sum_public.provider import public_direct_sum_options
from proof import ProofRule, ProofStep, apply_inference_match, find_inference_matches_for_rule


def capture(n,k):
    with patch.object(r1,'TARGETS',((4,3),(7,7),(8,7),(9,7))):
        return capture_public_result(n,k)


def signature(options):
    return tuple((o.rule.name,o.subgoals) for o in options)


def verify_n8_public(row,context,result):
    active,target=context['bridge'],context['goal']
    assert target==exact_prior_database_result(8,7)==result.conclusion
    assert result.target==target.lhs
    assert row['status']=='complete' and row['web_key']=='generic-complete-proof'
    assert row['trust_verified'] and row['open_goal_count']==row['target_given_count']==0
    assert not result.open_goals and row['model_citation_count']>0
    root,=[s for s in result.proven_steps if s.conclusion==target]
    assert root.rule is ProofRule.INFERENCE and root.inference_rule.name==RULE_NAME
    assert verified_direct_sum(root,bridge=active,proof_target=target)
    source,lower,diagonal,hopf=root.premises
    assert source==unique_cited(active,SOURCE)
    assert source.inference_rule.literature_reference.locator=='Proposition 4.4'
    assert lower.conclusion==exact_prior_database_result(7,7)
    assert diagonal.conclusion==exact_prior_database_result(15,0)
    assert all(verified_db_step(p,bridge=active,proof_target=target) for p in (lower,diagonal))
    assert hopf==unique_cited(active,hopf.conclusion)
    assert hopf.inference_rule.literature_reference.locator=='Lemma 5.14'
    assert not _typed_reference_steps(active,target)
    assert all(p.rule is ProofRule.GIVEN and not p.premises for p in root.premises)
    assert all(any(s is p for s in result.proven_steps) for p in root.premises)
    assert any(c['goal']==statement(target) and any(o['rule']==RULE_NAME for o in c['options'])
               for c in row['provider_calls'])
    match,=find_inference_matches_for_rule(root.inference_rule,root.premises)
    assert apply_inference_match(match).conclusion==target
    return root


@pytest.fixture(scope='module')
def actual():
    row,context,result=capture(8,7)
    root=verify_n8_public(row,context,result)
    return row,context,result,root


def test_public_actual_ancestry(actual):
    row,context,result,root=actual
    assert len(root.premises)==4
    print('PHASE179_R28_N8_ROOT_ANCESTRY=VERIFIED')


def test_append_only_and_historical(actual):
    row,context,result,root=actual
    active,target=context['bridge'],context['goal']
    current=shared_expansion_provider(active,proof_target=target)
    with without_r28_public_connection():
        previous=shared_expansion_provider(active,proof_target=target)
        old,_,old_result=capture(8,7)
    assert old['status'] in ('partial','search_failed')
    assert old['web_key']=='generic-partial-proof' and not old['trust_verified']
    assert old_result.conclusion is None and old['target_given_count']==0
    added=public_direct_sum_options(target,bridge=active,proof_target=target)
    assert len(added)==1 and added[0].rule.name==RULE_NAME
    assert signature(current(target))==signature(previous(target))+signature(added)
    for parent in root.premises:
        assert signature(current(parent.conclusion))==signature(previous(parent.conclusion))
    assert not public_direct_sum_options(target,bridge=active,proof_target=None)


def test_citations_and_forged_parents(actual):
    row,context,result,root=actual
    active,target=context['bridge'],context['goal']
    for leaf in (root.premises[0],root.premises[3]):
        link,=[l for l in active.proof_links if l.step==leaf]
        for changed in (replace(active,proof_links=tuple(l for l in active.proof_links if l!=link)),
                        replace(active,proof_links=active.proof_links+(link,))):
            provider=shared_expansion_provider(changed,proof_target=target)
            assert not any(o.rule.name==RULE_NAME for o in provider(target))
            assert not verified_direct_sum(root,bridge=changed,proof_target=target)
    for i,p in enumerate(root.premises):
        bad=ProofStep(p.conclusion,(),ProofRule.GIVEN)
        parents=root.premises[:i]+(bad,)+root.premises[i+1:]
        assert not find_inference_matches_for_rule(root.inference_rule,parents)
        assert not verified_direct_sum(replace(root,premises=parents),bridge=active,proof_target=target)


def test_existing_n4_and_n7_preserved():
    row,context,result=capture(4,3)
    with without_r28_public_connection():
        old,_,old_result=capture(4,3)
    assert row['status']==old['status']=='complete' and row['trust_verified'] and old['trust_verified']
    assert result.conclusion==old_result.conclusion
    root,=[s for s in result.proven_steps if s.conclusion==result.conclusion]
    old_root,=[s for s in old_result.proven_steps if s.conclusion==old_result.conclusion]
    assert root.inference_rule.name==old_root.inference_rule.name
    row,context,result=capture(7,7)
    counts=verify_n7_public(row,context,result)
    assert counts['root_ancestry_count']==11
