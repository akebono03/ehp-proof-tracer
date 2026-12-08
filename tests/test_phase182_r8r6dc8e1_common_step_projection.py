"""Completed proof order uses one renderer site; compatibility retains exact indices."""
from dataclasses import replace
import sys

import pytest

from phase165_r52_partial_proof import ProofSearchStatus
from phase168_r3_3_proof_narrative_model import ProofNarrativeModel
from phase168_r3_5_model_renderer import render_model_backed_narrative_markdown
from phase168_r3_29_order_projection import (
    project_narrative_order, project_step_representatives,
    project_scoped_step_representatives,
)
import phase168_r3_29_order_projection as projection
from proof import InferenceRule, ProofRule, ProofStep
from web_group_proof import build_standard_web_group_proof_view
from web_statement_proof import LEMMA52, build_standard_web_statement_proof_view


def model_fixture():
    source = ProofStep('given', (), ProofRule.GIVEN)
    rule = InferenceRule('same displayed inference')
    a = ProofStep('X', (source,), ProofRule.INFERENCE, inference_rule=rule)
    b = replace(a)
    root = ProofStep('root', (a, b), ProofRule.INFERENCE, inference_rule=rule)
    return ProofNarrativeModel(steps=(source, a, b, root), citations=(),
                               step_citation_numbers=((),) * 4, root_index=None,
                               root_indices=(3,), status=ProofSearchStatus.COMPLETE)


def test_common_representative_algorithm_does_not_require_scoped_root():
    forest = model_fixture()
    single = replace(forest, root_index=3)
    assert project_step_representatives(forest) == (0, 1, 1, 3)
    assert project_step_representatives(single) == (0, 1, 1, 3)
    assert project_scoped_step_representatives(forest) == (0, 1, 1, 3)
    with pytest.raises(ValueError, match='scoped narrative forest'):
        project_scoped_step_representatives(single)
    assert project_step_representatives(single, preserve_recorded_indices=True) == (0, 1, 2, 3)
    assert all(a is b for a, b in zip(forest.steps, single.steps))


def test_recorded_indices_preserve_legacy_order_without_sharing():
    model = model_fixture()
    source, a, b, root = model.steps
    reordered = replace(model, steps=(root, a, b, source), root_indices=(0,), root_index=0)
    assert project_step_representatives(reordered, preserve_recorded_indices=True) == (0, 1, 2, 3)
    assert tuple(e.step_index for e in project_narrative_order(reordered, allow_equal=False)) == (3, 1, 2, 0)
    with pytest.raises(ValueError, match='exact identity postorder'):
        project_step_representatives(reordered)
    missing = replace(model, steps=(replace(source), a, b, root))
    assert project_step_representatives(missing, preserve_recorded_indices=True) == (0, 1, 2, 3)
    with pytest.raises(ValueError, match='missing from narrative model'):
        project_narrative_order(missing, allow_equal=False)
    assert tuple(e.step_index for e in project_narrative_order(missing, allow_equal=True)) == (0, 1, 2, 3)


def test_shared_engine_rejects_malformed_records_in_both_modes():
    model = model_fixture()
    duplicate = replace(model, steps=model.steps + (model.steps[0],), step_citation_numbers=((),) * 5)
    for preserve in (False, True):
        with pytest.raises(ValueError, match='duplicate ProofStep identities'):
            project_step_representatives(duplicate, preserve_recorded_indices=preserve)
        with pytest.raises(ValueError, match='invalid step citation map'):
            project_step_representatives(replace(model, step_citation_numbers=()), preserve_recorded_indices=preserve)
    changed = replace(model, step_citation_numbers=((), (), (1,), ()))
    assert project_step_representatives(changed) == (0, 1, 2, 3)


def test_group_and_statement_use_same_order_and_representative_sites(monkeypatch):
    calls = []
    order_real = projection.project_narrative_order
    reps_real = projection.project_step_representatives

    def order(model, suppressed_exactness=frozenset(), *, allow_equal=True):
        caller = sys._getframe(1)
        result = order_real(model, suppressed_exactness, allow_equal=allow_equal)
        if caller.f_code is render_model_backed_narrative_markdown.__code__:
            calls.append(('order', caller.f_lineno, len(model.steps), len(result)))
        return result

    def representatives(model, *, preserve_recorded_indices=False):
        caller = sys._getframe(1)
        result = reps_real(model, preserve_recorded_indices=preserve_recorded_indices)
        if caller.f_code is render_model_backed_narrative_markdown.__code__:
            calls.append(('representatives', caller.f_lineno, len(model.steps), len(set(result))))
        return result

    monkeypatch.setattr(projection, 'project_narrative_order', order)
    monkeypatch.setattr(projection, 'project_step_representatives', representatives)
    group = build_standard_web_group_proof_view(n=3, k=3)
    assert group.key == 'generic-complete-proof' and group.rendered_lines
    group_calls = tuple(calls)
    calls.clear()
    statement = build_standard_web_statement_proof_view(LEMMA52)
    assert statement.rendered_lines and len(statement.trace) == 95
    assert [x[0] for x in group_calls] == [x[0] for x in calls] == ['representatives', 'order']
    assert [x[1] for x in group_calls] == [x[1] for x in calls]
    assert group_calls[0][2] == group_calls[0][3]
    assert calls[0][2:] == (223, 95)
