"""Verify the literal source, exact typed lookup, and isolated boundary."""
from dataclasses import replace

import pytest

from expression import MapApplication, Multiple
from homotopy_groups import FiniteCyclicGroup, TodaDeltaMap, TodaEHPExactnessWindow, TodaPrimaryGroup
from map_facts import EHP_H_MAP, EHP_DELTA_MAP
from phase163_r4_registry_bridge import RegistryBridgeResult
from phase165_r3_recursive_search import _typed_reference_steps, reconstruct_registered_goal
from phase165_r12_r2_quotient_rules import CyclicStructureStatement, KernelMultipleStatement
from phase165_r12_r12_ehp_consequences import EHPImageEqualsKernelStatement
from phase165_r52_r9_shared_math import build_shared_typed_bridge
from phase165_r52_r16_web_citation_gate import screen_shared_proof_context
from phase169_r10e2_unpositioned_citation.source_first import screen_independent_sources_for_derived_goal
from phase169_r10e4_ordered_db_prior.db_prior import exact_prior_database_result
from phase176_r3r43r1_finite_cyclic_subgroup_lift_isolated.rule import (
    finite_cyclic_subgroup_lift_inputs, finite_cyclic_subgroup_lift_rule,
)
from phase176_r3r48_cited_finite_delta_kernel.rule import linked_cited_steps
from phase178_r16_toda513_isolated.source import canonical_513
from phase179_r10_lemma513_hopf_image_isolated.source import (
    ASSERTION_ID, ROOT, CHAPTER, LOCATOR, canonical_hopf_image, build_cited_lemma513_source,
)
from phase179_r10_lemma513_hopf_image_isolated.source_contract import (
    LABEL, NEXT, PREVIOUS, END, BRACKET, NAME, CLAUSE, MEMBERSHIP, PROOF_IMAGE,
    REFERENCE_ID, verify_clause, verify_positions,
)
from phase179_r11_lemma513_public_completion.tests.historical import without_lemma513_public_source
from proof import InferenceRule, ProofRule, ProofStep, Relation, RelationType, find_inference_matches_for_rule
from unified_statement_registry import AssertionEntry, AssertionKind, AssertionOrigin, LiteratureEntry, ReferenceKind


@pytest.fixture(scope='module')
def target():
    return exact_prior_database_result(5,7)


@pytest.fixture
def isolated():
    return build_cited_lemma513_source()


def test_exact_one_typed_leaf(isolated,target):
    claim = canonical_hopf_image()
    assert type(target) is Relation and type(target.rhs) is FiniteCyclicGroup
    signed = canonical_513()[0]
    assert claim == Relation(MapApplication(EHP_H_MAP,target.rhs.generator),Multiple(4,signed.element),RelationType.EQUALITY)
    assert (claim.lhs.expression.source,claim.lhs.expression.target) == (12,5)
    assert (claim.rhs.expression.source,claim.rhs.expression.target) == (12,9)
    assert len(isolated.registry._assertions) == len(isolated.registry._references) == 1
    link, = isolated.proof_links
    a = isolated.registry.assertion(ASSERTION_ID)
    ref = isolated.registry.reference(a.reference_id)
    assert link.assertion_id == ASSERTION_ID and a.content == link.step.conclusion == claim
    assert a.origin is AssertionOrigin.FIXED_STATEMENT and ref.locator == LOCATOR
    assert ref.publication_position == 10200 and ref.kind is ReferenceKind.LEMMA
    assert link.step.rule is ProofRule.GIVEN and not link.step.premises
    assert link.step.inference_rule.literature_reference.locator == LOCATOR
    assert not _typed_reference_steps(isolated,target)
    print('PHASE179_R10_ISOLATED_GIVEN_COUNT=1')
    print('PHASE179_R10_EXACT_TYPED_HOPF_IMAGE=VERIFIED')


def test_screen_and_resolve_exact_given(isolated,target):
    claim = canonical_hopf_image()
    screened = screen_independent_sources_for_derived_goal(isolated,goal=target)
    step, = linked_cited_steps(screened,claim)
    assert step == isolated.proof_links[0].step
    assert reconstruct_registered_goal(claim,screened,ASSERTION_ID,lambda goal: (),lookup_mode='typed_reference') == step
    assert not _typed_reference_steps(screened,target)
    reduced = replace(screened,proof_links=())
    assert not _typed_reference_steps(reduced,claim)
    assert not linked_cited_steps(reduced,claim)
    print('PHASE179_R10_SCREENED_EXACT_LOOKUP=VERIFIED')


@pytest.mark.parametrize('position,count',[(10100,0),(10200,0),(10300,1)])
def test_explicit_publication_order(isolated,target,position,count):
    isolated.registry.add_reference(LiteratureEntry('test:ref',ReferenceKind.PROPOSITION,'test boundary',publication_position=position))
    isolated.registry.add_assertion(AssertionEntry('test:marker','test:ref',AssertionKind.STATEMENT,'test marker',origin=AssertionOrigin.SOURCE_ARCHIVE))
    screened = screen_shared_proof_context(isolated,goal=target,citing_assertion_id='test:marker',explicit_publication_target=True)
    assert len(_typed_reference_steps(screened,canonical_hopf_image())) == count


def test_public_registry_still_unconnected(target):
    with without_lemma513_public_source():
        public = build_shared_typed_bridge()
    claim = canonical_hopf_image()
    assert not any(type(a.content) is Relation and a.content == claim for a in public.registry._assertions.values())
    screened = screen_independent_sources_for_derived_goal(public,goal=target)
    assert not _typed_reference_steps(screened,claim)
    assert not linked_cited_steps(screened,claim)
    print('PHASE179_R10_PUBLIC_SOURCE_COUNT=0')


def test_existing_subgroup_lift_given_boundary(isolated,target):
    # Synthetic inferred hypotheses here test only the existing rule contract.
    # No actual target proof is created, registered, or published.
    claim = canonical_hopf_image()
    a,b,c = target.lhs,TodaPrimaryGroup(12,9),TodaPrimaryGroup(10,4)
    x,y = claim.lhs.expression,claim.rhs.expression
    goal = CyclicStructureStatement(a,x,2)
    exact = EHPImageEqualsKernelStatement(TodaEHPExactnessWindow(a,b,c,EHP_H_MAP,EHP_DELTA_MAP))
    group = Relation(b,FiniteCyclicGroup(8,y),RelationType.EQUALITY)
    kernel = KernelMultipleStatement(TodaDeltaMap(b,c),b,y,4)
    args = goal,exact,group,kernel,claim
    required = finite_cyclic_subgroup_lift_inputs(*args)
    assert required is not None and required[-1] == claim
    rule = finite_cyclic_subgroup_lift_rule(*args,bridge=isolated,proof_target=target)
    synthetic = tuple(ProofStep(v,(),ProofRule.INFERENCE,inference_rule=InferenceRule('synthetic hypothesis only')) for v in required)
    assert find_inference_matches_for_rule(rule,synthetic)
    parents = synthetic[:-1]+(isolated.proof_links[0].step,)
    # R11 admits the exact cited leaf only in an authenticated context.
    assert find_inference_matches_for_rule(rule,parents)
    assert not find_inference_matches_for_rule(finite_cyclic_subgroup_lift_rule(*args),parents)
    unlinked = replace(isolated,proof_links=())
    assert not find_inference_matches_for_rule(finite_cyclic_subgroup_lift_rule(*args,bridge=unlinked,proof_target=target),parents)
    print('PHASE179_R10_UNLINKED_LIFT_CITED_GIVEN=REJECTED_AS_EXPECTED')


def source_fixture():
    return '\n'.join((PREVIOUS,END,LABEL,BRACKET,'は, ただ$1$つの元から成る.',NAME,CLAUSE,END,MEMBERSHIP,PROOF_IMAGE,NEXT))


@pytest.mark.parametrize('old,new',[(LABEL,LABEL+LABEL),(NEXT,''),(NAME,''),(CLAUSE,CLAUSE.replace('4','2',1)),(MEMBERSHIP,''),(PROOF_IMAGE,''),(BRACKET,BRACKET.replace('8','4',1))])
def test_source_contract_rejects_changed_clause(old,new):
    assert verify_clause(source_fixture())[0] == 3
    with pytest.raises(ValueError):
        verify_clause(source_fixture().replace(old,new))


def test_manifest_contract_and_changed_order():
    from phase165_r5_manifest_bridge import DEFAULT_MANIFEST
    from phase166_r3b_publication_order_binding.phase166_r3b_publication_order_binding import _load_manifest_reference_order
    chapter = (ROOT/CHAPTER).read_text(encoding='utf-8-sig')
    line,block = verify_clause(chapter)
    positions,rows,_ = _load_manifest_reference_order(DEFAULT_MANIFEST)
    assert verify_positions(positions,rows,line=line,block=block) == 10200
    with pytest.raises(ValueError):
        verify_positions(dict(positions,**{REFERENCE_ID:10100}),rows,line=line,block=block)
    with pytest.raises(ValueError):
        verify_positions(positions,dict(rows,**{REFERENCE_ID:()}),line=line,block=block)
    with pytest.raises(ValueError):
        verify_positions(positions,rows,line=line,block=block.replace('4','2',1))
