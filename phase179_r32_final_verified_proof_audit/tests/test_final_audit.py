"""Recheck the accepted public proof, not a seeded proof or renderer substitute."""
from expression import IteratedSuspension, Multiple
from phase165_r3_recursive_search import _typed_reference_steps
from phase169_r10e4_ordered_db_prior.db_prior import exact_prior_database_result
from phase174_r3_r5_finite_cyclic_extension.rule import Toda48IndexTwoDoubleSuspensionStatement
from phase179_r29_common_direct_sum_renderer.tests.test_display import capture
from phase179_r30_stable_family_equality_audit.measurement import (
    FAMILY, audit_ancestry, source_record,
)
from phase179_r31_multiple_equality_public.tests.test_public import ancestry
from phase179_r12_lemma514_source_isolated.source import canonical_lemma514
from homotopy_groups import TodaIteratedSuspensionMap
from proof import ProofRule, Relation, RelationType


def test_current_n9_root_and_source_boundary():
    row, context, result, model, view = capture(9, 7)
    target = exact_prior_database_result(9, 7)
    lower = exact_prior_database_result(7, 7)
    bridge = context['bridge']
    assert context['goal'] == target == result.conclusion
    assert row['status'] == 'complete' and row['trust_verified'] is True
    assert row['web_key'] == view.key == 'generic-complete-proof'
    assert row['open_goal_count'] == row['target_given_count'] == 0
    assert not result.open_goals and not _typed_reference_steps(bridge, target)
    assert model.root_index is not None
    root = model.steps[model.root_index]
    assert root.conclusion == target and root.rule is ProofRule.INFERENCE
    nodes = ancestry(root)
    assert all(any(node is step for step in result.proven_steps) for node in nodes)
    assert audit_ancestry(root, bridge, target)
    given = tuple(node for node in nodes if node.rule is ProofRule.GIVEN)
    assert all(node.conclusion != target for node in given)
    literal = canonical_lemma514()[1]
    for claim, position in ((FAMILY, 10450), (literal, 10400)):
        leaf, report = source_record(bridge, claim)
        assert leaf is not None and any(node == leaf for node in given)
        assert report['count'] == 1
        assert report['references'][0]['position'] == position
    index = Toda48IndexTwoDoubleSuspensionStatement(TodaIteratedSuspensionMap(2, lower.lhs, target.lhs))
    named = Relation(Multiple(2, target.rhs.generator), IteratedSuspension(lower.rhs.generator, 2), RelationType.EQUALITY)
    assert any(node.conclusion == index and node.rule is ProofRule.INFERENCE for node in nodes)
    assert any(node.conclusion in (named, Relation(named.rhs, named.lhs)) and node.rule is ProofRule.INFERENCE for node in nodes)
    assert any(node.conclusion == lower for node in given)
    assert len(model.citations) == row['model_citation_count']
    print('R32_N9_PUBLIC_ROOT=VERIFIED')
    print('R32_N9_ANCESTRY_COUNT=' + str(len(nodes)))
    print('R32_N9_CITATIONS=' + str(len(model.citations)))
