"""Synthetic identity controls; fixtures do not certify mathematical statements."""
from dataclasses import replace
from types import SimpleNamespace

import pytest

from homotopy_groups import TodaPrimaryGroup, TodaPrimaryGroupZeroStatement
from phase165_r52_partial_proof import (
    ProofSearchStatus, make_partial_proof_result, normalize_proof_result,
)
from phase168_r3_3_proof_narrative_model import (
    NarrativeCitation, build_proof_narrative_model, narrative_step_locator,
    root_ancestor_step_indices,
)
from phase168_r3_29_order_projection import project_narrative_order
from phase168_r3_5_model_renderer import render_model_backed_narrative_markdown
from phase169_r3k_narrative_projection import direct_premise_citation_numbers
from proof import InferenceRule, LiteratureReference, ProofRule, ProofStep


def test_identity_lookup_and_legacy_unique_fallback():
    first = ProofStep('G', (), ProofRule.GIVEN)
    second = replace(first)
    foreign = replace(first)
    exact = narrative_step_locator((first, second))
    compatible = narrative_step_locator((first, second), allow_equal=True)
    for locate in (exact, compatible):
        assert locate(first) == 0 and locate(second) == 1
        assert locate(foreign) is None
    assert narrative_step_locator((first,), allow_equal=True)(foreign) == 0
    assert narrative_step_locator((first,))(foreign) is None
    with pytest.raises(ValueError, match='duplicate ProofStep identities'):
        narrative_step_locator((first, first))


def test_direct_citations_do_not_transfer_to_equal_twins():
    first = ProofStep('G', (), ProofRule.GIVEN)
    second = replace(first)
    root = ProofStep('derived', (second,), ProofRule.INFERENCE)
    foreign = replace(second)
    model = SimpleNamespace(steps=(first, second, root),
                            step_citation_numbers=((1,), (2,), ()))
    assert direct_premise_citation_numbers(model, root) == (2,)
    assert direct_premise_citation_numbers(model, replace(root, premises=(foreign,))) == ()
    both = replace(root, premises=(second, first))
    assert direct_premise_citation_numbers(model, both) == (1, 2)
    legacy = SimpleNamespace(steps=(first,), step_citation_numbers=((1,),))
    assert direct_premise_citation_numbers(legacy, root) == ()
    assert direct_premise_citation_numbers(legacy, root,
        locate_step=narrative_step_locator(legacy.steps, allow_equal=True)) == (1,)
    assert direct_premise_citation_numbers(model, replace(root, premises=(root,))) == ()


def test_order_uses_exact_premise_and_legacy_fallback():
    first = ProofStep('G', (), ProofRule.GIVEN)
    second = replace(first)
    root = ProofStep('root', (second,), ProofRule.INFERENCE)
    legacy = make_partial_proof_result(n=3, k=1, status=ProofSearchStatus.COMPLETE,
        proven_steps=(first, second, root), conclusion='root')
    model = build_proof_narrative_model(legacy)
    shuffled = replace(model, steps=(first, root, second))
    assert tuple(e.step_index for e in project_narrative_order(shuffled, allow_equal=False)) == (0, 2, 1)
    assert root_ancestor_step_indices(shuffled.steps, 1, allow_equal=False) == frozenset({1, 2})
    missing = replace(model, steps=(first, root))
    with pytest.raises(ValueError, match='premise is missing'):
        project_narrative_order(missing, allow_equal=False)
    assert tuple(e.step_index for e in project_narrative_order(missing)) == (0, 1)
    ambiguous = replace(model, steps=(first, replace(first), root))
    with pytest.raises(ValueError, match='premise is missing'):
        project_narrative_order(ambiguous)


@pytest.mark.parametrize('native', (False, True))
def test_renderer_ancestor_citation_uses_actual_given(native, monkeypatch):
    import phase168_r3_27_typed_statement_projection as projection

    def zero(m, n):
        return TodaPrimaryGroupZeroStatement(TodaPrimaryGroup(m, n))

    first = ProofStep(zero(3, 2), (), ProofRule.GIVEN)
    second = replace(first)
    left = ProofStep(zero(4, 2), (first,), ProofRule.INFERENCE,
                     inference_rule=InferenceRule('fixture left'))
    right = ProofStep(zero(5, 3), (second,), ProofRule.INFERENCE,
                      inference_rule=InferenceRule('fixture right'))
    root = ProofStep(zero(4, 3), (left, right), ProofRule.INFERENCE,
                     inference_rule=InferenceRule('fixture root'))
    result = make_partial_proof_result(n=3, k=1, status=ProofSearchStatus.COMPLETE,
        proven_steps=(first, second, left, right, root), conclusion=root.conclusion)
    if native:
        result = normalize_proof_result(result)
    model = build_proof_narrative_model(result)
    model = replace(model, citations=(
        NarrativeCitation(1, LiteratureReference('fixture one'), (0,)),
        NarrativeCitation(2, LiteratureReference('fixture two'), (1,)),
    ), step_citation_numbers=((1,), (2,), (), (), ()))
    original = projection.typed_sentence

    def sentence(statement, step):
        if step is left:
            return 'fixture-left.'
        if step is right:
            return 'fixture-right.'
        return original(statement, step)

    monkeypatch.setattr(projection, 'typed_sentence', sentence)
    prose = render_model_backed_narrative_markdown(result, model)
    assert '[R1]より, fixture-left.' in prose
    assert '[R2]より, fixture-right.' in prose
    assert '[R1]より, fixture-right.' not in prose
    assert model.step_citation_numbers == ((1,), (2,), (), (), ())


@pytest.mark.parametrize('status', (ProofSearchStatus.PARTIAL, ProofSearchStatus.SEARCH_FAILED,
                                    ProofSearchStatus.NOT_SEARCHED))
def test_incomplete_record_does_not_require_identity_graph(status):
    # An incomplete record is not a closed proof graph. In particular, its
    # displayed inference may still have an unrecorded premise.
    leaf = ProofStep('pending', (), ProofRule.GIVEN)
    observed = ProofStep('observed', (leaf,), ProofRule.INFERENCE)
    result = make_partial_proof_result(n=3, k=1, status=status,
        proven_steps=(observed,) if status is not ProofSearchStatus.NOT_SEARCHED else (),
        open_goals=('pending',),
        diagnostics=('unresolved',) if status is ProofSearchStatus.SEARCH_FAILED else ())
    model = build_proof_narrative_model(result)
    prose = render_model_backed_narrative_markdown(result, model)
    assert 'pending' in prose and '□' not in prose
    if status is not ProofSearchStatus.NOT_SEARCHED:
        assert 'observed' in prose
