"""Independent typed eligibility and production-only early zero-inference elision."""
from dataclasses import replace

import pytest

from phase165_r52_partial_proof import ProofSearchStatus
from phase179_r6r1_common_renderer_refinement import projection
from proof import ProofRule, ProofStep
from web_group_proof import build_standard_web_group_proof_view


@pytest.mark.parametrize('n,k,hidden,retained,participants,reference', [
    (6, 4, {6, 7, 10}, 11, {6, 7, 8, 9, 10, 11}, 4),
    (3, 7, {7, 8}, 9, {7, 8, 9}, 4),
])
def test_canonical_independent_plan_and_guards(n, k, hidden, retained, participants, reference, monkeypatch):
    real = projection.project_typed_zero_inference_elision_indices
    observed = []

    def record(lines, model, order, **kwargs):
        plan = real(lines, model, order, **kwargs)
        observed.append((list(lines), model, tuple(order), dict(kwargs,
            suppressed=frozenset(kwargs['suppressed']), protected=frozenset(kwargs['protected'])), plan))
        return plan

    def forbidden(*args, **kwargs):
        raise AssertionError('historical zero-inference deletion reached production')

    monkeypatch.setattr(projection, 'project_typed_zero_inference_elision_indices', record)
    monkeypatch.setattr(projection, 'project_cited_composite_zero', forbidden)
    monkeypatch.setattr(projection, 'remove_owned_paragraphs', forbidden)
    view = build_standard_web_group_proof_view(n=n, k=k, require_catalog_match=True)
    assert view.key == 'generic-complete-proof' and view.rendered_lines
    assert len(observed) == 1
    lines, model, order, kwargs, plan = observed[0]
    assert plan == frozenset(hidden)
    assert retained not in plan
    assert not plan.intersection(kwargs['protected'] | kwargs['suppressed'])
    steps, citations, numbers = model.steps, model.citations, model.step_citation_numbers
    assert real(lines, model, order, **kwargs) == plan
    assert model.steps is steps and model.citations is citations and model.step_citation_numbers is numbers
    assert not real(lines, replace(model, status=ProofSearchStatus.PARTIAL), order, **kwargs)
    assert not real(lines, replace(model, open_goals=(steps[retained].conclusion,)), order, **kwargs)
    assert not real(lines, replace(model, root_index=None), order, **kwargs)
    assert not real(lines, replace(model, citations=()), order, **kwargs)
    assert not real(lines, model, order + (order[-1],), **kwargs)
    assert not real(lines, model, order + (len(steps),), **kwargs)
    assert not real(lines + ['□'], model, order, **kwargs)
    assert not real([line for line in lines if not line.startswith(f'**[R{reference}] ')], model, order, **kwargs)
    # Every witness and the retained conclusion must remain available.
    for index in participants:
        assert not real(lines, model, tuple(i for i in order if i != index), **kwargs)
        assert not real(lines, model, order, **dict(kwargs, protected=kwargs['protected'] | {index}))
        assert not real(lines, model, order, **dict(kwargs, suppressed=kwargs['suppressed'] | {index}))
    for index in hidden:
        outside = ProofStep('outside consumer', (steps[index],), ProofRule.INFERENCE)
        shared = replace(model, steps=steps + (outside,), step_citation_numbers=numbers + ((),))
        assert not real(lines, shared, order, **kwargs)
    reverse = tuple(reversed(order))
    assert not real(lines, model, reverse, **kwargs)


def test_lemma52_uses_same_planner_without_elision(monkeypatch):
    from web_statement_proof import LEMMA52, build_standard_web_statement_proof_view
    real = projection.project_typed_zero_inference_elision_indices
    seen = []

    def record(*args, **kwargs):
        plan = real(*args, **kwargs)
        seen.append(plan)
        return plan

    def forbidden(*args, **kwargs):
        raise AssertionError('historical zero-inference deletion reached statement renderer')

    monkeypatch.setattr(projection, 'project_typed_zero_inference_elision_indices', record)
    monkeypatch.setattr(projection, 'project_cited_composite_zero', forbidden)
    monkeypatch.setattr(projection, 'remove_owned_paragraphs', forbidden)
    view = build_standard_web_statement_proof_view(LEMMA52)
    assert len(view.trace) == 95 and view.rendered_lines and view.cor37_cited_only is True
    assert seen == [frozenset()]
