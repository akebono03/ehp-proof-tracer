"""Real public registry, exact source links and the preserved explicit-source boundary."""
from phase165_r3_recursive_search import _typed_reference_steps, reconstruct_registered_goal
from phase165_r52_r9_shared_math import build_shared_typed_bridge
from phase169_r10e2_unpositioned_citation.source_first import screen_independent_sources_for_derived_goal
from phase169_r10e4_ordered_db_prior.db_prior import exact_prior_database_result
from phase176_r3r48_cited_finite_delta_kernel.rule import linked_cited_steps
from phase179_r12_lemma514_source_isolated.source import ASSERTION_IDS, LOCATOR, canonical_lemma514
from phase179_r13_lemma514_public_source.historical import without_lemma514_public_source
from proof import ProofRule, Relation, RelationType
from unified_statement_registry import AssertionOrigin, ReferenceKind


def link_signature(link):
    step = link.step
    if step is None:
        return (link.assertion_id, None)
    rule = step.inference_rule
    return (link.assertion_id, step.conclusion, step.rule, len(step.premises),
            rule.name if rule else None, rule.literature_reference if rule else None)


def test_only_six_public_leaves_are_appended():
    with without_lemma514_public_source():
        before = build_shared_typed_bridge()
    after = build_shared_typed_bridge()
    old_a, new_a = before.registry._assertions, after.registry._assertions
    old_r, new_r = before.registry._references, after.registry._references
    added = set(new_a) - set(old_a)
    added_refs = set(new_r) - set(old_r)
    assert len(added) == 6 and len(added_refs) == 1
    assert tuple(k for k in new_a if k not in added) == tuple(old_a)
    assert tuple(k for k in new_r if k not in added_refs) == tuple(old_r)
    assert all(new_r[k] == v for k,v in old_r.items())
    assert all(new_a[k] == v for k,v in old_a.items())
    assert tuple(link_signature(l) for l in after.proof_links if l.assertion_id not in added) == tuple(link_signature(l) for l in before.proof_links)
    assert after.records == before.records
    new_ref, = added_refs
    ref = after.registry.reference(new_ref)
    assert new_ref.endswith(':toda:Lemma 5.14')
    assert ref.locator == LOCATOR and ref.publication_position == 10400 and ref.kind is ReferenceKind.LEMMA
    for suffix,claim in zip(ASSERTION_IDS,canonical_lemma514()):
        key, = [k for k in added if k.endswith(':'+suffix)]
        assertion = after.registry.assertion(key)
        assert assertion.reference_id == new_ref and assertion.origin is AssertionOrigin.FIXED_STATEMENT
        assert assertion.content == claim
        step, = _typed_reference_steps(after,claim)
        assert step.rule is ProofRule.GIVEN and not step.premises
        assert step.inference_rule.literature_reference.locator == LOCATOR
    assert sum(l.assertion_id in added for l in after.proof_links) == 6


def test_all_six_are_exact_screened_sources_not_group_conclusions():
    public = build_shared_typed_bridge()
    for n in (6,7,8):
        target = exact_prior_database_result(n,7)
        assert type(target) is Relation
        screened = screen_independent_sources_for_derived_goal(public,goal=target)
        assert not _typed_reference_steps(screened,target)
        for claim in canonical_lemma514():
            step, = linked_cited_steps(screened,claim)
            link, = [l for l in screened.proof_links if l.step is step]
            assert link.assertion_id.endswith(ASSERTION_IDS)
            assert step.rule is ProofRule.GIVEN and not step.premises
            assert step.inference_rule.literature_reference.locator == LOCATOR
            assert reconstruct_registered_goal(claim,screened,link.assertion_id,lambda goal: (),lookup_mode='typed_reference') == step
            reverse = Relation(claim.rhs,claim.lhs,RelationType.EQUALITY)
            assert not any(l.step in _typed_reference_steps(screened,reverse) for l in screened.proof_links if l.assertion_id.endswith(ASSERTION_IDS))


def test_explicit_source_tuple_does_not_enable_default_sources():
    empty = build_shared_typed_bridge(sources=())
    assert not any(a.assertion_id.endswith(ASSERTION_IDS) for a in empty.registry._assertions.values())
    assert all(not linked_cited_steps(empty,c) for c in canonical_lemma514())
