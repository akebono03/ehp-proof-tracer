"""Guard early isomorphism display elision without dropping proof nodes."""
from dataclasses import replace

import pytest

from phase165_r52_partial_proof import ProofSearchStatus
from phase178_r17r3_common_renderer import projection
from web_group_proof import build_standard_web_group_proof_view


@pytest.mark.parametrize('n, expected', [(6, 13), (7, 13), (8, 9)])
def test_typed_iso_elision_canonical_routes(n, expected, monkeypatch):
    real = projection.project_typed_suspension_iso_indices
    legacy = projection.project_typed_suspension_iso_lines
    calls = []

    def observed(lines, model, order, **kwargs):
        value = real(lines, model, order, **kwargs)
        calls.append((list(lines), model, tuple(order), dict(kwargs, suppressed=frozenset(kwargs['suppressed'])), value))
        return value

    def forbidden(*args, **kwargs):
        raise AssertionError('historical typed isomorphism projector called')

    monkeypatch.setattr(projection, 'project_typed_suspension_iso_indices', observed)
    monkeypatch.setattr(projection, 'project_typed_suspension_iso_lines', forbidden)
    view = build_standard_web_group_proof_view(n=n, k=6, require_catalog_match=True)
    assert view.key == 'generic-complete-proof' and view.rendered_lines
    assert len(calls) == 1
    lines, model, order, kwargs, actual = calls[0]
    assert actual == {expected}
    before = (model.steps, model.citations, model.step_citation_numbers)
    assert real(lines, model, order, **kwargs) == {expected}
    assert before == (model.steps, model.citations, model.step_citation_numbers)
    context = projection.graph_context(lines, model)
    parent, bare, reason = projection._typed_suspension_iso_evidence(model, expected, frozenset(), context)
    for i in (parent, expected):
        assert not real(lines, model, order, **dict(kwargs, protected=set(kwargs['protected']) | {i}))
        assert not real(lines, model, order, **dict(kwargs, suppressed=set(kwargs['suppressed']) | {i}))
        assert not real(lines, model, tuple(j for j in order if j != i), **kwargs)
    assert not real(lines, replace(model, status=ProofSearchStatus.PARTIAL), order, **kwargs)
    assert not real(lines, replace(model, open_goals=(model.steps[model.root_index].conclusion,)), order, **kwargs)
    assert not real(lines, model, order + (order[-1],), **kwargs)
    assert not real(lines, model, tuple(reversed(order)), **kwargs)
    assert not real([line for line in lines if line != '証明'], model, order, **kwargs)
    evidence = dict(kwargs['specialization_evidence'])
    evidence[expected] = ((1,), ())
    assert not real(lines, model, order, **dict(kwargs, specialization_evidence=evidence))
    # The historical API still checks exact displayed adjacency and uniqueness.
    old = ['使用する結果', '', '証明', '', reason, '', bare, '', '□']
    assert legacy(old, model) == ['使用する結果', '', '証明', '', reason, '', '□']
    separated = old[:6] + ['別の文章.', ''] + old[6:]
    assert legacy(separated, model) == separated
    duplicate = old[:6] + [bare, ''] + old[6:]
    assert legacy(duplicate, model) == duplicate
    assert legacy(old, model, {parent}) == old
    assert legacy(old, model, {expected}) == old


@pytest.mark.parametrize('n,k', [(5, 6), (5, 4), (3, 6)])
def test_unrelated_proofs_have_no_iso_elision(n, k, monkeypatch):
    real = projection.project_typed_suspension_iso_indices
    calls = []

    def observed(*args, **kwargs):
        value = real(*args, **kwargs)
        calls.append(value)
        return value

    monkeypatch.setattr(projection, 'project_typed_suspension_iso_indices', observed)
    view = build_standard_web_group_proof_view(n=n, k=k, require_catalog_match=True)
    assert view.key == 'generic-complete-proof' and view.rendered_lines
    assert calls == [frozenset()]
