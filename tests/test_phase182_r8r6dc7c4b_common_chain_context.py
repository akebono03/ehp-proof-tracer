"""Exact graph context is shared without transferring proof authority."""
from dataclasses import replace

from phase165_r52_partial_proof import ProofSearchStatus
from phase168_r3_3_proof_narrative_model import ProofNarrativeModel, narrative_graph_context, root_ancestor_step_indices
from phase168_r3_29_order_projection import project_scoped_step_representatives
from phase176_r3r55_equality_display_isolated import projection as equality
from phase177_r17r4r1_prop25_suspension_elision.projection import project_prop25_suspension_elision
from phase177_r17r4r2_prop25_equality_chain import projection as prop25
from phase177_r17r4r2_prop25_equality_chain.tests.test_display import chain_fixture
from phase178_r17r3_common_renderer import projection as common
from phase179_r33_common_equality_chain_renderer import projection as multiple
from proof import InferenceRule, ProofRule, ProofStep


def forest():
    rule = InferenceRule('example graph rule')
    source = ProofStep('source', (), ProofRule.GIVEN)
    a = ProofStep('equal display', (source,), ProofRule.INFERENCE, inference_rule=rule)
    b = replace(a)
    left = ProofStep('left root', (a,), ProofRule.INFERENCE, inference_rule=rule)
    right = ProofStep('right root', (b,), ProofRule.INFERENCE, inference_rule=rule)
    return ProofNarrativeModel(steps=(source, a, b, left, right), citations=(),
                               step_citation_numbers=((),) * 5, root_index=None,
                               root_indices=(3, 4), status=ProofSearchStatus.COMPLETE)


def test_exact_parent_rows_and_shared_display_consumers():
    model = forest()
    reps = project_scoped_step_representatives(model)
    assert reps == (0, 1, 1, 3, 4)
    scope, parents, consumers, locate = narrative_graph_context(model, representatives=reps)
    assert scope == frozenset(range(5))
    assert parents == ((), (0,), (0,), (1,), (2,))
    assert consumers == {0: {1}, 1: {3, 4}, 3: set(), 4: set()}
    assert locate(model.steps[1]) == 1 and locate(model.steps[2]) == 2
    assert locate(replace(model.steps[1])) is None
    _, _, original, _ = narrative_graph_context(model)
    assert original[0] == {1, 2} and original[1] == {3} and original[2] == {4}


def test_context_rejects_missing_identity_duplicate_and_partial():
    model = forest()
    missing = replace(model.steps[4], premises=(replace(model.steps[2]),))
    assert narrative_graph_context(replace(model, steps=model.steps[:4] + (missing,))) is None
    duplicate = replace(model, steps=model.steps + (model.steps[0],),
                        step_citation_numbers=model.step_citation_numbers + ((),))
    assert narrative_graph_context(duplicate) is None
    assert narrative_graph_context(replace(model, status=ProofSearchStatus.PARTIAL)) is None
    assert narrative_graph_context(replace(model, open_goals=('pending',))) is None
    assert narrative_graph_context(replace(model, root_indices=(99,))) is None
    assert narrative_graph_context(replace(model, step_citation_numbers=())) is None
    assert narrative_graph_context(model, representatives=(0, 1, 5, 3, 4)) is None
    assert narrative_graph_context(model, representatives=(0, 0, 1, 3, 4)) is None


def test_single_root_compatibility_and_consumers_outside_scope():
    model = replace(forest(), root_index=3, root_indices=())
    scope, parents, consumers, _ = narrative_graph_context(model)
    assert scope == frozenset({0, 1, 3})
    assert consumers[0] == {1, 2}
    lines = ['使用する結果', '', '証明', '□']
    assert common.graph_context(lines, model) == (scope, parents, 2)
    assert common.graph_context(lines + ['証明'], model) is None
    reversed_model = replace(model, steps=tuple(reversed(model.steps)), root_index=1)
    assert common.graph_context(lines, reversed_model) is None


def test_prop25_preserves_consumer_outside_display_scope():
    model = chain_fixture(3, True)
    order = tuple(range(len(model.steps)))
    prior = project_prop25_suspension_elision(model, order)
    hidden, sentences = prop25.project_prop25_equality_chain(model, order, prior)
    assert hidden and sentences
    extra = ProofStep('outside root ancestry', (model.steps[min(hidden)],), ProofRule.INFERENCE,
                      inference_rule=InferenceRule('additional consumer'))
    extended = replace(model, steps=model.steps + (extra,),
                       step_citation_numbers=model.step_citation_numbers + ((),))
    assert prop25.project_prop25_equality_chain(extended, order, prior) == (frozenset(), {})


def test_all_projection_modules_use_one_graph_context():
    for module in (equality, prop25, common, multiple):
        assert module.narrative_graph_context is narrative_graph_context


def test_original_module_import_names_remain_available():
    for module in (equality, prop25, common, multiple):
        assert module.root_ancestor_step_indices is root_ancestor_step_indices
        assert module.ProofSearchStatus is ProofSearchStatus
