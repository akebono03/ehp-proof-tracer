"""Repository-backed literal registration and isolated proof-matcher verification."""
from dataclasses import replace

import pytest

from homotopy_groups import FiniteCyclicGroup, TodaPrimaryGroup
from phase163_r4_registry_bridge import RegistryBridgeResult
from phase165_r3_recursive_search import _typed_reference_steps, reconstruct_registered_goal
from phase165_r52_r9_shared_math import build_shared_typed_bridge
from phase165_r52_r16_web_citation_gate import screen_shared_proof_context
from phase169_r10e2_unpositioned_citation.source_first import screen_independent_sources_for_derived_goal
from phase169_r10e4_ordered_db_prior.db_prior import (
    admitted_prior_group_step, exact_prior_database_result, verified_db_step,
)
from phase171_r2j_r4_r5_short_exact_sequence.source import EHPShortExactSequence
from phase171_r2j_r4_r6_middle_cardinality.source import (
    FiniteGroupCardinality, finite_cardinality_from_short_exact_rule,
)
from phase176_r3r48_cited_finite_delta_kernel.rule import linked_cited_steps
from phase179_r14_cited_short_exact_cardinality_isolated.rule import (
    RULE_NAME, cited_short_exact_cardinality_rule, conditional_inputs,
    expand_cited_short_exact_cardinality,
)
from phase179_r14_cited_short_exact_cardinality_isolated.source import (
    ASSERTION_IDS, CHAPTER, LOCATOR, ROOT, build_cited_514_source, canonical_514,
)
from phase179_r14_cited_short_exact_cardinality_isolated.source_contract import REFERENCE_ID
from proof import ProofRule, ProofStep, apply_inference_match, find_inference_matches_for_rule
from unified_statement_registry import (
    AssertionEntry, AssertionKind, AssertionOrigin, LiteratureEntry, ReferenceKind,
    UnifiedStatementRegistry,
)


@pytest.fixture
def isolated():
    return build_cited_514_source()


def case(bridge,index):
    seq = canonical_514()[index]
    n = seq.middle_group.sphere_dimension
    target = exact_prior_database_result(n,7)
    assert target.lhs == seq.middle_group and type(target.rhs) is FiniteCyclicGroup
    screened = screen_independent_sources_for_derived_goal(bridge,goal=target)
    a = admitted_prior_group_step(seq.source_group,proof_target=target,bridge=screened)
    c = admitted_prior_group_step(seq.target_group,proof_target=target,bridge=screened)
    assert a is not None and c is not None
    step, = linked_cited_steps(screened,seq)
    goal = FiniteGroupCardinality(seq.middle_group, 4 if index == 0 else 8)
    return screened,target,goal,(a,step,c)


def test_literal_sequences_and_source_identity(isolated):
    expected = (((12,5),(13,6),(13,11)),((13,6),(14,7),(14,13)))
    assert len(isolated.registry._references) == 1
    assert len(isolated.registry._assertions) == len(isolated.proof_links) == 2
    ref = isolated.registry.reference(REFERENCE_ID)
    assert ref.locator == LOCATOR and ref.publication_position == 10300
    assert ref.kind is ReferenceKind.EQUATION
    for key,seq,coordinates,link in zip(ASSERTION_IDS,canonical_514(),expected,isolated.proof_links):
        assert type(seq) is EHPShortExactSequence
        assert tuple((g.group_dimension,g.sphere_dimension) for g in
                     (seq.source_group,seq.middle_group,seq.target_group)) == coordinates
        assert (seq.injection.source_group,seq.injection.target_group) == (seq.source_group,seq.middle_group)
        assert (seq.projection.source_group,seq.projection.target_group) == (seq.middle_group,seq.target_group)
        a = isolated.registry.assertion(key)
        assert a.origin is AssertionOrigin.FIXED_STATEMENT and a.content == seq
        assert a.reference_id == REFERENCE_ID and link.assertion_id == key
        assert link.step.conclusion == seq and link.step.rule is ProofRule.GIVEN and not link.step.premises
        assert link.step.inference_rule.literature_reference.locator == LOCATOR
        assert reconstruct_registered_goal(seq,isolated,key,lambda goal: (),lookup_mode='typed_reference') == link.step
        assert not _typed_reference_steps(isolated,FiniteGroupCardinality(
            seq.middle_group,4 if seq.middle_group.sphere_dimension == 6 else 8))
        assert not _typed_reference_steps(isolated,exact_prior_database_result(seq.middle_group.sphere_dimension,7))


@pytest.mark.parametrize('position,count',[(10200,0),(10300,0),(10400,2)])
def test_publication_order(isolated,position,count):
    isolated.registry.add_reference(LiteratureEntry('test:ref',ReferenceKind.LEMMA,'test',publication_position=position))
    isolated.registry.add_assertion(AssertionEntry('test:marker','test:ref',AssertionKind.STATEMENT,
                                                  'test',origin=AssertionOrigin.SOURCE_ARCHIVE))
    screened = screen_shared_proof_context(isolated,goal=exact_prior_database_result(6,7),
                                           citing_assertion_id='test:marker',explicit_publication_target=True)
    assert sum(len(_typed_reference_steps(screened,s)) for s in canonical_514()) == count


@pytest.mark.parametrize('index',[0,1])
def test_real_ordered_db_and_cited_sequence_infer_cardinality(isolated,index):
    bridge,target,goal,parents = case(isolated,index)
    a,seq,c = (p.conclusion for p in parents)
    assert all(verified_db_step(p,proof_target=target,bridge=bridge) for p in (parents[0],parents[2]))
    assert conditional_inputs(goal,a,seq,c) == (a,seq,c)
    # Same theorem as Phase 171, but its historical rule rejects a GIVEN sequence.
    assert not find_inference_matches_for_rule(finite_cardinality_from_short_exact_rule(goal),parents)
    option, = expand_cited_short_exact_cardinality(goal,bridge=bridge,proof_target=target)
    assert option.rule.name == RULE_NAME and option.subgoals == (a,seq,c)
    match, = find_inference_matches_for_rule(option.rule,parents)
    derived = apply_inference_match(match)
    assert derived.rule is ProofRule.INFERENCE and derived.conclusion == goal and derived.premises == parents
    assert not _typed_reference_steps(bridge,goal) and not _typed_reference_steps(bridge,target)
    print('PHASE179_R14_ISOLATED_CARDINALITY_N'+str(goal.group.sphere_dimension)+'='+str(goal.order))


def test_unlinked_or_forged_sequence_rejected(isolated):
    bridge,target,goal,parents = case(isolated,0)
    a,seq,c = (p.conclusion for p in parents)
    rule = cited_short_exact_cardinality_rule(goal,a,seq,c,bridge=bridge,proof_target=target)
    for forged in (ProofStep(seq,(),ProofRule.GIVEN), replace(parents[1],note='forged'),
                   replace(parents[1],rule=ProofRule.INFERENCE), replace(parents[1],premises=(parents[0],))):
        assert not find_inference_matches_for_rule(rule,(parents[0],forged,parents[2]))
    for altered in (replace(bridge,proof_links=()), replace(bridge,proof_links=bridge.proof_links*2)):
        rule = cited_short_exact_cardinality_rule(goal,a,seq,c,bridge=altered,proof_target=target)
        assert not find_inference_matches_for_rule(rule,parents)
        assert not expand_cited_short_exact_cardinality(goal,bridge=altered,proof_target=target)


def test_forged_db_end_group_or_missing_parent_rejected(isolated):
    bridge,target,goal,parents = case(isolated,0)
    rule = cited_short_exact_cardinality_rule(goal,*(p.conclusion for p in parents),bridge=bridge,proof_target=target)
    for i in (0,2):
        for forged in (ProofStep(parents[i].conclusion,(),ProofRule.GIVEN),
                       replace(parents[i],note='forged'),
                       ProofStep(parents[i].conclusion,(),ProofRule.INFERENCE)):
            modified = list(parents)
            modified[i] = forged
            assert not find_inference_matches_for_rule(rule,tuple(modified))
    for i in range(3):
        assert not find_inference_matches_for_rule(rule,parents[:i]+parents[i+1:])


def test_wrong_cardinality_and_geometry_rejected(isolated):
    bridge,target,goal,parents = case(isolated,0)
    a,seq,c = (p.conclusion for p in parents)
    assert conditional_inputs(replace(goal,order=8),a,seq,c) is None
    assert conditional_inputs(replace(goal,order=True),a,seq,c) is None
    assert conditional_inputs(goal,c,seq,a) is None
    assert conditional_inputs(goal,a,replace(seq,injection=seq.projection),c) is None
    assert conditional_inputs(goal,replace(a,rhs=replace(a.rhs,generator=c.rhs.generator)),seq,c) is None
    assert not expand_cited_short_exact_cardinality(replace(goal,order=8),bridge=bridge,proof_target=target)
    assert not expand_cited_short_exact_cardinality(goal,bridge=bridge,proof_target=object())
    assert not expand_cited_short_exact_cardinality(goal,bridge=bridge,proof_target=a)


def test_isolated_merge_and_default_boundary(isolated):
    from unittest.mock import patch
    from phase179_r14_cited_short_exact_cardinality_isolated import source

    merged = build_shared_typed_bridge(sources=(isolated,))
    for seq in canonical_514():
        assert len(linked_cited_steps(merged,seq)) == 1
    # Replay the R14 default-source boundary, before R15's append.
    # The empty bridge preserves all earlier shared source indices.
    with patch.object(source, 'build_cited_514_source',
                      side_effect=lambda *a, **k: RegistryBridgeResult(UnifiedStatementRegistry(), (), ())):
        public = build_shared_typed_bridge()
    assert not any(a.assertion_id.endswith(ASSERTION_IDS) for a in public.registry._assertions.values())
    # A pre-existing exact typed source would require a duplicate-source review.
    for seq in canonical_514():
        assert not linked_cited_steps(public,seq)
    for i in (0,1):
        bridge,target,goal,_ = case(merged,i)
        assert len(expand_cited_short_exact_cardinality(goal,bridge=bridge,proof_target=target)) == 1
    print('PHASE179_R14_HISTORICAL_PUBLIC_NEW_GIVEN_COUNT=0')


def test_real_source_blob_drift_rejected(tmp_path):
    local = tmp_path / CHAPTER
    local.parent.mkdir(parents=True)
    local.write_bytes((ROOT/CHAPTER).read_bytes()+b'\n% unknown edit\n')
    with pytest.raises(ValueError,match='SOURCE_BLOB_DRIFT'):
        build_cited_514_source(root=tmp_path)
