"""Real public proof ancestry and the general cited-image trust contract."""
from dataclasses import replace
from unittest.mock import patch

from phase165_r12_r2_quotient_rules import CyclicStructureStatement, KernelMultipleStatement
from phase165_r52_r9_shared_math import build_shared_typed_bridge
from phase169_r10e2_unpositioned_citation.source_first import screen_independent_sources_for_derived_goal
from phase169_r10e4_ordered_db_prior.db_prior import exact_prior_database_result, verified_db_step
from phase176_r3r43r1_finite_cyclic_subgroup_lift_isolated.rule import (
    RULE_NAME, finite_cyclic_subgroup_lift_inputs, finite_cyclic_subgroup_lift_rule,
)
from phase176_r3r43r1_finite_cyclic_subgroup_lift_isolated.tests.test_finite_cyclic_subgroup_lift import fixture, inferred
from phase176_r3r48_cited_finite_delta_kernel.rule import linked_cited_steps
from phase178_r16_toda513_isolated.source import canonical_513
from phase178_r1_k6_source_first_audit import audit as common
from phase179_r1_source_first_audit import audit as r1
from phase179_r8_signed_multiple_kernel_isolated.rule import RULE_NAME as KERNEL_RULE
from phase179_r8_signed_multiple_kernel_isolated.tests.test_rule import cited_fixture
from phase179_r10_lemma513_hopf_image_isolated.source import canonical_hopf_image, LOCATOR
from homotopy_groups import FiniteCyclicGroup, TodaPrimaryGroup
from proof import ProofRule, ProofStep, Relation, RelationType, apply_inference_match, find_inference_matches_for_rule


def test_generic_cited_hopf_image_and_rejections():
    args = fixture(n=4,i=10,m=16,q=4)
    goal, exact, group, kernel, image = args
    target = Relation(goal.group,FiniteCyclicGroup(goal.order,goal.generator),RelationType.EQUALITY)
    required = finite_cyclic_subgroup_lift_inputs(*args)
    bridge = cited_fixture((image,))
    cited, = linked_cited_steps(bridge,image)
    parents = tuple(inferred(v) for v in required[:-1])+(cited,)
    rule = finite_cyclic_subgroup_lift_rule(*args,bridge=bridge,proof_target=target)
    match, = find_inference_matches_for_rule(rule,parents)
    derived = apply_inference_match(match)
    assert derived.rule is ProofRule.INFERENCE and derived.conclusion == goal and derived.premises == parents
    assert derived.premises[-1].rule is ProofRule.GIVEN
    assert find_inference_matches_for_rule(rule,parents[:-1]+(inferred(image),))
    for index in range(5):
        assert not find_inference_matches_for_rule(rule,parents[:index]+parents[index+1:])
    for index in (0,1,2,3):
        forged = replace(parents[index],rule=ProofRule.GIVEN)
        assert not find_inference_matches_for_rule(rule,parents[:index]+(forged,)+parents[index+1:])
    for forged in (ProofStep(image,(),ProofRule.GIVEN),replace(cited,inference_rule=None),
                   replace(cited,premises=(parents[0],)),replace(cited,note='forged')):
        assert not find_inference_matches_for_rule(rule,parents[:-1]+(forged,))
    for wrong_bridge, wrong_target in ((None,target),(bridge,None),(bridge,goal),
                                       (replace(bridge,proof_links=()),target),
                                       (replace(bridge,proof_links=bridge.proof_links*2),target)):
        other = finite_cyclic_subgroup_lift_rule(*args,bridge=wrong_bridge,proof_target=wrong_target)
        assert not find_inference_matches_for_rule(other,parents)


def test_public_source_is_exact_and_not_a_target_group():
    root = exact_prior_database_result(5,7)
    bridge = build_shared_typed_bridge()
    image = canonical_hopf_image()
    matching = tuple(a for a in bridge.registry._assertions.values() if type(a.content) is Relation and a.content == image)
    assert len(matching) == 1
    reference = bridge.registry.reference(matching[0].reference_id)
    assert reference.locator == LOCATOR and reference.publication_position == 10200
    screened = screen_independent_sources_for_derived_goal(bridge,goal=root)
    step, = linked_cited_steps(screened,image)
    assert step.rule is ProofRule.GIVEN and not step.premises
    assert not linked_cited_steps(screened,root)
    # The explicitly supplied source tuple remains unchanged by default wiring.
    empty = build_shared_typed_bridge(sources=())
    assert not linked_cited_steps(empty,image)
    print('PHASE179_R11_PUBLIC_SOURCE_COUNT=1')


def test_actual_verified_public_root_ancestry():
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
        data = r1.observe(5,7)
    assert len(captures) == 1
    active,result = captures[0]
    root,bridge = active['goal'],active['bridge']
    assert result.target == TodaPrimaryGroup(12,5)
    assert result.conclusion == root == exact_prior_database_result(5,7)
    assert data['status'] == 'complete' and data['web_key'] == 'generic-complete-proof'
    assert data['trust_verified'] is True and data['open_goal_count'] == data['target_given_count'] == 0
    assert data['model_citation_count'] > 0
    root_step, = [s for s in result.proven_steps if s.conclusion == root]
    assert root_step.rule is ProofRule.INFERENCE
    seen, ancestry = set(), []

    def visit(step):
        if id(step) in seen:
            return
        seen.add(id(step))
        ancestry.append(step)
        for parent in step.premises:
            visit(parent)

    visit(root_step)
    lift_goal = CyclicStructureStatement(root.lhs,root.rhs.generator,root.rhs.order)
    lift, = [s for s in ancestry if s.conclusion == lift_goal and s.rule is ProofRule.INFERENCE
             and s.inference_rule.name == RULE_NAME]
    assert len(lift.premises) == 5
    assert all(lift.premises[i].rule is ProofRule.INFERENCE for i in (0,1,3))
    assert verified_db_step(lift.premises[2],proof_target=root,bridge=bridge)
    image = canonical_hopf_image()
    cited, = linked_cited_steps(bridge,image)
    assert lift.premises[4] == cited and cited.rule is ProofRule.GIVEN
    assert cited.inference_rule.literature_reference.locator == LOCATOR
    signed = canonical_513()[0]
    kernel = KernelMultipleStatement(signed.map,signed.map.source_group,signed.element,4)
    kstep = lift.premises[3]
    assert kstep.conclusion == kernel and kstep.inference_rule.name == KERNEL_RULE
    assert len(kstep.premises) == 3
    assert all(verified_db_step(p,proof_target=root,bridge=bridge) for p in kstep.premises[:2])
    assert linked_cited_steps(bridge,signed) == (kstep.premises[2],)
    for step in (lift,kstep):
        match, = find_inference_matches_for_rule(step.inference_rule,step.premises)
        assert apply_inference_match(match).conclusion == step.conclusion
    assert any(call['goal'] == common.statement(lift_goal) and any(o['rule']==RULE_NAME for o in call['options'])
               for call in data['provider_calls'])
    assert any(LOCATOR in line for line in data['rendered_lines'])
    for key in ('status','web_key','trust_verified','open_goal_count','target_given_count','proven_step_count','model_citation_count'):
        print('PHASE179_R11_'+key.upper()+'='+str(data[key]))
    print('PHASE179_R11_LIFT_ROOT_ANCESTRY=VERIFIED')
    print('PHASE179_R11_R8_KERNEL_ROOT_ANCESTRY=VERIFIED')
    print('PHASE179_R11_HOPF_IMAGE_GIVEN=VERIFIED')
    for line in data['rendered_lines']:
        print('PHASE179_R11_WEB_LINE='+line)
