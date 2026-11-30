"""Public candidate discovery and actual partial search kernel ancestry."""
from dataclasses import replace
from unittest.mock import patch

import pytest

from expression import MapApplication, Multiple
from homotopy_groups import TodaPrimaryGroup
from map_facts import EHP_H_MAP
from phase165_r12_r2_quotient_rules import KernelMultipleStatement
from phase165_r52_r9_shared_math import build_shared_typed_bridge, shared_expansion_provider
from phase169_r10e2_unpositioned_citation.source_first import screen_independent_sources_for_derived_goal
from phase169_r10e4_ordered_db_prior.db_prior import admitted_prior_group_step, exact_prior_database_result, verified_db_step
from phase176_r3r48_cited_finite_delta_kernel.rule import linked_cited_steps
from phase178_r16_toda513_isolated.source import canonical_513
from phase178_r1_k6_source_first_audit import audit as common
from phase179_r1_source_first_audit import audit as r1
from phase179_r8_signed_multiple_kernel_isolated.rule import RULE_NAME, expand_signed_multiple_kernel
from phase179_r8_signed_multiple_kernel_isolated.tests.test_rule import cited_fixture, fixture, target_for
from phase179_r9_signed_multiple_kernel_public.provider import expand_public_signed_multiple_kernel
from phase179_r11_lemma513_public_completion.tests.historical import without_lemma513_public_source
from proof import ProofRule, ProofStep, Relation, RelationType, apply_inference_match, find_inference_matches_for_rule


@pytest.mark.parametrize('M,N,t,n,q', [(8,8,2,4,10),(8,16,4,5,12),(16,8,6,6,14),(8,4,-2,7,16)])
def test_generic_public_discovery(M,N,t,n,q):
    goal,a,b,signed = values = fixture(M,N,t,n,q)
    bridge = cited_fixture(values[1:])
    target = target_for(values)
    option, = expand_public_signed_multiple_kernel(goal, proof_target=target, bridge=bridge)
    assert option.rule.name == RULE_NAME and option.subgoals == values[1:]
    assert all(not isinstance(x, ProofStep) for x in option.subgoals)
    parents = tuple(link.step for link in bridge.proof_links)
    match, = find_inference_matches_for_rule(option.rule, parents)
    assert apply_inference_match(match).conclusion == goal
    for claims in ((a,b),(a,signed),(b,signed),(a,b,signed,signed)):
        reduced = cited_fixture(claims)
        assert not expand_public_signed_multiple_kernel(goal, proof_target=target, bridge=reduced)
    for wrong_target in (None,a,b):
        assert not expand_public_signed_multiple_kernel(goal, proof_target=wrong_target, bridge=bridge)
    assert not expand_public_signed_multiple_kernel(replace(goal,multiple=goal.multiple+1), proof_target=target, bridge=bridge)
    assert not expand_public_signed_multiple_kernel(a, proof_target=target, bridge=bridge)


@pytest.fixture(scope='module')
def actual():
    target = exact_prior_database_result(5,7)
    bridge = screen_independent_sources_for_derived_goal(build_shared_typed_bridge(),goal=target)
    signed = canonical_513()[0]
    a = admitted_prior_group_step(signed.map.source_group,proof_target=target,bridge=bridge)
    b = admitted_prior_group_step(signed.map.target_group,proof_target=target,bridge=bridge)
    assert all(p is not None and verified_db_step(p,proof_target=target,bridge=bridge) for p in (a,b))
    cited, = linked_cited_steps(bridge,signed)
    goal = KernelMultipleStatement(signed.map,signed.map.source_group,signed.element,4)
    return target,bridge,goal,(a,b,cited)


def test_public_provider_reuses_r8_and_preserves_existing_order(actual, monkeypatch):
    from phase179_r9_signed_multiple_kernel_public import provider as r9
    target,bridge,goal,parents = actual
    before = tuple(bridge.proof_links), tuple(bridge.registry._assertions.items())
    public = shared_expansion_provider(bridge,proof_target=target)
    current = public(goal)
    option, = [o for o in current if o.rule.name == RULE_NAME]
    assert option.subgoals == tuple(p.conclusion for p in parents)
    isolated, = expand_signed_multiple_kernel(goal,*option.subgoals,proof_target=target,bridge=bridge)
    assert isolated.subgoals == option.subgoals and isolated.rule.description == option.rule.description
    with monkeypatch.context() as m:
        m.setattr(r9,'expand_public_signed_multiple_kernel',lambda *args,**kwargs: ())
        baseline = public(goal)
    assert not baseline  # R7 recorded zero candidates for this exact frontier.
    assert [(o.rule.name,o.subgoals) for o in current if o.rule.name != RULE_NAME] == [(o.rule.name,o.subgoals) for o in baseline]
    reduced = replace(bridge,proof_links=tuple(l for l in bridge.proof_links if l.step != parents[2]))
    assert not any(o.rule.name == RULE_NAME for o in shared_expansion_provider(reduced,proof_target=target)(goal))
    assert before == (tuple(bridge.proof_links),tuple(bridge.registry._assertions.items()))


def test_actual_public_search_proves_kernel_only():
    import phase165_r52_r9_shared_math as shared
    import phase165_r52_r2_search_adapter as adapter
    captures = []

    def capture(real):
        def call(*args, **kwargs):
            result = real(*args, **kwargs)
            if (kwargs.get('n'),kwargs.get('k')) == (5,7):
                captures.append((dict(kwargs),result))
            return result
        return call

    with patch.object(shared,'search_registered_partial_proof',capture(shared.search_registered_partial_proof)), \
         patch.object(adapter,'search_registered_partial_proof',capture(adapter.search_registered_partial_proof)):
        with without_lemma513_public_source():
            data = r1.observe(5,7)
    assert len(captures) == 1
    active,result = captures[0]
    target,bridge = active['goal'],active['bridge']
    signed = canonical_513()[0]
    kernel = KernelMultipleStatement(signed.map,signed.map.source_group,signed.element,4)
    assert result.target == TodaPrimaryGroup(12,5)
    assert data['status'] == 'partial' and data['web_key'] == 'generic-partial-proof'
    assert data['target_given_count'] == 0 and data['trust_verified'] is False
    assert kernel not in result.open_goals
    steps = tuple(s for s in result.proven_steps if s.conclusion == kernel)
    assert len(steps) == 1
    step, = steps
    assert step.rule is ProofRule.INFERENCE and step.inference_rule.name == RULE_NAME
    a,b,cited = step.premises
    assert all(verified_db_step(p,proof_target=target,bridge=bridge) for p in (a,b))
    assert a.conclusion.lhs == signed.map.source_group and b.conclusion.lhs == signed.map.target_group
    assert a.conclusion.rhs.order == b.conclusion.rhs.order == 8
    assert cited.rule is ProofRule.GIVEN and linked_cited_steps(bridge,signed) == (cited,)
    match, = find_inference_matches_for_rule(step.inference_rule,step.premises)
    assert apply_inference_match(match).conclusion == kernel
    assert any(call['goal'] == common.statement(kernel) and any(o['rule'] == RULE_NAME for o in call['options'])
               for call in data['provider_calls'])
    image = Relation(MapApplication(EHP_H_MAP,target.rhs.generator),Multiple(4,signed.element),RelationType.EQUALITY)
    assert image in result.open_goals
    assert not linked_cited_steps(bridge,image)
    assert not any(s.conclusion == target for s in result.proven_steps)
    print('PHASE179_R9_STATUS=partial')
    print('PHASE179_R9_WEB_KEY=generic-partial-proof')
    print('PHASE179_R9_OPEN_GOAL_COUNT='+str(len(result.open_goals)))
    print('PHASE179_R9_TARGET_GIVEN_COUNT=0')
    print('PHASE179_R9_PUBLIC_KERNEL=VERIFIED')
    print('PHASE179_R9_KERNEL_MULTIPLE=4')
    print('PHASE179_R9_VERIFIED_PRIORS=2')
    print('PHASE179_R9_CITED_SIGNED_IMAGE=VERIFIED')
    print('PHASE179_R9_HOPF_IMAGE=OPEN')
    for line in data['rendered_lines']:
        print('PHASE179_R9_WEB_LINE='+line)
