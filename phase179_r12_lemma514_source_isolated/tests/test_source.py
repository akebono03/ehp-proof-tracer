"""Real repository source, typed lookup, source order, and isolation checks."""
from dataclasses import replace

import pytest

from expression import Composition, IteratedSuspension, MapApplication, Multiple, Suspension
from homotopy_groups import DirectSumGroup, FiniteCyclicGroup, FreeCyclicGroup, TodaPrimaryGroup
from map_facts import EHP_H_MAP
from phase165_r3_recursive_search import _typed_reference_steps, reconstruct_registered_goal
from phase165_r52_r9_shared_math import build_shared_typed_bridge
from phase165_r52_r16_web_citation_gate import screen_shared_proof_context
from phase169_r10e2_unpositioned_citation.source_first import screen_independent_sources_for_derived_goal
from phase169_r10e4_ordered_db_prior.db_prior import exact_prior_database_result
from phase176_r3r48_cited_finite_delta_kernel.rule import linked_cited_steps
from phase178_r16_toda513_isolated.source import canonical_513
from phase179_r10_lemma513_hopf_image_isolated.source import canonical_hopf_image
from phase179_r12_lemma514_source_isolated.source import (
    ASSERTION_IDS, CHAPTER, LOCATOR, ROOT, build_cited_lemma514_source, canonical_lemma514,
)
from phase179_r12_lemma514_source_isolated.source_contract import REFERENCE_ID, verify_clause
from proof import ProofRule, Relation, RelationType
from unified_statement_registry import AssertionEntry, AssertionKind, AssertionOrigin, LiteratureEntry, ReferenceKind


@pytest.fixture(scope='module')
def targets():
    return tuple(exact_prior_database_result(n, 7) for n in (5, 6, 7, 8))


@pytest.fixture
def isolated():
    return build_cited_lemma514_source()


def test_literal_types_and_canonical_generators(targets):
    t5, t6, t7, t8 = targets
    assert all(type(t) is Relation for t in targets)
    assert all(type(t.rhs) is FiniteCyclicGroup for t in (t5, t6, t7))
    assert type(t8.rhs) is DirectSumGroup
    free, = [part for part in t8.rhs.summands if type(part) is FreeCyclicGroup]
    s3, s2, s1, s8 = t5.rhs.generator, t6.rhs.generator, t7.rhs.generator, free.generator
    assert s3 == canonical_hopf_image().lhs.expression
    assert [(s.source, s.target) for s in (s3, s2, s1, s8)] == [(12,5),(13,6),(14,7),(15,8)]
    eta_square = canonical_513()[1].source_generator
    eta13 = canonical_513()[2].source_generator
    iota15 = exact_prior_database_result(15, 0).rhs.generator
    assert type(eta_square) is Composition and eta_square.is_type_compatible()
    pairs = ((MapApplication(EHP_H_MAP, s8), iota15),
             (Multiple(2, Suspension(s8)), IteratedSuspension(s1, 2)),
             (MapApplication(EHP_H_MAP, s1), eta13),
             (Multiple(2, s1), Suspension(s2)),
             (MapApplication(EHP_H_MAP, s2), eta_square),
             (Multiple(2, s2), Suspension(s3)))
    assert canonical_lemma514() == tuple(Relation(a,b,RelationType.EQUALITY) for a,b in pairs)
    # Compare both sides of each suspension equality by dimensions, not text.
    for index, expected in ((1,(16,9)), (3,(14,7)), (5,(13,6))):
        relation = canonical_lemma514()[index]
        assert (relation.lhs.expression.source, relation.lhs.expression.target) == expected
        assert (relation.rhs.source, relation.rhs.target) == expected
    print('PHASE179_R12_TYPED_GENERATORS=VERIFIED')


def test_six_exact_source_leaves(isolated, targets):
    assert len(isolated.registry._assertions) == len(isolated.proof_links) == 6
    assert len(isolated.registry._references) == 1
    assert not isolated.records
    ref = isolated.registry.reference(REFERENCE_ID)
    assert ref.locator == LOCATOR and ref.kind is ReferenceKind.LEMMA
    assert ref.publication_position == 10400
    assert verify_clause((ROOT/CHAPTER).read_text(encoding='utf-8-sig'))[0] == 1890
    for key, claim, link in zip(ASSERTION_IDS, canonical_lemma514(), isolated.proof_links):
        entry = isolated.registry.assertion(key)
        assert key == link.assertion_id and entry.reference_id == REFERENCE_ID
        assert entry.content == claim == link.step.conclusion
        assert entry.origin is AssertionOrigin.FIXED_STATEMENT
        assert link.step.rule is ProofRule.GIVEN and not link.step.premises
        assert link.step.inference_rule.literature_reference.locator == LOCATOR
        assert type(claim) is Relation and not isinstance(claim.lhs, TodaPrimaryGroup)
    for target in targets:
        assert not _typed_reference_steps(isolated, target)
    print('PHASE179_R12_ISOLATED_GIVEN_COUNT=6')
    print('PHASE179_R12_TARGET_GROUP_GIVEN_COUNT=0')


def test_screen_and_resolve_all_six(isolated, targets):
    for target in targets[1:]:
        screened = screen_independent_sources_for_derived_goal(isolated, goal=target)
        assert not _typed_reference_steps(screened, target)
        for key, claim in zip(ASSERTION_IDS, canonical_lemma514()):
            step, = linked_cited_steps(screened, claim)
            assert step == reconstruct_registered_goal(claim, screened, key, lambda goal: (),
                                                      lookup_mode='typed_reference')
            reversed_claim = Relation(claim.rhs, claim.lhs, RelationType.EQUALITY)
            assert not _typed_reference_steps(screened, reversed_claim)
            unlinked = replace(screened, proof_links=())
            assert not _typed_reference_steps(unlinked, claim)
    print('PHASE179_R12_SCREENED_EXACT_LOOKUP=VERIFIED')


@pytest.mark.parametrize('position,count', [(10300,0), (10400,0), (10500,6)])
def test_explicit_publication_order(isolated, targets, position, count):
    isolated.registry.add_reference(LiteratureEntry('test:ref', ReferenceKind.PROPOSITION,
        'test boundary', publication_position=position))
    isolated.registry.add_assertion(AssertionEntry('test:marker', 'test:ref', AssertionKind.STATEMENT,
        'test marker', origin=AssertionOrigin.SOURCE_ARCHIVE))
    screened = screen_shared_proof_context(isolated, goal=targets[1], citing_assertion_id='test:marker',
                                           explicit_publication_target=True)
    assert sum(len(_typed_reference_steps(screened,c)) for c in canonical_lemma514()) == count
    assert not _typed_reference_steps(screened, targets[1])


def test_explicit_merge_and_default_bridge_boundary(isolated, targets):
    merged = build_shared_typed_bridge(sources=(isolated,))
    screened = screen_independent_sources_for_derived_goal(merged, goal=targets[1])
    for claim in canonical_lemma514():
        step, = linked_cited_steps(screened, claim)
        assert step.rule is ProofRule.GIVEN
        assert step.inference_rule.literature_reference.locator == LOCATOR
    from phase179_r13_lemma514_public_source.historical import without_lemma514_public_source
    with without_lemma514_public_source():
        public = build_shared_typed_bridge()
    assert not any(a.assertion_id.endswith(ASSERTION_IDS) for a in public.registry._assertions.values())
    print('PHASE179_R12_PUBLIC_NEW_GIVEN_COUNT=0')


def test_actual_source_blob_drift_rejected(tmp_path):
    local = tmp_path / CHAPTER
    local.parent.mkdir(parents=True)
    local.write_bytes((ROOT/CHAPTER).read_bytes() + b'\n% unknown edit\n')
    with pytest.raises(ValueError, match='SOURCE_BLOB_DRIFT'):
        build_cited_lemma514_source(root=tmp_path)
