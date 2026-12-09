"""Guard the independent pre-emission composite elision and canonical routes."""
from dataclasses import replace

import pytest

from phase165_r52_partial_proof import ProofSearchStatus
from phase178_r17r3_common_renderer import projection
from proof import ProofRule, ProofStep
from web_group_proof import build_standard_web_group_proof_view


@pytest.mark.parametrize('n, expected', [(5, {13, 14}), (6, {14, 15}), (7, {14, 15}), (8, {10, 11})])
def test_composite_elision_canonical_routes(n, expected, monkeypatch):
    real = projection.project_composite_suspension_indices
    calls = []
    planner = projection.project_composite_suspension_plan

    def observed(lines, model, order, **kwargs):
        value = planner(lines, model, order, **kwargs)
        ordinary_kwargs = {k:v for k,v in kwargs.items() if k != 'body_by_step'}
        calls.append((list(lines), model, tuple(order), dict(ordinary_kwargs, suppressed=frozenset(kwargs['suppressed'])), value[0]))
        assert not value[1]
        return value

    def forbidden(*args, **kwargs):
        raise AssertionError('historical paragraph projector called')

    monkeypatch.setattr(projection, 'project_composite_suspension_plan', observed)
    monkeypatch.setattr(projection, 'project_composite_suspension_lines', forbidden)
    monkeypatch.setattr(projection, 'composition_display_plan', forbidden)
    view = build_standard_web_group_proof_view(n=n, k=6, require_catalog_match=True)
    assert view.key == 'generic-complete-proof' and view.rendered_lines
    assert len(calls) == 1
    monkeypatch.setattr(projection, 'project_composite_suspension_plan', planner)
    lines, model, order, kwargs, actual = calls[0]
    assert actual == expected
    before = (model.steps, model.citations, model.step_citation_numbers)
    assert real(lines, model, order, **kwargs) == expected
    assert before == (model.steps, model.citations, model.step_citation_numbers)
    for i in expected:
        assert not real(lines, model, order, **dict(kwargs, protected=set(kwargs['protected']) | {i}))
        assert not real(lines, model, order, **dict(kwargs, suppressed=set(kwargs['suppressed']) | {i}))
    assert not real(lines, replace(model, status=ProofSearchStatus.PARTIAL), order, **kwargs)
    assert not real(lines, replace(model, open_goals=(model.steps[model.root_index].conclusion,)), order, **kwargs)
    assert not real(lines, model, order + (order[-1],), **kwargs)
    assert not real(lines, model, tuple(i for i in order if i not in expected), **kwargs)
    assert not real([line for line in lines if line != '証明'], model, order, **kwargs)
    factor = model.steps[min(expected)]
    extra = ProofStep(factor.conclusion, (factor,), ProofRule.INFERENCE)
    shared = replace(model, steps=model.steps + (extra,), step_citation_numbers=model.step_citation_numbers + ((),))
    assert not real(lines, shared, order, **kwargs)
    # Removing source formula lines must veto cited candidates (definition-only
    # branches have no source formula requirement).
    retained = next(i for i in order if set(id(p) for p in model.steps[i].premises) == {id(model.steps[j]) for j in expected})
    branch, leaves, _ = projection.match_composition_branch(model, retained, allow_definition_only=True)
    if leaves:
        from phase169_r10d2_general_family_definition.family_citation import cited_family_reference_sentence
        clauses = {cited_family_reference_sentence(model.steps[i].conclusion) for i in leaves}
        assert not real([line for line in lines if line not in clauses], model, order, **kwargs)
    assert set(expected) < branch


@pytest.mark.parametrize('n,k', [(5, 4), (5, 5), (3, 6)])
def test_other_elision_contracts_are_not_claimed(n, k, monkeypatch):
    real = projection.project_composite_suspension_indices
    planner = projection.project_composite_suspension_plan
    calls = []

    def observed(lines, model, order, **kwargs):
        value = planner(lines, model, order, **kwargs)
        calls.append((list(lines), model, tuple(order), dict(kwargs,
            suppressed=frozenset(kwargs['suppressed'])), (value[0], dict(value[1]))))
        return value

    monkeypatch.setattr(projection, 'project_composite_suspension_plan', observed)
    view = build_standard_web_group_proof_view(n=n, k=k, require_catalog_match=True)
    assert view.key == 'generic-complete-proof' and view.rendered_lines
    assert len(calls) == 1
    lines, model, order, kwargs, plan = calls[0]
    monkeypatch.setattr(projection, 'project_composite_suspension_plan', planner)
    assert not real(lines, model, order, **{k:v for k,v in kwargs.items() if k != 'body_by_step'})
    expected = {(5,4):({19,20},{22}), (5,5):({38,39},{41})}.get((n,k),(set(),set()))
    assert plan[0] == expected[0] and set(plan[1]) == expected[1]
