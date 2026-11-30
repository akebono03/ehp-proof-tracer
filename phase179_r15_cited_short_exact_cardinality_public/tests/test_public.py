"""Public source, checked candidates, and actual accepted search ancestry."""
from dataclasses import replace
from unittest.mock import patch

from phase165_r3_recursive_search import _typed_reference_steps
from phase165_r52_r9_shared_math import build_shared_typed_bridge, shared_expansion_provider
from phase169_r10e2_unpositioned_citation.source_first import screen_independent_sources_for_derived_goal
from phase169_r10e4_ordered_db_prior.db_prior import exact_prior_database_result, verified_db_step
from phase171_r2j_r4_r6_middle_cardinality.source import FiniteGroupCardinality
from phase176_r3r48_cited_finite_delta_kernel.rule import linked_cited_steps
from phase179_r13_lemma514_public_source.tests.test_public import link_signature
from phase179_r14_cited_short_exact_cardinality_isolated.rule import RULE_NAME
from phase179_r14_cited_short_exact_cardinality_isolated.source import ASSERTION_IDS, LOCATOR, canonical_514
from phase179_r14_cited_short_exact_cardinality_isolated.tests.test_source_and_rule import case
from phase179_r15_cited_short_exact_cardinality_public.historical import without_514_public_connection
from proof import ProofRule, ProofStep, apply_inference_match, find_inference_matches_for_rule
from unified_statement_registry import AssertionOrigin, ReferenceKind


def test_exactly_two_cited_sequences_appended():
    with without_514_public_connection():
        before = build_shared_typed_bridge()
    after = build_shared_typed_bridge()
    old_a,new_a = before.registry._assertions,after.registry._assertions
    old_r,new_r = before.registry._references,after.registry._references
    added = set(new_a)-set(old_a)
    refs = set(new_r)-set(old_r)
    assert len(added)==2 and len(refs)==1
    assert tuple(k for k in new_a if k not in added)==tuple(old_a)
    assert tuple(k for k in new_r if k not in refs)==tuple(old_r)
    assert all(new_a[k]==v for k,v in old_a.items())
    assert all(new_r[k]==v for k,v in old_r.items())
    assert after.records==before.records
    assert tuple(link_signature(l) for l in after.proof_links if l.assertion_id not in added)==tuple(link_signature(l) for l in before.proof_links)
    ref_id, = refs
    ref = after.registry.reference(ref_id)
    assert ref_id.endswith(':toda:(5.14)')
    assert ref.locator==LOCATOR and ref.publication_position==10300 and ref.kind is ReferenceKind.EQUATION
    for suffix,seq in zip(ASSERTION_IDS,canonical_514()):
        key, = [k for k in added if k.endswith(':'+suffix)]
        assertion = after.registry.assertion(key)
        assert assertion.content==seq and assertion.origin is AssertionOrigin.FIXED_STATEMENT
        assert assertion.reference_id==ref_id
        step, = linked_cited_steps(after,seq)
        assert step.rule is ProofRule.GIVEN and not step.premises
        assert step.inference_rule.literature_reference.locator==LOCATOR
    assert sum(l.assertion_id in added for l in after.proof_links)==2
    for index,seq in enumerate(canonical_514()):
        target=exact_prior_database_result(6+index,7)
        active=screen_independent_sources_for_derived_goal(after,goal=target)
        assert not _typed_reference_steps(active,target)
        assert not _typed_reference_steps(active,FiniteGroupCardinality(seq.middle_group,4 if index==0 else 8))
        assert len(linked_cited_steps(active,seq))==1
    empty=build_shared_typed_bridge(sources=())
    assert all(not linked_cited_steps(empty,seq) for seq in canonical_514())
    print('PHASE179_R15_PUBLIC_SEQUENCE_GIVEN_COUNT=2')
    print('PHASE179_R15_PUBLICATION_POSITION=10300')


def test_public_provider_preserves_premises_and_rejects_forgery():
    public=build_shared_typed_bridge()
    for index in (0,1):
        active,target,goal,parents=case(public,index)
        provider=shared_expansion_provider(active,proof_target=target)
        candidates=tuple(o for o in provider(goal) if o.rule.name==RULE_NAME)
        option, = candidates
        assert option.subgoals==tuple(p.conclusion for p in parents)
        match, = find_inference_matches_for_rule(option.rule,parents)
        derived=apply_inference_match(match)
        assert derived.rule is ProofRule.INFERENCE and derived.conclusion==goal
        for i in range(3):
            forged=ProofStep(parents[i].conclusion,(),ProofRule.GIVEN)
            assert not find_inference_matches_for_rule(option.rule,parents[:i]+(forged,)+parents[i+1:])
            assert not find_inference_matches_for_rule(option.rule,parents[:i]+parents[i+1:])
        seq=parents[1].conclusion
        links=tuple(l for l in active.proof_links if l.step is not None and l.step.conclusion==seq)
        assert len(links)==1
        for modified in (replace(active,proof_links=tuple(l for l in active.proof_links if l not in links)),
                         replace(active,proof_links=active.proof_links+links)):
            other=shared_expansion_provider(modified,proof_target=target)
            assert not any(o.rule.name==RULE_NAME for o in other(goal))
        assert not any(o.rule.name==RULE_NAME for o in provider(replace(goal,order=goal.order+1)))
    target=exact_prior_database_result(6,7)
    active=screen_independent_sources_for_derived_goal(public,goal=target)
    provider=shared_expansion_provider(active,proof_target=target)
    assert not any(o.rule.name==RULE_NAME for o in provider(FiniteGroupCardinality(canonical_514()[1].middle_group,8)))


def test_actual_public_search_cardinality_ancestry():
    import phase165_r52_r9_shared_math as shared
    import phase165_r52_r2_search_adapter as adapter
    from phase178_r1_k6_source_first_audit.audit import statement
    from phase179_r1_source_first_audit.audit import observe

    captures=[]

    def capture(real):
        def call(*args,**kwargs):
            result=real(*args,**kwargs)
            if (kwargs.get('n'),kwargs.get('k'))==(6,7):
                captures.append((dict(kwargs),result))
            return result
        return call

    with patch.object(shared,'search_registered_partial_proof',capture(shared.search_registered_partial_proof)), \
         patch.object(adapter,'search_registered_partial_proof',capture(adapter.search_registered_partial_proof)):
        data=observe(6,7)
    assert len(captures)==1
    context,result=captures[0]
    target,active=context['goal'],context['bridge']
    seq=canonical_514()[0]
    goal=FiniteGroupCardinality(seq.middle_group,4)
    assert target==exact_prior_database_result(6,7) and result.target==seq.middle_group
    step, = [s for s in result.proven_steps if s.conclusion==goal]
    assert step.rule is ProofRule.INFERENCE and step.inference_rule.name==RULE_NAME
    assert len(step.premises)==3
    left,cited,right=step.premises
    assert left.conclusion==exact_prior_database_result(5,7)
    assert right.conclusion==exact_prior_database_result(11,2)
    assert linked_cited_steps(active,seq)==(cited,) and cited.rule is ProofRule.GIVEN
    assert cited.inference_rule.literature_reference.locator==LOCATOR
    for parent in (left,right):
        assert verified_db_step(parent,proof_target=target,bridge=active) or linked_cited_steps(active,parent.conclusion)==(parent,)
    assert all(any(p is accepted for accepted in result.proven_steps) for p in step.premises)
    match, = find_inference_matches_for_rule(step.inference_rule,step.premises)
    assert apply_inference_match(match).conclusion==goal
    assert not _typed_reference_steps(active,goal) and not _typed_reference_steps(active,target)
    assert data['target_given_count']==0 and goal not in result.open_goals
    assert any(c['goal']==statement(goal) and any(o['rule']==RULE_NAME for o in c['options']) for c in data['provider_calls'])
    # Do not assert an unmeasured frontier shape or force an incomplete proof.
    if data['status']=='complete':
        assert data['trust_verified'] and data['web_key']=='generic-complete-proof'
    else:
        assert data['status']=='partial' and data['open_goal_count']>0
        assert not data['trust_verified'] and data['web_key']=='generic-partial-proof'
    print('PHASE179_R15_CARDINALITY_ANCESTRY=VERIFIED')
    print('PHASE179_R15_CARDINALITY_N6=4')
    print('PHASE179_R15_CARDINALITY_GIVEN_COUNT=0')
    print('PHASE179_R15_TARGET_GROUP_GIVEN_COUNT=0')
    print('PHASE179_R15_END_GROUP_DB_COUNT='+str(sum(verified_db_step(p,proof_target=target,bridge=active) for p in (left,right))))
    print('PHASE179_R15_NEXT_OPEN_GOALS='+repr(tuple(result.open_goals)))
