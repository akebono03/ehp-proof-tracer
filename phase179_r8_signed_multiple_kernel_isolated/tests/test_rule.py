"""Arithmetic, typed and provenance guards, and real independent premises."""
from dataclasses import replace
from math import gcd

import pytest

from expression import Composition, GeneratorSymbol, HomotopyElement, Multiple, ScalarSymbol
from homotopy_groups import FiniteCyclicGroup, TodaDeltaMap, TodaPrimaryGroup, TodaPrimaryGroupZeroStatement
from phase163_r4_registry_bridge import RegistryBridgeResult
from phase165_r12_r2_quotient_rules import CyclicStructureStatement, KernelMultipleStatement
from phase165_r12_r5_structure_bridge import finite_cyclic_structure_as_relation_inference_rule
from phase165_r14_r6_generic_iso import GeneratorImage
from phase165_r52_r9_shared_math import build_shared_typed_bridge, shared_expansion_provider
from phase169_r10e2_unpositioned_citation.source_first import screen_independent_sources_for_derived_goal
from phase169_r10e4_ordered_db_prior.db_prior import admitted_prior_group_step, exact_prior_database_result, verified_db_step
from phase176_r3r48_cited_finite_delta_kernel.rule import conditional_inputs as old_inputs, linked_cited_steps
from phase178_r16_toda513_isolated.source import canonical_513
from phase179_r8_signed_multiple_kernel_isolated.rule import (
    RULE_NAME, conditional_inputs, expand_signed_multiple_kernel, signed_multiple_kernel_rule,
)
from proof import (
    InferenceRule, LiteratureReference, ProofRule, ProofStep, Relation, RelationType,
    apply_inference_match, find_inference_matches_for_rule,
)
from toda_rules import TodaDeltaImageUpToSignStatement
from unified_statement_registry import (
    AssertionEntry, AssertionKind, AssertionOrigin, LiteratureEntry, ProofStepLink,
    ReferenceKind, UnifiedStatementRegistry,
)


def fixture(M=8, N=8, t=2, n=4, q=10):
    """Synthetic typed H-Delta window; no production source or group result."""
    A, B = TodaPrimaryGroup(q+2, 2*n+1), TodaPrimaryGroup(q,n)
    a = HomotopyElement('a', 2*n+1, q+2, 2*n+1, GeneratorSymbol('a',2*n+1))
    b = HomotopyElement('b', n, q,n, GeneratorSymbol('b',n))
    delta = TodaDeltaMap(A,B)
    return (KernelMultipleStatement(delta,A,a,N//gcd(N,t)),
            Relation(A,FiniteCyclicGroup(M,a),RelationType.EQUALITY),
            Relation(B,FiniteCyclicGroup(N,b),RelationType.EQUALITY),
            TodaDeltaImageUpToSignStatement(delta,a,Multiple(t,b)))


def cited_fixture(values):
    """Test-only fixed-source registry using the existing bridge contract."""
    registry = UnifiedStatementRegistry()
    links = []
    for i,value in enumerate(values):
        key = 'synthetic:'+str(i)
        registry.add_reference(LiteratureEntry(key,ReferenceKind.EQUATION,key,publication_position=i+1))
        registry.add_assertion(AssertionEntry(key,key,AssertionKind.STATEMENT,value,origin=AssertionOrigin.FIXED_STATEMENT))
        step = ProofStep(value,(),ProofRule.GIVEN,inference_rule=InferenceRule(
            'synthetic only',literature_reference=LiteratureReference(label=key,locator=key)))
        links.append(ProofStepLink(key,step=step))
    return RegistryBridgeResult(registry,(),tuple(links))


def target_for(values):
    group = values[2].lhs
    return TodaPrimaryGroupZeroStatement(TodaPrimaryGroup(group.group_dimension+2,group.sphere_dimension+1))


@pytest.mark.parametrize('M,N,t,n,q',[
    (8,8,2,4,10), (8,16,4,5,12), (16,8,6,6,14),
    (8,4,-2,7,16), (8,4,3,4,10), (4,8,2,4,10),
    (8,4,8,4,10), (12,18,6,5,12), (4,1,2,4,10),
])
def test_generic_kernel_and_replay(M,N,t,n,q):
    values = fixture(M,N,t,n,q)
    goal = values[0]
    d = N//gcd(N,t)
    assert [x for x in range(M) if (x*t)%N == 0] == list(range(0,M,d))
    assert conditional_inputs(*values) == values[1:]
    assert old_inputs(*values) is None
    bridge = cited_fixture(values[1:])
    parents = tuple(link.step for link in bridge.proof_links)
    option, = expand_signed_multiple_kernel(*values,bridge=bridge,proof_target=target_for(values))
    assert option.rule.name == RULE_NAME and option.subgoals == values[1:]
    assert all(not isinstance(g,ProofStep) for g in option.subgoals)
    match, = find_inference_matches_for_rule(option.rule,parents)
    result = apply_inference_match(match)
    assert result.conclusion == goal and result.rule is ProofRule.INFERENCE and result.premises == parents
    for i in range(3):
        assert not find_inference_matches_for_rule(option.rule,parents[:i]+parents[i+1:])
        fake = ProofStep(parents[i].conclusion,(),ProofRule.GIVEN)
        assert not find_inference_matches_for_rule(option.rule,parents[:i]+(fake,)+parents[i+1:])


def test_typed_and_arithmetic_rejections():
    goal,a,b,s = fixture()
    bad = [
        (replace(goal,multiple=2),a,b,s),
        (replace(goal,domain=b.lhs),a,b,s),
        (replace(goal,source_generator=b.rhs.generator),a,b,s),
        (goal,replace(a,rhs=FiniteCyclicGroup(3,a.rhs.generator)),b,s),
        (goal,replace(a,rhs=FiniteCyclicGroup(True,a.rhs.generator)),b,s),
        (goal,a,replace(b,rhs=FiniteCyclicGroup(0,b.rhs.generator)),s),
        (goal,a,replace(b,rhs=FiniteCyclicGroup(-8,b.rhs.generator)),s),
        (goal,a,replace(b,relation_type=RelationType.ORDER),s),
        (goal,a,b,replace(s,element=b.rhs.generator)),
        (goal,a,b,replace(s,map=TodaDeltaMap(b.lhs,a.lhs))),
        (goal,a,b,replace(s,positive_value=a.rhs.generator)),
        (goal,a,b,replace(s,positive_value=Multiple(2,a.rhs.generator))),
        (goal,a,b,replace(s,positive_value=Multiple(0,b.rhs.generator))),
        (goal,a,b,replace(s,positive_value=Multiple(True,b.rhs.generator))),
        (goal,a,b,replace(s,positive_value=Multiple(ScalarSymbol('t'),b.rhs.generator))),
        (goal,a,b,GeneratorImage(s.map,s.element,s.positive_value)),
    ]
    for values in bad:
        assert conditional_inputs(*values) is None
        assert not expand_signed_multiple_kernel(*values,bridge=cited_fixture((s,)),proof_target=target_for((goal,a,b,s)))
    wrong = replace(b.rhs.generator,source=b.lhs.group_dimension+1)
    assert conditional_inputs(goal,a,replace(b,rhs=FiniteCyclicGroup(8,wrong)),
                              replace(s,positive_value=Multiple(2,wrong))) is None
    malformed = Composition(b.rhs.generator,b.rhs.generator)
    assert conditional_inputs(goal,a,replace(b,rhs=FiniteCyclicGroup(8,malformed)),
                              replace(s,positive_value=Multiple(2,malformed))) is None
    # The old bare-generator representation remains the older rule's scope.
    bare = replace(s,positive_value=b.rhs.generator)
    bare_goal = replace(goal,multiple=8)
    assert old_inputs(bare_goal,a,b,bare) == (a,b,bare)
    assert conditional_inputs(bare_goal,a,b,bare) is None


def test_source_required_and_target_not_a_premise():
    values = fixture()
    target = target_for(values)
    for claims in (values[1:3],values[1:]+(values[3],)):
        bridge = cited_fixture(claims)
        assert not expand_signed_multiple_kernel(*values,bridge=bridge,proof_target=target)
        with pytest.raises(ValueError):
            signed_multiple_kernel_rule(*values,bridge=bridge,proof_target=target)
    bridge = cited_fixture(values[1:])
    for wrong in (None,values[1],values[2]):
        assert not expand_signed_multiple_kernel(*values,bridge=bridge,proof_target=wrong)
    assert not expand_signed_multiple_kernel(*values,bridge=None,proof_target=target)
    option, = expand_signed_multiple_kernel(*values,bridge=bridge,proof_target=target)
    parents = tuple(link.step for link in bridge.proof_links)
    fake = replace(parents[2],rule=ProofRule.INFERENCE)
    assert not find_inference_matches_for_rule(option.rule,parents[:2]+(fake,))
    # A presentation not linked in the screened context cannot be accepted as a GIVEN.
    signed_only = cited_fixture((values[3],))
    option, = expand_signed_multiple_kernel(*values,bridge=signed_only,proof_target=target)
    assert not find_inference_matches_for_rule(option.rule,parents[:2]+(signed_only.proof_links[0].step,))


def test_inferred_presentation_immediate_replay():
    values = fixture()
    _,a,b,s = values
    structure = CyclicStructureStatement(a.lhs,a.rhs.generator,a.rhs.order)
    bridge = cited_fixture((structure,b,s))
    source,codomain,signed = tuple(link.step for link in bridge.proof_links)
    match, = find_inference_matches_for_rule(finite_cyclic_structure_as_relation_inference_rule(),(source,))
    domain = apply_inference_match(match)
    assert domain.conclusion == a and domain.rule is ProofRule.INFERENCE
    option, = expand_signed_multiple_kernel(*values,bridge=bridge,proof_target=target_for(values))
    parents = (domain,codomain,signed)
    match, = find_inference_matches_for_rule(option.rule,parents)
    assert apply_inference_match(match).conclusion == values[0]
    for forged in (replace(domain,premises=()),replace(domain,premises=(codomain,))):
        assert not find_inference_matches_for_rule(option.rule,(forged,codomain,signed))


@pytest.fixture(scope='module')
def actual():
    root = exact_prior_database_result(5,7)
    bridge = screen_independent_sources_for_derived_goal(build_shared_typed_bridge(),goal=root)
    signed = canonical_513()[0]
    a = admitted_prior_group_step(signed.map.source_group,proof_target=root,bridge=bridge)
    b = admitted_prior_group_step(signed.map.target_group,proof_target=root,bridge=bridge)
    assert all(p is not None and verified_db_step(p,proof_target=root,bridge=bridge) for p in (a,b))
    cited, = linked_cited_steps(bridge,signed)
    goal = KernelMultipleStatement(signed.map,signed.map.source_group,signed.element,4)
    assert a.conclusion.rhs.generator == signed.element
    assert b.conclusion.rhs.generator == signed.positive_value.expression
    return root,bridge,goal,(a,b,cited)


def test_actual_isolated_proof_and_no_public_connection(actual, monkeypatch):
    from phase179_r9_signed_multiple_kernel_public import provider as r9
    root,bridge,goal,parents = actual
    before = (tuple(bridge.proof_links),tuple(bridge.registry._assertions.items()))
    values = tuple(p.conclusion for p in parents)
    option, = expand_signed_multiple_kernel(goal,*values,proof_target=root,bridge=bridge)
    assert option.subgoals == values
    match, = find_inference_matches_for_rule(option.rule,parents)
    result = apply_inference_match(match)
    assert result.conclusion == goal and result.rule is ProofRule.INFERENCE and result.premises == parents
    assert result.inference_rule.name == RULE_NAME
    assert all(p.rule is ProofRule.GIVEN for p in parents)
    for i in range(3):
        fake = ProofStep(parents[i].conclusion,(),ProofRule.GIVEN)
        assert not find_inference_matches_for_rule(option.rule,parents[:i]+(fake,)+parents[i+1:])
    reduced = replace(bridge,proof_links=tuple(l for l in bridge.proof_links if l.step != parents[2]))
    assert not expand_signed_multiple_kernel(goal,*values,proof_target=root,bridge=reduced)
    # Replay the isolated R8 boundary without changing live provider behavior.
    with monkeypatch.context() as m:
        m.setattr(r9, 'expand_public_signed_multiple_kernel', lambda *args, **kwargs: ())
        assert not shared_expansion_provider(bridge,proof_target=root)(goal)
    assert before == (tuple(bridge.proof_links),tuple(bridge.registry._assertions.items()))
    print('PHASE179_R8_ISOLATED_KERNEL=VERIFIED')
    print('PHASE179_R8_KERNEL_MULTIPLE=4')
    print('PHASE179_R8_KERNEL_ORDER=2')
    print('PHASE179_R8_VERIFIED_PRIORS=2')
    print('PHASE179_R8_CITED_SIGNED_IMAGE=VERIFIED')
    print('PHASE179_R8_PUBLIC_KERNEL_CANDIDATE_COUNT=0')
